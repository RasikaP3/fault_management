from pymongo import MongoClient

from app.config import MONGO_URI, MONGO_DB_NAME

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]

engineers_col = db["engineers"]
dispatches_col = db["dispatches"]
field_force_col = db["field_force_events"]
dispatch_ack_events_col = db["dispatch_ack_events"]