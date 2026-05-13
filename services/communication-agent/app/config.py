import os
from pathlib import Path

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

CLASSIFIED_TOPIC = os.getenv("CLASSIFIED_TOPIC", "classifiedalarms")
ORCHESTRATION_TOPIC = os.getenv("ORCHESTRATION_TOPIC", "orchestrationTopic")


SUPPRESSION_TOPIC = os.getenv("SUPPRESSION_TOPIC", "suppressionEvents")
SUPPRESSION_ACK_TOPIC = os.getenv("SUPPRESSION_ACK_TOPIC", "suppressionAckEvents")

INCIDENT_TOPIC = os.getenv("INCIDENT_TOPIC", "incidentEvents")

DISPATCH_COMPLETED_TOPIC = os.getenv("DISPATCH_COMPLETED_TOPIC","dispatchCompletedEvents")
DISPATCH_ACK_TOPIC = os.getenv("DISPATCH_ACK_TOPIC","dispatchAckEvents")

COMMUNICATION_1_OUTPUT_TOPIC = os.getenv("COMMUNICATION_1_OUTPUT_TOPIC", "communication1Events")
COMMUNICATION_2_OUTPUT_TOPIC = os.getenv("COMMUNICATION_2_OUTPUT_TOPIC", "communication2Events")
COMMUNICATION_3_OUTPUT_TOPIC = os.getenv("COMMUNICATION_3_OUTPUT_TOPIC", "communication3Events")

COMMUNICATION_1_ACK_TOPIC = os.getenv("COMMUNICATION_1_ACK_TOPIC", "communication1AckEvents")
COMMUNICATION_2_ACK_TOPIC = os.getenv("COMMUNICATION_2_ACK_TOPIC", "communication2AckEvents")
COMMUNICATION_3_ACK_TOPIC = os.getenv("COMMUNICATION_3_ACK_TOPIC", "communication3AckEvents")

DISPATCH_COMPLETED_TOPIC = os.getenv("DISPATCH_COMPLETED_TOPIC","dispatchCompletedEvents")


COMMUNICATION_3_ACK_TOPIC = os.getenv("COMMUNICATION_3_ACK_TOPIC","communication3AckEvents")

NOC_LANGUAGE = os.getenv("NOC_LANGUAGE", "English")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "noc_alarm_system")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

COMMUNICATION_AGENT_1_FILE = DATA_DIR / "communication_agent_1_output.jsonl"
COMMUNICATION_AGENT_1_ACK_FILE = DATA_DIR / "communication_agent_1_ack_output.jsonl"
COMMUNICATION_AGENT_2_FILE = DATA_DIR / "communication_agent_2_output.jsonl"
COMMUNICATION_AGENT_2_ACK_FILE = DATA_DIR / "communication_agent_2_ack_output.jsonl"
COMMUNICATION_AGENT_3_FILE = DATA_DIR / "communication_agent_3_output.jsonl"
COMMUNICATION_AGENT_3_ACK_FILE = DATA_DIR / "communication_agent_3_ack_output.jsonl"

FAILED_AGENT_1_FILE = DATA_DIR / "failed_communication_agent_1.jsonl"
FAILED_AGENT_2_FILE = DATA_DIR / "failed_communication_agent_2.jsonl"
FAILED_AGENT_3_FILE = DATA_DIR / "failed_communication_agent_3.jsonl"