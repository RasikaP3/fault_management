import json
from datetime import datetime, timezone

from app.config import RAW_TOPIC, MONITORING_TOPIC, FAULT_ACK_TOPIC
from app.kafka.consumers import create_consumer
from app.kafka.producer import create_producer
from app.database.mongo import orchestration_1_events_col, orchestration_ack_logs_col
from app.services.file_service import write_orch_1, write_failed
from app.utils.logger import get_logger

logger = get_logger()


def create_ack(event):
    return {
        "alarm_id": event.get("alarm_id"),
        "alarm_key": event.get("alarm_key"),
        "status": "ACKNOWLEDGED",
        "message": "Raw event received by orchestration_agent_1",
        "ackAt": datetime.now(timezone.utc).isoformat(),
        "source": "orchestration_agent_1"
    }


def process_event(event):
    return {
        **event,
        "orchestration_stage": "orchestration_agent_1",
        "orchestration_status": "routed_to_monitoring",
        "processedAt": datetime.now(timezone.utc).isoformat()
    }


def run():
    consumer = create_consumer(RAW_TOPIC, "orchestration-agent-1-group")
    producer = create_producer()

    logger.info(f"👂 Orchestration Agent 1 listening on {RAW_TOPIC}")

    for msg in consumer:
        event = msg.value
        alarm_id = event.get("alarm_id")

        try:
            logger.info("📥 Orch-1 received:\n%s", json.dumps(event, indent=2))

            processed = process_event(event)

            orchestration_1_events_col.insert_one(processed.copy())
            write_orch_1(processed)

            producer.send(MONITORING_TOPIC, value=processed)
            producer.flush()

            ack = create_ack(event)

            producer.send(FAULT_ACK_TOPIC, value=ack)
            producer.flush()

            orchestration_ack_logs_col.insert_one({
                "alarm_id": alarm_id,
                "stage": "orchestration_agent_1",
                "ack": ack
            })

            logger.info(f"➡️ Orch-1 sent to {MONITORING_TOPIC} | {alarm_id}")
            logger.info(f"✅ Orch-1 ACK sent to {FAULT_ACK_TOPIC} | {alarm_id}")

        except Exception as e:
            logger.exception(f"❌ Orch-1 failed | {alarm_id}")
            write_failed(event, str(e))