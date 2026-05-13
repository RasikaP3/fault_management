import json
import threading
from datetime import datetime, timezone

from app.config import (
    DISPATCH_COMPLETED_TOPIC,
    COMMUNICATION_3_OUTPUT_TOPIC,
    COMMUNICATION_3_ACK_TOPIC,
    NOC_LANGUAGE
)

from app.kafka.consumer import create_consumer
from app.kafka.producer import create_producer

from app.database.mongo import (
    communication_logs_col,
    communication_agent_3_logs_col,
    notification_events_col
)

from app.services.file_service import (
    write_agent_3_event,
    write_agent_3_ack_event,
    write_failed_agent_3
)

from app.utils.logger import get_logger

logger = get_logger()


def normalize_event(value):
    if isinstance(value, bytes):
        return json.loads(value.decode("utf-8"))

    if isinstance(value, str):
        return json.loads(value)

    if isinstance(value, dict):
        return value

    raise ValueError(f"Unsupported Kafka message type: {type(value)}")


def get_ticket(dispatch_event):
    return dispatch_event.get("ticket", dispatch_event)


def get_incident(dispatch_event):
    return dispatch_event.get("incident", {})


def get_engineer(dispatch_event):
    return dispatch_event.get("engineer", {})


def get_incident_id(ticket, incident):
    return ticket.get("incident_id") or incident.get("incident_id")


def build_summary(ticket):
    return (
        f"{ticket.get('priority', 'P4')} incident for "
        f"{ticket.get('device_name', 'device')} due to "
        f"{ticket.get('root_cause', 'unknown cause')}. "
        f"Ticket {ticket.get('ticket_id')} is currently dispatched."
    )


def build_customer_message(ticket):
    priority = ticket.get("priority", "P4")

    if priority == "P1":
        return "We are experiencing a critical service issue. Our engineers are working immediately to restore normal service."

    if priority == "P2":
        return "A service issue has been detected and our team is actively working on resolution."

    if priority == "P3":
        return "We are investigating a service degradation and monitoring the situation closely."

    return "A minor service issue has been detected and is being monitored."


def route_channels(ticket):
    priority = ticket.get("priority", "P4")
    customers = ticket.get("customers_affected", 0) or 0
    category = ticket.get("category", "")

    channels = ["Email"]

    if priority == "P1":
        channels.extend(["SMS", "PagerDuty"])

    if customers > 0:
        channels.append("CustomerPortal")

    if category == "Facilities / Power":
        channels.append("FieldDispatch")

    return channels


def build_notifications(ticket, incident, engineer):
    incident_id = get_incident_id(ticket, incident)
    summary = build_summary(ticket)
    customer_message = build_customer_message(ticket)

    notifications = []

    for channel in route_channels(ticket):
        notification = {
            "event_type": "COMMUNICATION_3_NOTIFICATION",
            "notification_id": f"{ticket.get('ticket_id')}_{channel}",
            "ticket_id": ticket.get("ticket_id"),
            "incident_id": incident_id,
            "correlation_id": ticket.get("correlation_id"),
            "channel": channel,
            "priority": ticket.get("priority"),
            "severity": ticket.get("severity"),
            "device_name": ticket.get("device_name"),
            "location": ticket.get("location"),
            "root_cause": ticket.get("root_cause"),
            "assigned_engineer": engineer.get("name"),
            "delivery_status": "DELIVERED",
            "error": "",
            "retry_attempts": 0,
            "provider_response_code": 200,
            "delivery_latency_sec": 0.5,
            "language": NOC_LANGUAGE,
            "source": "communication_agent_3",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "processedAt": datetime.now(timezone.utc).isoformat()
        }

        if channel == "Email":
            notification.update({
                "recipient": "ops-manager@company.com",
                "subject": f"[{ticket.get('priority')}] Incident {ticket.get('ticket_id')}",
                "message": summary
            })

        elif channel == "SMS":
            notification.update({
                "recipient": "NOC_On_Call",
                "message": (
                    f"[{ticket.get('priority')}] {ticket.get('device_name')} - "
                    f"{ticket.get('root_cause')}. Engineer: {engineer.get('name', 'TBD')}"
                )
            })

        elif channel == "CustomerPortal":
            notification.update({
                "recipient": "enterprise_customers",
                "message": customer_message
            })

        elif channel == "PagerDuty":
            notification.update({
                "recipient": "Major_Incident_Manager",
                "message": f"Major incident escalation for {ticket.get('ticket_id')}"
            })

        elif channel == "FieldDispatch":
            notification.update({
                "recipient": "Field_Engineer_Coordinator",
                "message": f"Field dispatch confirmed for {ticket.get('ticket_id')}"
            })

        notifications.append(notification)

    return notifications


