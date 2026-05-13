from fastapi import APIRouter
from app.database import (
    find_many,
    find_one_by_field,
    find_many_by_query,
    count_docs
)
from app.config import COLLECTIONS

router = APIRouter()


# =========================
# 📊 ALL ORCHESTRATION EVENTS
# =========================

@router.get("/events", summary="Get All Orchestration Events")
def get_all_orchestration_events(limit: int = 50):
    return {
        "ingestion": find_many(COLLECTIONS["orch_1"], limit),
        "processing": find_many(COLLECTIONS["orch_2"], limit),
        "incident_handling": find_many(COLLECTIONS["orch_3"], limit),
        "finalization": find_many(COLLECTIONS["orch_4"], limit)
    }


# =========================
# 🔁 ACKS
# =========================

@router.get("/acks", summary="Get All Orchestration Acknowledgements")
def get_orchestration_acks(limit: int = 50):
    return find_many(COLLECTIONS["orchestration_acks"], limit)


# @router.get("/acks/stage/{stage}", summary="Get Acknowledgements by Stage")
# def get_acks_by_stage(stage: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["orchestration_acks"],
#         {"stage": stage},
#         limit
#     )


# =========================
# 1️⃣ INGESTION (Fault → Monitoring)
# =========================

@router.get("/ingestion", summary="Get Ingestion Events (Fault to Monitoring)")
def get_ingestion_events(limit: int = 50):
    return find_many(COLLECTIONS["orch_1"], limit)


@router.get("/ingestion/{alarm_id}", summary="Get Ingestion Event by Alarm ID")
def get_ingestion_by_alarm(alarm_id: str):
    return find_one_by_field(COLLECTIONS["orch_1"], "alarm_id", alarm_id)


# =========================
# 2️⃣ PROCESSING (Alarms → Suppression)
# =========================

@router.get("/processing", summary="Get Processing Events (Alarms to Suppression)")
def get_processing_events(limit: int = 50):
    return find_many(COLLECTIONS["orch_2"], limit)


@router.get("/processing/{alarm_id}", summary="Get Processing Event by Alarm ID")
def get_processing_by_alarm(alarm_id: str):
    return find_one_by_field(COLLECTIONS["orch_2"], "alarm_id", alarm_id)


# =========================
# 3️⃣ INCIDENT HANDLING (Incidents → Ticket)
# =========================

# @router.get("/incident-handling", summary="Get Notification Handling Events")
# def get_incident_events(limit: int = 50):
#     return find_many(COLLECTIONS["orch_3"], limit)


# @router.get("/incident-handling/{alarm_id}", summary="Get Notification Event by Alarm ID")
# def get_incident_by_alarm(alarm_id: str):
#     return find_one_by_field(COLLECTIONS["orch_3"], "alarm_id", alarm_id)


# =========================
# 4️⃣ FINALIZATION (Dispatch → Final Status)
# =========================

@router.get("/finalization", summary="Get Final Status Events")
def get_finalization_events(limit: int = 50):
    return find_many(COLLECTIONS["orch_4"], limit)


@router.get("/finalization/{ticket_id}", summary="Get Final Status by Ticket ID")
def get_finalization_by_ticket(ticket_id: str):
    return find_one_by_field(COLLECTIONS["orch_4"], "ticket_id", ticket_id)


# =========================
# 📊 SUMMARY
# =========================

@router.get("/summary", summary="Get Orchestration Summary")
def orchestration_summary():
    return {
        "ingestion_events": count_docs(COLLECTIONS["orch_1"]),
        "processing_events": count_docs(COLLECTIONS["orch_2"]),
        "incident_events": count_docs(COLLECTIONS["orch_3"]),
        "final_events": count_docs(COLLECTIONS["orch_4"]),
        "total_acks": count_docs(COLLECTIONS["orchestration_acks"])
    }


# =========================
# 📢 FINAL STATUS
# =========================

@router.get("/final-status", summary="Get Final System Status")
def get_final_status(limit: int = 50):
    return find_many(COLLECTIONS["final_status"], limit)