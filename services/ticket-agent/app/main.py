import json

from app.config import DISPATCH_TOPIC
from app.kafka.consumer import create_consumer
from app.kafka.producer import create_producer
from app.database.mongo import tickets_col, dispatch_requests_col
from app.services.ticket_service import build_ticket, build_dispatch_request, normalize_incident
from app.services.file_service import write_ticket, write_failed_event
from app.utils.logger import get_logger

logger = get_logger()


def run():
    logger.info("🎫 Ticket Agent Started")
    logger.info("👂 Listening on topic: ticketEvents")

    consumer = create_consumer()
    producer = create_producer()

    for msg in consumer:
        raw_incident = msg.value

        incident_id = (
            raw_incident.get("incident_id")
            or raw_incident.get("event", {}).get("incident_id")
        )

        try:
            logger.info(
                "📥 Ticket agent received incident:\n%s",
                json.dumps(raw_incident, indent=2)
            )

            incident = normalize_incident(raw_incident)

            if incident.get("action") != "create_ticket":
                logger.info(
                    f"ℹ️ Skipping ticket creation | "
                    f"{incident.get('incident_id')} | action={incident.get('action')}"
                )
                continue

            ticket = build_ticket(incident)
            dispatch_request = build_dispatch_request(ticket, incident)

            tickets_col.update_one(
                {"ticket_id": ticket.get("ticket_id")},
                {"$set": ticket},
                upsert=True
            )

            dispatch_requests_col.insert_one(dispatch_request)

            write_ticket(ticket)

         # 🔥 REMOVE MongoDB ObjectId before sending
            dispatch_request_clean = dict(dispatch_request)

            if "_id" in dispatch_request_clean:
                dispatch_request_clean.pop("_id")

            producer.send(DISPATCH_TOPIC, value=dispatch_request_clean)
            producer.flush()

            logger.info("✅ Ticket created:\n%s", json.dumps(ticket, indent=2))
            logger.info(f"➡️ Sent dispatch request to {DISPATCH_TOPIC} | {ticket.get('ticket_id')}")

        except Exception as e:
            logger.exception(f"❌ Ticket Error | {incident_id}")
            write_failed_event(raw_incident, str(e))


if __name__ == "__main__":
    run()