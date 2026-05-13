import json

from app.config import TICKET_TOPIC
from app.kafka.consumer import create_consumer
from app.kafka.producer import create_producer
from app.database.mongo import incidents_col
from app.services.incident_service import process_incident
from app.services.file_service import write_incident, write_failed_event
from app.utils.logger import get_logger

logger = get_logger()


def run():
    logger.info("🚀 Incident Agent Started")
    logger.info("👂 Listening on topic: incidentEvents")

    consumer = create_consumer()
    producer = create_producer()

    for msg in consumer:
        raw_alarm = msg.value
        alarm_id = raw_alarm.get("alarm_id") or raw_alarm.get("event", {}).get("alarm_id")

        try:
            logger.info("📥 Incident agent received full event:\n%s", json.dumps(raw_alarm, indent=2))

            incident, is_new_incident = process_incident(raw_alarm)

            incidents_col.update_one(
                {"incident_id": incident.get("incident_id")},
                {"$set": incident},
                upsert=True
            )

            write_incident(incident)

            if incident.get("action") == "create_ticket":
                producer.send(TICKET_TOPIC, value=incident)
                producer.flush()

                logger.info(f"🎫 Sent to {TICKET_TOPIC} | {incident.get('incident_id')}")

            else:
                logger.info(
                    f"ℹ️ Incident not sent to ticketing | "
                    f"{incident.get('incident_id')} | action={incident.get('action')}"
                )

            logger.info("✅ Incident processed:\n%s", json.dumps(incident, indent=2))

        except Exception as e:
            logger.exception(f"❌ Incident Error | {alarm_id}")
            write_failed_event(raw_alarm, str(e))


if __name__ == "__main__":
    run()