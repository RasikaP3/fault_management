import os
from pathlib import Path

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

INPUT_TOPIC = os.getenv("INPUT_TOPIC", "enrichedEvents")
OUTPUT_TOPIC = os.getenv("OUTPUT_TOPIC", "classifiedalarms")


MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "noc_alarm_system")

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

CLASSIFIED_OUTPUT_FILE = DATA_DIR / "classifiedalarms_output.jsonl"
FAILED_EVENTS_FILE = DATA_DIR / "failed_classification_events.jsonl"
FAISS_STORE_FILE = DATA_DIR / "faiss_store.json"