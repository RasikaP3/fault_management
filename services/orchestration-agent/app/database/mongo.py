from pymongo import MongoClient
from app.config import MONGO_URI, MONGO_DB_NAME

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]

orchestration_1_events_col = db["orchestration_1_events"]
orchestration_2_events_col = db["orchestration_2_events"]
orchestration_3_events_col = db["orchestration_3_events"]
orchestration_4_logs_col = db["orchestration_4_logs"]

orchestration_ack_logs_col = db["orchestration_ack_logs"]
final_status_col = db["final_status_events"]