import json
import threading

from app.config import INPUT_TOPIC, OUTPUT_TOPIC
from app.kafka.consumer import create_consumer
from app.kafka.producer import create_producer
from app.kafka.ack_consumer import create_ack_consumer

from app.database.mongo import suppression_events_col, suppression_decisions_col

from app.services.suppression_service import (
    process_alarm_service,
    decisions,
    communication_logs,
    mtta_records,
    mttr_records
)

from app.services.file_service import (
    write_suppression_event,
    write_failed_event,
    flush_memory_files
)

from app.services.ack_service import save_ack_event
from app.utils.logger import get_logger

logger = get_logger()


def listen_for_ack():
    ack_consumer = create_ack_consumer()

    logger.info("👂 Listening for ACKs on suppressionAckEvents")

    for msg in ack_consumer:
        ack_event = msg.value
        alarm_id = ack_event.get("alarm_id")
        status = ack_event.get("status")

        save_ack_event(ack_event)

        logger.info("📨 ACK RECEIVED:\n%s", json.dumps(ack_event, indent=2))
        logger.info(f"✅ ACK STATUS | {alarm_id} | {status}")


def is_classified_event(alarm):
    required_fields = [
        "category",
        "priority",
        "root_cause",
        "category_confidence"
    ]

    return all(alarm.get(field) not in [None, "", {}, []] for field in required_fields)


def run():
    logger.info("🚀 Suppression Agent Started")
    logger.info(f"👂 Listening on topic: {INPUT_TOPIC}")

    threading.Thread(
        target=listen_for_ack,
        daemon=True
    ).start()

    consumer = create_consumer()
    producer = create_producer()

    for msg in consumer:
        alarm = msg.value
        alarm_id = alarm.get("alarm_id")

        try:
            logger.info("📥 Suppression received full event:\n%s", json.dumps(alarm, indent=2))

            suppressed_alarm = process_alarm_service(alarm)

            suppression_events_col.update_one(
                {"alarm_id": suppressed_alarm.get("alarm_id")},
                {"$set": suppressed_alarm},
                upsert=True
            )

            suppression_decisions_col.update_one(
                {"alarm_id": suppressed_alarm.get("alarm_id")},
                {
                    "$set": {
                        "alarm_id": suppressed_alarm.get("alarm_id"),
                        "device_name": suppressed_alarm.get("device_name"),
                        "decision": suppressed_alarm.get("decision"),
                        "is_flapping": suppressed_alarm.get("is_flapping"),
                        "topology_suppressed": suppressed_alarm.get("topology_suppressed"),
                        "root_device": suppressed_alarm.get("root_device"),
                        "impact_radius": suppressed_alarm.get("impact_radius"),
                        "category": suppressed_alarm.get("category"),
                        "priority": suppressed_alarm.get("priority"),
                        "root_cause": suppressed_alarm.get("root_cause")
                    }
                },
                upsert=True
            )

            logger.info("📝 Writing suppression event to file")
            write_suppression_event(suppressed_alarm)

            if not is_classified_event(suppressed_alarm):
                logger.warning(f"⚠️ Skipping unclassified suppression event | {alarm_id}")

                flush_memory_files(
                    decisions,
                    communication_logs,
                    mtta_records,
                    mttr_records
                )

                continue

            producer.send(OUTPUT_TOPIC, value=suppressed_alarm)
            producer.flush()

            flush_memory_files(
                decisions,
                communication_logs,
                mtta_records,
                mttr_records
            )

            logger.info("✅ Suppression result:\n%s", json.dumps(suppressed_alarm, indent=2))
            logger.info(f"➡️ Sent to {OUTPUT_TOPIC} | {alarm_id}")

        except Exception as e:
            logger.exception(f"❌ Suppression Error | {alarm_id}")
            write_failed_event(alarm, str(e))


if __name__ == "__main__":
    run()