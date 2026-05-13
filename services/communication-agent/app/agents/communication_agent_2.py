import json
from datetime import datetime, timezone

from app.config import (
    SUPPRESSION_TOPIC,
    SUPPRESSION_ACK_TOPIC,
    INCIDENT_TOPIC,
    COMMUNICATION_2_OUTPUT_TOPIC
)
from app.kafka.consumer import create_consumer
from app.kafka.producer import create_producer
from app.database.mongo import (
    communication_logs_col,
    communication_agent_2_logs_col,
    suppression_ack_events_col
)
from app.services.file_service import (
    write_agent_2_event,
    write_agent_2_ack_event,
    write_failed_agent_2
)
from app.utils.logger import get_logger

logger = get_logger()


def create_ack(event):
    return {
        "alarm_id": event.get("alarm_id"),
        "device_name": event.get("device_name"),
        "decision": event.get("decision"),
        "status": "ACKNOWLEDGED",
        "message": "Suppression event received by communication_agent_2",
        "ackAt": datetime.now(timezone.utc).isoformat(),
        "source": "communication_agent_2"
    }


def is_ack_event(event):
    return event.get("status") == "ACKNOWLEDGED"


def is_valid_suppression_event(event):
    """
    Keep this validation light.

    Suppression event is valid if it has:
    - alarm_id
    - device_name
    - decision

    Do NOT require category/root_cause/priority here, because if one field is
    missing temporarily we still want to log and process/debug it.
    """
    return (
        event.get("alarm_id") not in [None, "", {}, []]
        and event.get("device_name") not in [None, "", {}, []]
        and event.get("decision") not in [None, "", {}, []]
    )


def prepare_incident_payload(event):
    payload = {
        "alarm_id": event.get("alarm_id"),
        "alarm_key": event.get("alarm_key"),
        "alarm_type": event.get("alarm_type"),
        "category": event.get("category"),

        "device_name": event.get("device_name"),
        "device_type": event.get("device_type"),
        "location": event.get("location"),
        "parent_device": event.get("parent_device"),
        "child_alarms": event.get("child_alarms", []),

        "source": event.get("source"),
        "severity": event.get("severity"),
        "priority": event.get("priority"),

        "root_cause": event.get("root_cause"),
        "root_cause_probability": event.get("root_cause_probability"),
        "category_confidence": event.get("category_confidence"),

        "is_correlated": event.get("is_correlated"),
        "correlation_id": event.get("correlation_id"),
        "correlation_score": event.get("correlation_score"),
        "correlation_reason": event.get("correlation_reason"),

        "services_affected": event.get("services_affected", 0),
        "customers_affected": event.get("customers_affected", 0),
        "impact_score": event.get("impact_score", 0),
        "is_anomaly": event.get("is_anomaly", False),

        "message": event.get("message"),
        "createdAt": event.get("createdAt"),
        "status": event.get("status", "OPEN"),

        "decision": event.get("decision"),
        "is_flapping": event.get("is_flapping"),
        "flap_count": event.get("flap_count"),
        "topology_suppressed": event.get("topology_suppressed"),
        "root_device": event.get("root_device"),
        "impact_radius": event.get("impact_radius"),
        "ack": event.get("ack"),
        "clear": event.get("clear"),

        "communication_agent": "communication_agent_2",
        "communication_status": "forwarded_to_incident",
        "processedAt": datetime.now(timezone.utc).isoformat()
    }

    source = event.get("source")

    if source == "telemetry" and event.get("telemetry"):
        payload["telemetry"] = event.get("telemetry")

    elif source == "snmp" and event.get("snmp"):
        payload["snmp"] = event.get("snmp")

    elif source == "syslog" and event.get("syslog"):
        payload["syslog"] = event.get("syslog")

    return payload


def run():
    consumer = create_consumer(SUPPRESSION_TOPIC, "communication-agent-2-group")
    producer = create_producer()

    logger.info(f"👂 Communication Agent 2 listening on {SUPPRESSION_TOPIC}")

    for msg in consumer:
        event = msg.value
        alarm_id = event.get("alarm_id")

        try:
            logger.info(
                "📥 Agent 2 raw event received:\n%s",
                json.dumps(event, indent=2)
            )

            if is_ack_event(event):
                logger.warning(f"⚠️ Agent 2 skipping ACK event | {alarm_id}")
                continue

            if not is_valid_suppression_event(event):
                logger.warning(
                    "⚠️ Agent 2 skipping invalid suppression event | %s | event=%s",
                    alarm_id,
                    json.dumps(event)
                )
                continue

            incident_payload = prepare_incident_payload(event)

            write_agent_2_event(incident_payload)

            producer.send(COMMUNICATION_2_OUTPUT_TOPIC, value=incident_payload)
            producer.flush()

            logger.info(f"➡️ Agent 2 sent event to {INCIDENT_TOPIC} | {alarm_id}")

            ack = create_ack(event)

            write_agent_2_ack_event(ack)

            producer.send(SUPPRESSION_ACK_TOPIC, value=ack)
            producer.flush()

            logger.info(f"✅ Agent 2 ACK sent to {SUPPRESSION_ACK_TOPIC} | {alarm_id}")

            log_doc = {
                "alarm_id": alarm_id,
                "agent": "communication_agent_2",
                "status": "forwarded_and_acknowledged",
                "from_topic": SUPPRESSION_TOPIC,
                "to_topic": INCIDENT_TOPIC,
                "ack_topic": SUPPRESSION_ACK_TOPIC,
                "processedAt": incident_payload.get("processedAt"),
                "ack": ack
            }

            communication_logs_col.insert_one(log_doc.copy())
            communication_agent_2_logs_col.insert_one(log_doc.copy())

            suppression_ack_events_col.insert_one({
                "alarm_id": alarm_id,
                "receivedAt": datetime.now(timezone.utc).isoformat(),
                "ack": ack
            })

        except Exception as e:
            logger.exception(f"❌ Agent 2 error | {alarm_id}")
            write_failed_agent_2(event, str(e))