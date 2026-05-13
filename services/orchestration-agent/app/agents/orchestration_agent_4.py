import json
from datetime import datetime, timezone

from app.config import (
    COMMUNICATION_3_TOPIC_INPUT,
    FINAL_STATUS_TOPIC,
    COMMUNICATION_3_ACK_TOPIC
)

from app.kafka.consumers import create_consumer
from app.kafka.producer import create_producer

from app.database.mongo import (
    orchestration_4_logs_col,
    final_status_col
)

from app.services.file_service import (
    write_orch_4,
    write_failed
)

from app.utils.logger import get_logger

logger = get_logger()


# =========================
# CREATE FINAL EVENT
# =========================
def build_final_status(event):
    return {
        "event_type": "FINAL_NOTIFICATION_STATUS",
        "ticket_id": event.get("ticket_id"),
        "incident_id": event.get("incident_id"),
        "correlation_id": event.get("correlation_id"),
        "channel": event.get("channel"),
        "recipient": event.get("recipient"),
        "delivery_status": event.get("delivery_status"),
        "error": event.get("error", ""),
        "retry_attempts": event.get("retry_attempts", 0),
        "provider_response_code": event.get("provider_response_code", 200),
        "delivery_latency_sec": event.get("delivery_latency_sec", 0.0),
        "timestamp": event.get("timestamp"),
        "source": "orchestration_agent_4",
        "processedAt": datetime.now(timezone.utc).isoformat()
    }


# =========================
# CREATE ACK
# =========================
def create_ack(event):
    return {
        "ticket_id": event.get("ticket_id"),
        "channel": event.get("channel"),
        "status": "ACKNOWLEDGED",
        "message": "Processed by orchestration_agent_4",
        "ackAt": datetime.now(timezone.utc).isoformat(),
        "source": "orchestration_agent_4"
    }


# =========================
# NORMALIZE KAFKA MESSAGE
# =========================
def normalize_event(value):
    if isinstance(value, bytes):
        return json.loads(value.decode("utf-8"))

    if isinstance(value, str):
        return json.loads(value)

    if isinstance(value, dict):
        return value

    raise ValueError(f"Unsupported Kafka message type: {type(value)}")


# =========================
# MAIN RUN
# =========================
def run():
    logger.info("🚀 ORCHESTRATION 4 AGENT STARTED")

    consumer = create_consumer(
        COMMUNICATION_3_TOPIC_INPUT,
        "orchestration-4-group"
    )

    producer = create_producer()

    logger.info(f"👂 Orchestration 4 listening on topic: {COMMUNICATION_3_TOPIC_INPUT}")
    logger.info(f"➡️ Final status output topic: {FINAL_STATUS_TOPIC}")
    logger.info(f"↩️ Communication 3 ACK topic: {COMMUNICATION_3_ACK_TOPIC}")

    for msg in consumer:
        event = None
        ticket_id = None
        channel = None

        try:
            event = normalize_event(msg.value)

            ticket_id = event.get("ticket_id")
            channel = event.get("channel")

            if not ticket_id or not channel:
                logger.warning(f"⚠️ Invalid event received by orchestration 4: {event}")
                write_failed(event, "Missing ticket_id or channel")
                continue

            logger.info(
                "📥 Orchestration 4 received event:\n%s",
                json.dumps(event, indent=2)
            )

            # =========================
            # BUILD FINAL STATUS EVENT
            # =========================
            final_event = build_final_status(event)

            # =========================
            # WRITE TO JSONL FILE
            # =========================
            write_orch_4(final_event)
            logger.info(f"📄 Orchestration 4 JSONL written for ticket_id={ticket_id}")

            # =========================
            # STORE FINAL STATUS IN MONGO
            # =========================
            final_status_col.insert_one(final_event.copy())

            # =========================
            # STORE ORCHESTRATION LOG IN MONGO
            # =========================
            orchestration_4_logs_col.insert_one({
                "ticket_id": ticket_id,
                "channel": channel,
                "status": "processed",
                "delivery_status": final_event.get("delivery_status"),
                "processedAt": final_event.get("processedAt"),
                "source": "orchestration_agent_4"
            })

            # =========================
            # SEND FINAL STATUS EVENT
            # =========================
            producer.send(FINAL_STATUS_TOPIC, value=final_event)

            # =========================
            # SEND ACK BACK TO COMMUNICATION 3
            # =========================
            ack = create_ack(event)
            producer.send(COMMUNICATION_3_ACK_TOPIC, value=ack)

            producer.flush()

            logger.info(f"➡️ Final status sent | ticket_id={ticket_id} | channel={channel}")
            logger.info(f"✅ ACK sent to communication 3 | ticket_id={ticket_id} | channel={channel}")

        except Exception as e:
            logger.exception(f"❌ Orchestration 4 error | ticket_id={ticket_id}")
            write_failed(event or {"raw_value": str(getattr(msg, "value", ""))}, str(e))