from pymongo import MongoClient

from app.config import MONGO_URI, MONGO_DB_NAME

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]

tickets_col = db["tickets"]
dispatch_requests_col = db["dispatch_requests"]