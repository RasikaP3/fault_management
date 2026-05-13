import json
from datetime import datetime, timezone

from app.config import SUPPRESSION_ACK_FILE
from app.database.mongo import suppression_ack_events_col


def save_ack_event(ack_event):
    payload = {
        "receivedAt": datetime.now(timezone.utc).isoformat(),
        "ack": ack_event
    }

    with open(SUPPRESSION_ACK_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")

    suppression_ack_events_col.insert_one(payload.copy())