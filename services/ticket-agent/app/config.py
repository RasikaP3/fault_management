import os
from pathlib import Path

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

INPUT_TOPIC = os.getenv("INPUT_TOPIC", "ticketEvents")
DISPATCH_TOPIC = os.getenv("DISPATCH_TOPIC", "dispatchEvents")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "noc_alarm_system")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

TICKET_OUTPUT_FILE = DATA_DIR / "ticket_output.jsonl"
FAILED_EVENTS_FILE = DATA_DIR / "failed_ticket_events.jsonl"