import os

# =========================
# 🔗 DATABASE CONFIG
# =========================
MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "noc_alarm_system")

# =========================
# 📡 KAFKA CONFIG
# =========================
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

# =========================
# 📥 INPUT TOPICS
# =========================
RAW_TOPIC = os.getenv("RAW_TOPIC", "rawEvents")
MONITORING_TOPIC = os.getenv("MONITORING_TOPIC", "monitoringTopic")
ENRICHED_TOPIC = os.getenv("ENRICHED_TOPIC", "enrichedEvents")
CLASSIFIED_TOPIC = os.getenv("CLASSIFIED_TOPIC", "classifiedalarms")

COMMUNICATION_1_TOPIC = os.getenv("COMMUNICATION_1_TOPIC", "communication1Events")
SUPPRESSION_TOPIC = os.getenv("SUPPRESSION_TOPIC", "suppressionEvents")
COMMUNICATION_2_TOPIC = os.getenv("COMMUNICATION_2_TOPIC", "communication2Events")
INCIDENT_TOPIC = os.getenv("INCIDENT_TOPIC", "incidentEvents")
TICKET_TOPIC = os.getenv("TICKET_TOPIC", "ticketEvents")
DISPATCH_TOPIC = os.getenv("DISPATCH_TOPIC", "dispatchEvents")
COMMUNICATION_3_TOPIC_INPUT = os.getenv("COMMUNICATION_3_TOPIC_INPUT", "communication3Events")
FINAL_STATUS_TOPIC = os.getenv("FINAL_STATUS_TOPIC", "finalStatusEvents")

# =========================
# 📤 ACK TOPICS
# =========================
FAULT_ACK_TOPIC = os.getenv("FAULT_ACK_TOPIC", "faultAckEvents")
COMMUNICATION_1_ACK_TOPIC = os.getenv("COMMUNICATION_1_ACK_TOPIC", "communication1AckEvents")
COMMUNICATION_2_ACK_TOPIC = os.getenv("COMMUNICATION_2_ACK_TOPIC", "communication2AckEvents")
COMMUNICATION_3_ACK_TOPIC = os.getenv("COMMUNICATION_3_ACK_TOPIC", "communication3AckEvents")

# =========================
# 🗄️ COLLECTION NAMES
# =========================
COLLECTIONS = {
    "raw_events": "raw_events",
    "enriched_events": "enriched_events",
    "classified_alarms": "classified_alarms",
    "suppression_events": "suppression_events",
    "suppression_decisions": "suppression_decisions",
    "incidents": "incidents",
    "tickets": "tickets",
    "dispatches": "dispatches",
    "final_status": "final_status_events",

    # Orchestration (NEW)
    "orch_1": "orchestration_1_events",
    "orch_2": "orchestration_2_events",
    "orch_3": "orchestration_3_events",
    "orch_4": "orchestration_4_events",

    # Communication logs
    "comm_logs": "communication_logs",
    "comm_1_logs": "communication_agent_1_logs",
    "comm_2_logs": "communication_agent_2_logs",
    "comm_3_logs": "communication_agent_3_logs",

    # ACK logs
    "orchestration_acks": "orchestration_ack_logs",
    "suppression_acks": "suppression_ack_events",

    # Network
    "devices": "devices",
    "topology": "topology",

    # Users / Settings
    "users": "users"
}

# =========================
# ⚙️ APP SETTINGS
# =========================
DEFAULT_LIMIT = int(os.getenv("DEFAULT_LIMIT", 50))
MAX_LIMIT = int(os.getenv("MAX_LIMIT", 500))

# =========================
# 📊 DASHBOARD CONFIG
# =========================
DASHBOARD_CONFIG = {
    "recent_activity_limit": 10,
    "top_devices_limit": 10
}