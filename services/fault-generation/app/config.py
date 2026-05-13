import os
from pathlib import Path

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")
TOPIC_NAME = os.getenv("TOPIC_NAME", "rawEvents")
ACK_TOPIC = os.getenv("ACK_TOPIC", "faultAckEvents")

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = DATA_DIR / "network_events.json"
ACK_FILE = DATA_DIR / "ack_events.jsonl"

MAX_EVENTS = 100
EVENT_INTERVAL_SECONDS = 2