import os
from pathlib import Path

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

MONITORING_TOPIC = os.getenv("MONITORING_TOPIC", "monitoringTopic")
STRUCTURED_TOPIC = os.getenv("STRUCTURED_TOPIC", "enrichedEvents")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "noc_alarm_system")

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

MONITORING_OUTPUT_FILE = DATA_DIR / "monitoring_agent_output.jsonl"
FAILED_EVENTS_FILE = DATA_DIR / "failed_monitoring_events.jsonl"