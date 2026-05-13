from datetime import datetime, timedelta
from pymongo import MongoClient
from bson import ObjectId

from app.config import MONGO_URI, MONGO_DB_NAME

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]


def clean_doc(doc):
    if isinstance(doc, list):
        return [clean_doc(item) for item in doc]

    if isinstance(doc, dict):
        return {
            key: clean_doc(value)
            for key, value in doc.items()
        }

    if isinstance(doc, ObjectId):
        return str(doc)

    if isinstance(doc, datetime):
        return doc.isoformat()

    return doc


def find_many(collection_name, limit=50):
    collection = db[collection_name]
    docs = list(collection.find().sort("_id", -1).limit(limit))
    return clean_doc(docs)


def find_one_by_field(collection_name, field, value):
    collection = db[collection_name]
    doc = collection.find_one({field: value})
    return clean_doc(doc)


def count_docs(collection_name, query=None):
    collection = db[collection_name]
    return collection.count_documents(query or {})


def find_many_by_query(collection_name, query=None, limit=50):
    collection = db[collection_name]
    docs = list(collection.find(query or {}).sort("_id", -1).limit(limit))
    return clean_doc(docs)


def aggregate(collection_name, pipeline):
    collection = db[collection_name]
    docs = list(collection.aggregate(pipeline))
    return clean_doc(docs)


def get_collection(collection_name):
    return db[collection_name]


# =========================
# DASHBOARD HELPERS
# =========================

def get_dashboard_summary():
    return {
        "active_alarms": count_docs("suppression_events", {"status": "OPEN"}),
        "open_tickets": count_docs("tickets", {"ticket_status": "OPEN"}),
        "resolved_today": count_docs("tickets", {"ticket_status": "RESOLVED"}),
        "systems_online": count_docs("devices"),
        "offline_online": count_docs("suppression_events", {"severity": "critical"})
    }


def get_alarm_distribution():
    pipeline = [
        {
            "$group": {
                "_id": "$severity",
                "count": {"$sum": 1}
            }
        }
    ]

    return aggregate("classified_alarms", pipeline)


def get_ticket_status_summary():
    pipeline = [
        {
            "$group": {
                "_id": "$ticket_status",
                "count": {"$sum": 1}
            }
        }
    ]

    return aggregate("tickets", pipeline)


def get_faults_by_location():
    pipeline = [
        {
            "$group": {
                "_id": "$location",
                "count": {"$sum": 1}
            }
        }
    ]

    return aggregate("enriched_events", pipeline)


def get_faults_by_severity():
    pipeline = [
        {
            "$group": {
                "_id": "$severity",
                "count": {"$sum": 1}
            }
        }
    ]

    return aggregate("classified_alarms", pipeline)


def get_top_affected_devices(limit=10):
    pipeline = [
        {
            "$group": {
                "_id": "$device_name",
                "faults": {"$sum": 1},
                "last_priority": {"$last": "$priority"},
                "last_severity": {"$last": "$severity"}
            }
        },
        {
            "$sort": {
                "faults": -1
            }
        },
        {
            "$limit": limit
        }
    ]

    return aggregate("classified_alarms", pipeline)


def get_recent_activities(limit=10):
    collections = [
        ("suppression_events", "Suppression decision completed"),
        ("incidents", "Incident created"),
        ("tickets", "Ticket created"),
        ("dispatches", "Ticket dispatched"),
        ("notification_events", "Notification generated")
    ]

    activities = []

    for collection_name, label in collections:
        docs = find_many(collection_name, limit=limit)

        for doc in docs[:3]:
            activities.append({
                "source": collection_name,
                "message": label,
                "alarm_id": doc.get("alarm_id"),
                "incident_id": doc.get("incident_id"),
                "ticket_id": doc.get("ticket_id") or doc.get("ticket", {}).get("ticket_id"),
                "createdAt": (
                    doc.get("createdAt")
                    or doc.get("created_at")
                    or doc.get("processedAt")
                    or doc.get("dispatch_time")
                )
            })

    return activities[:limit]