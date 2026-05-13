import json
from datetime import datetime, timezone

from app.config import DISPATCH_ACK_FILE
from app.database.mongo import dispatch_ack_events_col


def save_dispatch_ack(ack_event):
    payload = {
        "receivedAt": datetime.now(timezone.utc).isoformat(),
        "ack": ack_event
    }

    with open(DISPATCH_ACK_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")

    dispatch_ack_events_col.insert_one(payload.copy())