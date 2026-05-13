import json
from datetime import datetime, timezone
from pathlib import Path

from app.config import (
    SUPPRESSION_OUTPUT_FILE,
    FAILED_EVENTS_FILE,
    DECISIONS_FILE,
    COMMUNICATION_FILE,
    MTTA_FILE,
    MTTR_FILE
)


def ensure_parent(file_path):
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)


def write_suppression_event(event):
    ensure_parent(SUPPRESSION_OUTPUT_FILE)

    payload = {
        "processedAt": datetime.now(timezone.utc).isoformat(),
        "event": event
    }

    with open(SUPPRESSION_OUTPUT_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")
        file.flush()


def write_failed_event(event, error):
    ensure_parent(FAILED_EVENTS_FILE)

    payload = {
        "failedAt": datetime.now(timezone.utc).isoformat(),
        "error": str(error),
        "event": event
    }

    with open(FAILED_EVENTS_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")
        file.flush()


def dump_json(file_path, data):
    ensure_parent(file_path)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
        file.flush()


def flush_memory_files(decisions, communication_logs, mtta_records, mttr_records):
    dump_json(DECISIONS_FILE, decisions)
    dump_json(COMMUNICATION_FILE, communication_logs)
    dump_json(MTTA_FILE, mtta_records)
    dump_json(MTTR_FILE, mttr_records)