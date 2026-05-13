import json
from datetime import datetime, timezone
from pathlib import Path

from app.config import (
    COMMUNICATION_AGENT_1_FILE,
    COMMUNICATION_AGENT_2_FILE,
    COMMUNICATION_AGENT_3_FILE,
    COMMUNICATION_AGENT_1_ACK_FILE,
    COMMUNICATION_AGENT_2_ACK_FILE,
    COMMUNICATION_AGENT_3_ACK_FILE,
    FAILED_AGENT_1_FILE,
    FAILED_AGENT_2_FILE,
    FAILED_AGENT_3_FILE,
    DATA_DIR
)


# =========================
# COMMON WRITER
# =========================
def write_jsonl(file_path, data):
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "a", encoding="utf-8") as file:
        file.write(json.dumps(data, default=str) + "\n")
        file.flush()


# =========================
# EVENTS
# =========================
def write_agent_1_event(event):
    write_jsonl(COMMUNICATION_AGENT_1_FILE, event)


def write_agent_2_event(event):
    write_jsonl(COMMUNICATION_AGENT_2_FILE, event)


def write_agent_3_event(event):
    """
    Writes communication agent 3 notification-level event.
    This event is already flat and ready for orchestration 4.
    """
    log = {
        "notification_id": event.get("notification_id"),
        "ticket_id": event.get("ticket_id"),
        "incident_id": event.get("incident_id"),
        "channel": event.get("channel"),
        "recipient": event.get("recipient"),
        "delivery_status": event.get("delivery_status", "DELIVERED"),
        "error": event.get("error", ""),
        "retry_attempts": event.get("retry_attempts", 0),
        "provider_response_code": event.get("provider_response_code", 200),
        "delivery_latency_sec": event.get("delivery_latency_sec", 0.0),
        "timestamp": event.get("timestamp"),
        "source": "communication_agent_3",
        "loggedAt": datetime.now(timezone.utc).isoformat()
    }

    write_jsonl(COMMUNICATION_AGENT_3_FILE, log)


# =========================
# ACK EVENTS
# =========================
def write_agent_1_ack_event(event):
    write_jsonl(COMMUNICATION_AGENT_1_ACK_FILE, event)


def write_agent_2_ack_event(event):
    write_jsonl(COMMUNICATION_AGENT_2_ACK_FILE, event)


def write_agent_3_ack_event(event):
    ack_log = {
        "ticket_id": event.get("ticket_id"),
        "channel": event.get("channel"),
        "status": event.get("status"),
        "message": event.get("message"),
        "ackAt": event.get("ackAt"),
        "source": event.get("source", "orchestration_agent_4")
    }

    write_jsonl(COMMUNICATION_AGENT_3_ACK_FILE, ack_log)


# =========================
# FAILED EVENTS
# =========================
def build_failed_event(agent_name, event, error):
    return {
        "agent": agent_name,
        "status": "FAILED",
        "failedAt": datetime.now(timezone.utc).isoformat(),
        "error": str(error),
        "event": event
    }


def write_failed_agent_1(event, error):
    write_jsonl(
        FAILED_AGENT_1_FILE,
        build_failed_event("communication_agent_1", event, error)
    )


def write_failed_agent_2(event, error):
    write_jsonl(
        FAILED_AGENT_2_FILE,
        build_failed_event("communication_agent_2", event, error)
    )


def write_failed_agent_3(event, error):
    write_jsonl(
        FAILED_AGENT_3_FILE,
        build_failed_event("communication_agent_3", event, error)
    )


# =========================
# FAILED ACK EVENTS
# =========================
def write_failed_ack_event(event):
    file_path = DATA_DIR / "failed_ack_events.jsonl"

    write_jsonl(file_path, {
        "failedAt": datetime.now(timezone.utc).isoformat(),
        "ack": event
    })