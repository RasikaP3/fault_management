import json
from datetime import datetime, timezone

from app.config import MONITORING_TOPIC, FINAL_TOPIC, ACK_TOPIC
from app.services.failure_service import save_failed_event
from app.services.event_log_service import save_processed_event
from app.utils.logger import get_logger

logger = get_logger()


def create_ack(event, status, message):
    return {
        "alarm_id": event.get("alarm_id"),
        "alarm_key": event.get("alarm_key"),
        "status": status,
        "message": message,
        "ackAt": datetime.now(timezone.utc).isoformat(),
        "source": "orchestration-agent"
    }


def is_classified_event(event):
    """
    Classified event means it already passed classification-agent
    and communication-agent-1.

    Only these events should go to suppression.
    """
    return (
        event.get("category") not in [None, "", {}, []]
        and event.get("priority") not in [None, "", {}, []]
        and event.get("root_cause") not in [None, "", {}, []]
    )


def run_pipeline(raw_consumer, producer):
    logger.info("🚀 Orchestration Agent Started")
    logger.info("📡 Listening on topic: rawEvents / orchestration input")

    for msg in raw_consumer:
        event = msg.value
        alarm_id = event.get("alarm_id")

        try:
            logger.info(
                "📥 ORCHESTRATION RECEIVED:\n%s",
                json.dumps(event, indent=2)
            )

            save_processed_event(event)

            # ==================================================
            # CASE 1: RAW EVENT
            # fault-generation -> orchestration -> monitoring
            # ==================================================
            if not is_classified_event(event):
                producer.send(MONITORING_TOPIC, value=event)
                producer.flush()

                logger.info(
                    f"➡️ RAW EVENT sent ONLY to {MONITORING_TOPIC} | {alarm_id}"
                )

                ack_event = create_ack(
                    event=event,
                    status="SUCCESS",
                    message=f"Raw event routed to {MONITORING_TOPIC}"
                )

                producer.send(ACK_TOPIC, value=ack_event)
                producer.flush()

                logger.info(f"✅ ACK SENT to {ACK_TOPIC} | {alarm_id}")

                continue

            # ==================================================
            # CASE 2: CLASSIFIED EVENT
            # communication-agent-1 -> orchestration -> suppression
            # ==================================================
            producer.send(FINAL_TOPIC, value=event)
            producer.flush()

            logger.info(
                f"➡️ CLASSIFIED EVENT sent to {FINAL_TOPIC} | {alarm_id}"
            )

        except Exception as e:
            logger.exception(f"❌ Orchestration pipeline failed | {alarm_id}")

            save_failed_event(event, str(e))

            failed_ack = create_ack(
                event=event,
                status="FAILED",
                message=str(e)
            )

            try:
                producer.send(ACK_TOPIC, value=failed_ack)
                producer.flush()
                logger.info(f"⚠️ FAILED ACK SENT | {alarm_id}")

            except Exception as ack_error:
                logger.error(f"❌ Failed to send ACK | {ack_error}")