def listen_for_orchestration_4_ack():
    ack_consumer = create_consumer(
        COMMUNICATION_3_ACK_TOPIC,
        "communication-3-ack-group"
    )

    logger.info(f"👂 Communication Agent 3 ACK listener started on {COMMUNICATION_3_ACK_TOPIC}")

    for msg in ack_consumer:
        try:
            ack_event = normalize_event(msg.value)

            write_agent_3_ack_event(ack_event)

            logger.info(
                f"✅ Communication Agent 3 received ACK from orchestration 4 | "
                f"ticket_id={ack_event.get('ticket_id')} | channel={ack_event.get('channel')}"
            )

        except Exception as e:
            logger.exception(f"❌ Failed to process communication 3 ACK: {e}")


def run():
    threading.Thread(
        target=listen_for_orchestration_4_ack,
        daemon=True
    ).start()

    consumer = create_consumer(
        DISPATCH_COMPLETED_TOPIC,
        "communication-agent-3-group"
    )

    producer = create_producer()

    logger.info(f"👂 Communication Agent 3 listening on {DISPATCH_COMPLETED_TOPIC}")
    logger.info(f"➡️ Communication Agent 3 output topic: {COMMUNICATION_3_OUTPUT_TOPIC}")

    for msg in consumer:
        dispatch_event = None
        ticket_id = None

        try:
            dispatch_event = normalize_event(msg.value)

            ticket = get_ticket(dispatch_event)
            incident = get_incident(dispatch_event)
            engineer = get_engineer(dispatch_event)

            ticket_id = ticket.get("ticket_id")

            if not ticket_id:
                logger.warning(f"⚠️ Invalid dispatch event. Missing ticket_id: {dispatch_event}")
                write_failed_agent_3(dispatch_event, "Missing ticket_id")
                continue

            logger.info(
                "📥 Communication Agent 3 received dispatch event:\n%s",
                json.dumps(dispatch_event, indent=2)
            )

            notifications = build_notifications(ticket, incident, engineer)

            if not notifications:
                logger.warning(f"⚠️ No notifications generated for ticket_id={ticket_id}")
                write_failed_agent_3(dispatch_event, "No notifications generated")
                continue

            notification_events_col.insert_many([n.copy() for n in notifications])

            for notification in notifications:
                write_agent_3_event(notification)

                producer.send(
                    COMMUNICATION_3_OUTPUT_TOPIC,
                    value=notification
                )

                log_doc = {
                    "ticket_id": notification.get("ticket_id"),
                    "incident_id": notification.get("incident_id"),
                    "channel": notification.get("channel"),
                    "recipient": notification.get("recipient"),
                    "agent": "communication_agent_3",
                    "status": "sent_to_orchestration_4",
                    "from_topic": DISPATCH_COMPLETED_TOPIC,
                    "to_topic": COMMUNICATION_3_OUTPUT_TOPIC,
                    "ack_topic": COMMUNICATION_3_ACK_TOPIC,
                    "processedAt": notification.get("processedAt")
                }

                communication_logs_col.insert_one(log_doc.copy())
                communication_agent_3_logs_col.insert_one(log_doc.copy())

                logger.info(
                    f"➡️ Communication Agent 3 sent notification to orchestration 4 | "
                    f"ticket_id={notification.get('ticket_id')} | channel={notification.get('channel')}"
                )

            producer.flush()

        except Exception as e:
            logger.exception(f"❌ Communication Agent 3 error | ticket_id={ticket_id}")
            write_failed_agent_3(
                dispatch_event or {"raw_message": str(getattr(msg, "value", ""))},
                str(e)
            )