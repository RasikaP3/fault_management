from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException

from app.database import db, clean_doc
from app.config import COLLECTIONS

router = APIRouter()


# =========================
# 👤 USERS
# =========================

@router.get("/users")
def get_users(limit: int = 50):
    users = list(db[COLLECTIONS["users"]].find().limit(limit))

    for user in users:
        user.pop("password", None)

    return clean_doc(users)


@router.post("/users")
def create_user(user: dict):
    user["createdAt"] = datetime.now(timezone.utc).isoformat()

    result = db[COLLECTIONS["users"]].insert_one(user)

    return {
        "message": "User created",
        "user_id": str(result.inserted_id)
    }


@router.delete("/users/{user_id}")
def delete_user(user_id: str):
    result = db[COLLECTIONS["users"]].delete_one({"_id": user_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")

    return {"message": "User deleted"}


# =========================
# 🌐 NETWORK SETTINGS
# =========================

@router.get("/network")
def get_network_settings():
    return {
        "default_region": "DC1",
        "redundancy_enabled": True,
        "topology_refresh_interval": "30s"
    }


# =========================
# 🔔 ALERT SETTINGS
# =========================

@router.get("/alerts")
def get_alert_settings():
    return {
        "critical_threshold": 90,
        "warning_threshold": 70,
        "notification_channels": ["email", "sms"]
    }


# =========================
# ⚙️ SYSTEM SETTINGS
# =========================

@router.get("/system")
def get_system_settings():
    return {
        "kafka_broker": "kafka:9092",
        "mongo_db": "noc_alarm_system",
        "environment": "production"
    }


# =========================
# 🧩 FEATURE FLAGS
# =========================

@router.get("/features")
def get_feature_flags():
    return {
        "auto_suppression": True,
        "auto_ticketing": True,
        "ai_classification": True
    }