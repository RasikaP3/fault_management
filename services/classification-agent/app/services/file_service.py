import json
from datetime import datetime, timezone

from app.config import CLASSIFIED_OUTPUT_FILE, FAILED_EVENTS_FILE


def write_classified_alarm(classified_alarm):
    payload = {
        "processedAt": datetime.now(timezone.utc).isoformat(),
        "event": classified_alarm
    }

    with open(CLASSIFIED_OUTPUT_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")


def write_failed_event(event, error):
    payload = {
        "failedAt": datetime.now(timezone.utc).isoformat(),
        "error": str(error),
        "event": event
    }

    with open(FAILED_EVENTS_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")