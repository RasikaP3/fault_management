import json

from app.config import OUTPUT_TOPIC
from app.kafka.consumer import create_consumer
from app.kafka.producer import create_producer
from app.database.mongo import alarms_collection, classified_alarms_collection
from app.services.classification_service import classify_alarm
from app.services.file_service import write_classified_alarm, write_failed_event
from app.utils.logger import get_logger

logger = get_logger()


def run():
    logger.info("🚀 Classification Agent Started")
    logger.info("👂 Listening on topic: enrichedEvents")

    consumer = create_consumer()
    producer = create_producer()

    count = 0

    for msg in consumer:
        alarm = msg.value
        alarm_id = alarm.get("alarm_id")

        try:
            logger.info("📥 Classification received full event:\n%s", json.dumps(alarm, indent=2))

            classified_alarm = classify_alarm(alarm, count)

            alarms_collection.update_one(
                {"alarm_id": classified_alarm.get("alarm_id")},
                {"$set": classified_alarm},
                upsert=True
            )

            classified_alarms_collection.update_one(
                {"alarm_id": classified_alarm.get("alarm_id")},
                {"$set": classified_alarm},
                upsert=True
            )

            write_classified_alarm(classified_alarm)

            producer.send(OUTPUT_TOPIC, value=classified_alarm)
            producer.flush()

            count += 1

            logger.info("✅ Classified alarm:\n%s", json.dumps(classified_alarm, indent=2))
            logger.info(f"➡️ Sent to {OUTPUT_TOPIC} | {alarm_id}")

        except Exception as e:
            logger.exception(f"❌ Classification Error | {alarm_id}")
            write_failed_event(alarm, str(e))


if __name__ == "__main__":
    run()