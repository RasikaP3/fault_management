from pymongo import MongoClient

from app.config import MONGO_URI, MONGO_DB_NAME

client = MongoClient(MONGO_URI)

db = client[MONGO_DB_NAME]

devices_col = db["devices"]
topology_col = db["topology"]
services_col = db["services"]
customers_col = db["customers"]
raw_events_col = db["raw_events"]
enriched_events_col = db["enriched_events"]