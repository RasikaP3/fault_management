import json
from datetime import datetime, timezone

from app.config import ACK_FILE


def save_ack_event(ack_event):
    payload = {
        "receivedAt": datetime.now(timezone.utc).isoformat(),
        "ack": ack_event
    }

    ACK_FILE.parent.mkdir(exist_ok=True, parents=True)

    with open(ACK_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")