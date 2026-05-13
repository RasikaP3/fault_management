from datetime import datetime, timezone


def create_ack(event, source):
    return {
        "alarm_id": event.get("alarm_id"),
        "status": "ACKNOWLEDGED",
        "source": source,
        "message": f"{source} received and processed event",
        "ackAt": datetime.now(timezone.utc).isoformat()
    }