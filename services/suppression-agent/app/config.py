import os
from pathlib import Path

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

INPUT_TOPIC = os.getenv("INPUT_TOPIC", "suppressionInputEvents")
OUTPUT_TOPIC = os.getenv("OUTPUT_TOPIC", "suppressionEvents")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "noc_alarm_system")
ACK_TOPIC = os.getenv("ACK_TOPIC", "suppressionAckEvents")
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

SUPPRESSION_ACK_FILE = DATA_DIR / "suppression_ack_events.jsonl"
SUPPRESSION_OUTPUT_FILE = DATA_DIR / "suppression_output.jsonl"
FAILED_EVENTS_FILE = DATA_DIR / "failed_suppression_events.jsonl"
DECISIONS_FILE = DATA_DIR / "decisions.json"
COMMUNICATION_FILE = DATA_DIR / "communication.json"
MTTA_FILE = DATA_DIR / "mtta.json"
MTTR_FILE = DATA_DIR / "mttr.json"