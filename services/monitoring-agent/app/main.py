import json

from app.config import STRUCTURED_TOPIC
from app.kafka.consumer import create_monitoring_consumer
from app.kafka.producer import create_producer
from app.services.enrichment_service import process_alarm
from app.services.file_service import write_enriched_event, write_failed_event
from app.utils.logger import get_logger

logger = get_logger()


def run():
    logger.info("📡 Monitoring Agent Started")
    logger.info("👂 Listening on topic: monitoringTopic")

    consumer = create_monitoring_consumer()
    producer = create_producer()

    for msg in consumer:
        event = msg.value
        alarm_id = event.get("alarm_id")

        try:
            logger.info("📥 Monitoring received full event:\n%s", json.dumps(event, indent=2))

            enriched_alarm = process_alarm(event)

            producer.send(STRUCTURED_TOPIC, value=enriched_alarm)
            producer.flush()

            write_enriched_event(enriched_alarm)

            logger.info("✅ Enriched alarm:\n%s", json.dumps(enriched_alarm, indent=2))
            logger.info(f"➡️ Sent to {STRUCTURED_TOPIC} | {alarm_id}")

        except Exception as e:
            logger.exception(f"❌ Monitoring Error | {alarm_id}")
            write_failed_event(event, str(e))


if __name__ == "__main__":
    run()