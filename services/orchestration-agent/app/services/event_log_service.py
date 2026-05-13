import json
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

PROCESSED_EVENTS_FILE = DATA_DIR / "processed_events.jsonl"


def save_processed_event(event):
    payload = {
        "processedAt": datetime.now(timezone.utc).isoformat(),
        "event": event   # 🔥 FULL OBJECT HERE
    }

    with open(PROCESSED_EVENTS_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")