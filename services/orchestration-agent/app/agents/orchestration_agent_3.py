import json
from datetime import datetime, timezone

from app.config import COMMUNICATION_2_TOPIC, INCIDENT_TOPIC, COMMUNICATION_2_ACK_TOPIC
from app.kafka.consumers import create_consumer
from app.kafka.producer import create_producer
from app.database.mongo import orchestration_3_events_col, orchestration_ack_logs_col
from app.services.file_service import write_orch_3, write_failed
from app.utils.logger import get_logger

logger = get_logger()


def create_ack(event):
    return {
        "alarm_id": event.get("alarm_id"),
        "decision": event.get("decision"),
        "status": "ACKNOWLEDGED",
        "message": "Communication 2 event received by orchestration_agent_3",
        "ackAt": datetime.now(timezone.utc).isoformat(),
        "source": "orchestration_agent_3"
    }


def is_valid_incident_event(event):
    return (
        event.get("alarm_id")
        and event.get("decision")
        and event.get("device_name")
    )


def process_event(event):
    return {
        **event,
        "orchestration_stage": "orchestration_agent_3",
        "orchestration_status": "routed_to_incident",
        "processedAt": datetime.now(timezone.utc).isoformat()
    }


def run():
    consumer = create_consumer(COMMUNICATION_2_TOPIC, "orchestration-agent-3-group")
    producer = create_producer()

    logger.info(f"👂 Orchestration Agent 3 listening on {COMMUNICATION_2_TOPIC}")

    for msg in consumer:
        event = msg.value
        alarm_id = event.get("alarm_id")

        try:
            logger.info("📥 Orch-3 received:\n%s", json.dumps(event, indent=2))

            if not is_valid_incident_event(event):
                logger.warning(f"⚠️ Orch-3 skipped invalid event | {alarm_id}")
                continue

            processed = process_event(event)

            orchestration_3_events_col.insert_one(processed.copy())
            write_orch_3(processed)

            producer.send(INCIDENT_TOPIC, value=processed)
            producer.flush()

            ack = create_ack(event)

            producer.send(COMMUNICATION_2_ACK_TOPIC, value=ack)
            producer.flush()

            orchestration_ack_logs_col.insert_one({
                "alarm_id": alarm_id,
                "stage": "orchestration_agent_3",
                "ack": ack
            })

            logger.info(f"➡️ Orch-3 sent to {INCIDENT_TOPIC} | {alarm_id}")
            logger.info(f"✅ Orch-3 ACK sent to {COMMUNICATION_2_ACK_TOPIC} | {alarm_id}")

        except Exception as e:
            logger.exception(f"❌ Orch-3 failed | {alarm_id}")
            write_failed(event, str(e))