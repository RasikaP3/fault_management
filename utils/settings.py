import os
from dotenv import load_dotenv

load_dotenv()

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP")

INCIDENT_TOPIC = os.getenv("INCIDENT_TOPIC")
TICKET_TOPIC = os.getenv("TICKET_TOPIC")
DISPATCH_TOPIC = os.getenv("DISPATCH_TOPIC")
FIELD_FORCE_TOPIC = os.getenv("FIELD_FORCE_TOPIC")

# ✅ FIXED NAME
ORCHESTRATOR_TOPIC = os.getenv("ORCHESTRATION_TOPIC")

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NOC_LANGUAGE = os.getenv("NOC_LANGUAGE", "English")

MONGO_URI = os.getenv("MONGO_URI")

def validate_env():
    required = [
        "KAFKA_BOOTSTRAP",
        "INCIDENT_TOPIC",
        "TICKET_TOPIC",
        "DISPATCH_TOPIC",
        "FIELD_FORCE_TOPIC",
        "ORCHESTRATION_TOPIC",
        "NVIDIA_API_KEY",
        "MONGO_URI"
    ]

    for r in required:
        if not os.getenv(r):
            raise ValueError(f"❌ Missing ENV: {r}")

validate_env()