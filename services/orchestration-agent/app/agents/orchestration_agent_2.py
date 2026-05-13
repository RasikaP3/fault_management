import json
from datetime import datetime, timezone

from app.config import (
    COMMUNICATION_1_TOPIC,
    SUPPRESSION_TOPIC,
    COMMUNICATION_1_ACK_TOPIC
)

from app.kafka.consumers import create_consumer
from app.kafka.producer import create_producer
from app.database.mongo import orchestration_2_events_col, orchestration_ack_logs_col
from app.services.file_service import write_orch_2, write_failed
from app.utils.logger import get_logger

logger = get_logger()


def create_ack(event):
    return {
        "alarm_id": event.get("alarm_id"),
        "status": "ACKNOWLEDGED",
        "message": "Processed by orchestration_agent_2",
        "ackAt": datetime.now(timezone.utc).isoformat(),
        "source": "orchestration_agent_2"
    }


def is_valid_classified_event(event):
    return (
        event.get("alarm_id")
        and event.get("category")
        and event.get("priority")
        and event.get("root_cause")
    )


def process_event(event):
    return {
        **event,
        "orchestration_stage": "orchestration_agent_2",
        "orchestration_status": "routed_to_suppression",
        "processedAt": datetime.now(timezone.utc).isoformat()
    }


def run():
    consumer = create_consumer(COMMUNICATION_1_TOPIC, "orchestration-agent-2-group")
    producer = create_producer()

    logger.info(f"👂 Orchestration Agent 2 listening on {COMMUNICATION_1_TOPIC}")

    for msg in consumer:
        event = msg.value
        alarm_id = event.get("alarm_id")

        try:
            logger.info("📥 Orch-2 received:\n%s", json.dumps(event, indent=2))

            if not is_valid_classified_event(event):
                logger.warning(f"⚠️ Orch-2 skipped invalid event | {alarm_id}")
                continue

            processed = process_event(event)

            orchestration_2_events_col.insert_one(processed.copy())
            write_orch_2(processed)

            # ✅ Send to suppression
            producer.send(SUPPRESSION_TOPIC, value=processed)
            producer.flush()

            ack = create_ack(event)
            # ✅ Create ACK from processed event
            producer.send(COMMUNICATION_1_ACK_TOPIC, value=ack)
            producer.flush()

            orchestration_ack_logs_col.insert_one({
                "alarm_id": alarm_id,
                "stage": "orchestration_agent_2",
                "ack": ack
            })

            logger.info(f"➡️ Orch-2 sent to {SUPPRESSION_TOPIC} | {alarm_id}")
            logger.info(f"✅ Orch-2 ACK sent to {COMMUNICATION_1_ACK_TOPIC} | {alarm_id}")

        except Exception as e:
            logger.exception(f"❌ Orch-2 failed | {alarm_id}")
            write_failed(event, str(e))