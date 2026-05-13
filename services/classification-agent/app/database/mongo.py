from pymongo import MongoClient

from app.config import MONGO_URI, MONGO_DB_NAME

client = MongoClient(MONGO_URI)

db = client[MONGO_DB_NAME]

alarms_collection = db["alarms"]
classified_alarms_collection = db["classified_alarms"]