import os
from pathlib import Path

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

INPUT_TOPIC = os.getenv("INPUT_TOPIC", "dispatchEvents")
OUTPUT_TOPIC = os.getenv("OUTPUT_TOPIC", "dispatchCompletedEvents")
FIELD_FORCE_TOPIC = os.getenv("FIELD_FORCE_TOPIC", "fieldForceEvents")

DISPATCH_ACK_TOPIC = os.getenv("DISPATCH_ACK_TOPIC", "dispatchAckEvents")


MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "noc_alarm_system")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DISPATCH_OUTPUT_FILE = DATA_DIR / "dispatch_output.jsonl"
FAILED_EVENTS_FILE = DATA_DIR / "failed_dispatch_events.jsonl"
DISPATCH_ACK_FILE = DATA_DIR / "dispatch_ack_events.jsonl"