import os
from pathlib import Path

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

INCIDENT_INPUT_TOPIC = os.getenv("INCIDENT_INPUT_TOPIC", "incidentEvents")
TICKET_TOPIC = os.getenv("TICKET_TOPIC", "ticketEvents")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "noc_alarm_system")

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NOC_LANGUAGE = os.getenv("NOC_LANGUAGE", "English")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

INCIDENT_OUTPUT_FILE = DATA_DIR / "incident_output.jsonl"
FAILED_EVENTS_FILE = DATA_DIR / "failed_incident_events.jsonl"