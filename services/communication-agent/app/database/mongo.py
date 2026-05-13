from pymongo import MongoClient

from app.config import MONGO_URI, MONGO_DB_NAME

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]

final_alarms_col = db["final_alarms"]
communication_logs_col = db["communication_logs"]

communication_agent_1_logs_col = db["communication_agent_1_logs"]
communication_ack_logs_col = db["communication_ack_logs"]
communication_agent_2_logs_col = db["communication_agent_2_logs"]
communication_agent_3_logs_col = db["communication_agent_3_logs"]


suppression_ack_events_col = db["suppression_ack_events"]
dispatch_ack_events_col = db["dispatch_ack_events"]
notification_events_col = db["notification_events"]