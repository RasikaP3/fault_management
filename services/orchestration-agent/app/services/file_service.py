import json
from datetime import datetime, timezone
from pathlib import Path

from app.config import (
    ORCH_1_FILE,
    ORCH_2_FILE,
    ORCH_3_FILE,
    ORCH_4_FILE,
    FAILED_FILE
)


def write_jsonl(file_path, event):
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "processedAt": datetime.now(timezone.utc).isoformat(),
        "event": event
    }

    print(f"📝 Writing orchestration file: {file_path}")

    with open(str(file_path), "a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")
        file.flush()


def write_orch_1(event):
    event["orchestration_stage"] = "orchestration_1"
    write_jsonl(ORCH_1_FILE, event)


def write_orch_2(event):
    event["orchestration_stage"] = "orchestration_2"
    write_jsonl(ORCH_2_FILE, event)


def write_orch_3(event):
    event["orchestration_stage"] = "orchestration_3"
    write_jsonl(ORCH_3_FILE, event)


def write_orch_4(event):
    event["orchestration_stage"] = "orchestration_4"
    write_jsonl(ORCH_4_FILE, event)


def write_failed(event, error):
    write_jsonl(FAILED_FILE, {
        "error": str(error),
        "event": event
    })