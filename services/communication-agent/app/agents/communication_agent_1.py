import json
import threading
from datetime import datetime, timezone

from app.config import (
    CLASSIFIED_TOPIC,
    COMMUNICATION_1_OUTPUT_TOPIC,
    COMMUNICATION_1_ACK_TOPIC
)

from app.kafka.consumer import create_consumer
from app.kafka.producer import create_producer

from app.database.mongo import (
    final_alarms_col,
    communication_logs_col,
    communication_agent_1_logs_col,
    communication_ack_logs_col   # ✅ NEW
)

from app.services.file_service import (
    write_agent_1_event,
    write_agent_1_ack_event,
    write_failed_agent_1
)

from app.utils.logger import get_logger

logger = get_logger()


# =========================
# ✅ ACK LISTENER
# =========================

def listen_ack():
    ack_consumer = create_consumer(
        COMMUNICATION_1_ACK_TOPIC,
        "communication-agent-1-ack-group"
    )

    logger.info(f"👂 Listening for ACKs on {COMMUNICATION_1_ACK_TOPIC}")

    for msg in ack_consumer:
        ack = msg.value
        alarm_id = ack.get("alarm_id")

        # ✅ Save ACK in DB
        communication_ack_logs_col.insert_one(ack.copy())
        write_agent_1_ack_event(ack)
        logger.info("📨 ACK RECEIVED:\n%s", json.dumps(ack, indent=2))
        logger.info(f"✅ ACK stored | {alarm_id}")


# =========================
# MAIN PROCESSING
# =========================

def process_alarm(alarm):
    processed_alarm = {
        "alarm_id": alarm.get("alarm_id"),
        "alarm_key": alarm.get("alarm_key"),
        "alarm_type": alarm.get("alarm_type"),
        "category": alarm.get("category"),

        "device_name": alarm.get("device_name"),
        "device_type": alarm.get("device_type"),
        "location": alarm.get("location"),
        "parent_device": alarm.get("parent_device"),
        "child_alarms": alarm.get("child_alarms", []),

        "source": alarm.get("source"),
        "severity": alarm.get("severity"),
        "priority": alarm.get("priority"),

        "root_cause": alarm.get("root_cause"),
        "root_cause_probability": alarm.get("root_cause_probability"),
        "category_confidence": alarm.get("category_confidence"),

        "is_correlated": alarm.get("is_correlated"),
        "correlation_id": alarm.get("correlation_id"),
        "correlation_score": alarm.get("correlation_score"),
        "correlation_reason": alarm.get("correlation_reason"),

        "services_affected": alarm.get("services_affected", 0),
        "customers_affected": alarm.get("customers_affected", 0),
        "impact_score": alarm.get("impact_score", 0),
        "is_anomaly": alarm.get("is_anomaly", False),

        "message": alarm.get("message"),
        "createdAt": alarm.get("createdAt"),
        "status": alarm.get("status", "OPEN"),

        "processedAt": datetime.now(timezone.utc).isoformat(),
        "communication_status": "forwarded",
        "communication_agent": "communication_agent_1"
    }

    source = alarm.get("source")

    if source == "telemetry" and alarm.get("telemetry"):
        processed_alarm["telemetry"] = alarm.get("telemetry")

    elif source == "snmp" and alarm.get("snmp"):
        processed_alarm["snmp"] = alarm.get("snmp")

    elif source == "syslog" and alarm.get("syslog"):
        processed_alarm["syslog"] = alarm.get("syslog")

    return processed_alarm


def run():
    consumer = create_consumer(CLASSIFIED_TOPIC, "communication-agent-1-group")
    producer = create_producer()

    # ✅ Start ACK listener
    threading.Thread(target=listen_ack, daemon=True).start()

    logger.info(f"👂 Communication Agent 1 listening on {CLASSIFIED_TOPIC}")

    for msg in consumer:
        alarm = msg.value
        alarm_id = alarm.get("alarm_id")

        try:
            logger.info("📥 Agent 1 received:\n%s", json.dumps(alarm, indent=2))

            processed_alarm = process_alarm(alarm)

            final_alarms_col.update_one(
                {"alarm_id": alarm_id},
                {"$set": processed_alarm},
                upsert=True
            )

            log_doc = {
                "alarm_id": alarm_id,
                "agent": "communication_agent_1",
                "status": "forwarded",
                "from_topic": CLASSIFIED_TOPIC,
                "to_topic": COMMUNICATION_1_OUTPUT_TOPIC,
                "processedAt": processed_alarm.get("processedAt")
            }

            communication_logs_col.insert_one(log_doc.copy())
            communication_agent_1_logs_col.insert_one(log_doc.copy())

            write_agent_1_event(processed_alarm)

            producer.send(COMMUNICATION_1_OUTPUT_TOPIC, value=processed_alarm)
            producer.flush()

            logger.info(f"➡️ Agent 1 forwarded to {COMMUNICATION_1_OUTPUT_TOPIC} | {alarm_id}")

        except Exception as e:
            logger.exception(f"❌ Agent 1 error | {alarm_id}")
            write_failed_agent_1(alarm, str(e))