import os
from pathlib import Path

# =========================
# Kafka
# =========================

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

# =========================
# Orchestration inputs
# =========================

RAW_TOPIC = os.getenv("RAW_TOPIC", "rawEvents")

COMMUNICATION_1_TOPIC = os.getenv(
    "COMMUNICATION_1_TOPIC",
    "communication1Events"
)

COMMUNICATION_2_TOPIC = os.getenv(
    "COMMUNICATION_2_TOPIC",
    "communication2Events"
)

COMMUNICATION_3_TOPIC_INPUT = os.getenv(
    "COMMUNICATION_3_TOPIC_INPUT",
    "communication3Events"
)

# =========================
# Orchestration outputs
# =========================

MONITORING_TOPIC = os.getenv(
    "MONITORING_TOPIC",
    "monitoringTopic"
)

SUPPRESSION_TOPIC = os.getenv(
    "SUPPRESSION_TOPIC",
    "suppressionInputEvents"
)

INCIDENT_TOPIC = os.getenv(
    "INCIDENT_TOPIC",
    "incidentEvents"
)

FINAL_STATUS_TOPIC = os.getenv(
    "FINAL_STATUS_TOPIC",
    "finalStatusEvents"
)

# =========================
# ACK topics
# =========================

FAULT_ACK_TOPIC = os.getenv(
    "FAULT_ACK_TOPIC",
    "faultAckEvents"
)

COMMUNICATION_1_ACK_TOPIC = os.getenv(
    "COMMUNICATION_1_ACK_TOPIC",
    "communication1AckEvents"
)

COMMUNICATION_2_ACK_TOPIC = os.getenv(
    "COMMUNICATION_2_ACK_TOPIC",
    "communication2AckEvents"
)

COMMUNICATION_3_ACK_TOPIC = os.getenv(
    "COMMUNICATION_3_ACK_TOPIC",
    "communication3AckEvents"
)


# =========================
# MongoDB
# =========================

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://mongodb:27017"
)

MONGO_DB_NAME = os.getenv(
    "MONGO_DB_NAME",
    "noc_alarm_system"
)

# =========================
# Data folder
# Docker path: /app/app/data
# Host path: services/orchestration-agent/app/data
# =========================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

ORCH_1_FILE = DATA_DIR / "orchestration_agent_1_output.jsonl"
ORCH_2_FILE = DATA_DIR / "orchestration_agent_2_output.jsonl"
ORCH_3_FILE = DATA_DIR / "orchestration_agent_3_output.jsonl"
ORCH_4_FILE = DATA_DIR / "orchestration_agent_4_output.jsonl"

FAILED_FILE = DATA_DIR / "failed_orchestration_events.jsonl"