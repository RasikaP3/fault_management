import json
from datetime import datetime, timezone

from app.config import FAILED_EVENTS_FILE


def save_failed_event(event, error_message):
    failed_payload = {
        "failedAt": datetime.now(timezone.utc).isoformat(),
        "error": str(error_message),
        "event": event
    }

    FAILED_EVENTS_FILE.parent.mkdir(exist_ok=True, parents=True)

    with open(FAILED_EVENTS_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(failed_payload) + "\n")