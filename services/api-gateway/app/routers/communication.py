from fastapi import APIRouter
from app.database import find_many, find_one_by_field
from app.config import COLLECTIONS

router = APIRouter()


# =========================
# 🔔 ALARMS (After Classification)
# Sends alarms forward to orchestration
# =========================

@router.get("/alarms/events", summary="Get Alarm Events (After Classification)")
def get_alarm_events(limit: int = 50):
    return find_many(COLLECTIONS["comm_1_logs"], limit)


@router.get("/alarms/acks", summary="Get Alarm Acknowledgements")
def get_alarm_acks(limit: int = 50):
    return find_many(COLLECTIONS["orchestration_acks"], limit)


# =========================
# 🚨 INCIDENTS (After Suppression)
# Sends incidents forward for ticketing
# =========================

@router.get("/incidents/events", summary="Get Notification Events (After Suppression)")
def get_incident_events(limit: int = 50):
    return find_many(COLLECTIONS["comm_2_logs"], limit)


@router.get("/incidents/acks", summary="Get Notification Acknowledgements")
def get_incident_acks(limit: int = 50):
    return find_many(COLLECTIONS["orchestration_acks"], limit)


# =========================
# 📢 UPDATES (After Dispatch)
# Sends final updates/notifications
# =========================

@router.get("/updates/events", summary="Get Final Update Events (After Dispatch)")
def get_update_events(limit: int = 50):
    return find_many(COLLECTIONS["comm_3_logs"], limit)


@router.get("/updates/acks", summary="Get Update Acknowledgements")
def get_update_acks(limit: int = 50):
    return find_many(COLLECTIONS["orchestration_acks"], limit)

@router.get("/alarms/acks", summary="Get Alarm Acknowledgements")
def get_alarm_acks(limit: int = 50):
    return find_many(COLLECTIONS["communication_ack_logs"], limit)


@router.get("/incidents/acks", summary="Get Notification Acknowledgements")
def get_incident_acks(limit: int = 50):
    return find_many(COLLECTIONS["suppression_acks"], limit)


@router.get("/updates/acks", summary="Get Final Update Acknowledgements")
def get_update_acks(limit: int = 50):
    return find_many(COLLECTIONS["dispatch_ack_events"], limit)