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
# 📥 SUPPRESSION EVENTS
# =========================

@router.get("/events")
def get_suppression_events(limit: int = 50):
    return find_many(COLLECTIONS["suppression_events"], limit)


@router.get("/events/{alarm_id}")
def get_suppression_event(alarm_id: str):
    return find_one_by_field(
        COLLECTIONS["suppression_events"],
        "alarm_id",
        alarm_id
    )


# =========================
# 🧠 SUPPRESSION DECISIONS
# =========================

@router.get("/decisions")
def get_suppression_decisions(limit: int = 50):
    return find_many(COLLECTIONS["suppression_decisions"], limit)


@router.get("/decisions/{alarm_id}")
def get_decision_by_alarm(alarm_id: str):
    return find_one_by_field(
        COLLECTIONS["suppression_decisions"],
        "alarm_id",
        alarm_id
    )


# =========================
# 🔍 FILTERING APIs
# =========================

# @router.get("/decision/{decision}")
# def get_by_decision(decision: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["suppression_events"],
#         {"decision": decision},
#         limit
#     )


# @router.get("/device/{device_name}")
# def get_by_device(device_name: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["suppression_events"],
#         {"device_name": device_name},
#         limit
#     )


# @router.get("/status/{status}")
# def get_by_status(status: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["suppression_events"],
#         {"status": status},
#         limit
#     )


# =========================
# 📊 SUMMARY (Figma cards)
# =========================

@router.get("/summary")
def suppression_summary():
    return {
        "total_events": count_docs(COLLECTIONS["suppression_events"]),
        "suppressed_topology": count_docs(
            COLLECTIONS["suppression_events"],
            {"decision": "SUPPRESS_TOPOLOGY"}
        ),
        "suppressed_flapping": count_docs(
            COLLECTIONS["suppression_events"],
            {"decision": "SUPPRESS_FLAPPING"}
        ),
        "incident_created": count_docs(
            COLLECTIONS["suppression_events"],
            {"decision": "CREATE_INCIDENT"}
        )
    }


# =========================
# 📡 ACK EVENTS (from communication_agent_2)
# =========================

# @router.get("/acks")
# def get_suppression_acks(limit: int = 50):
#     return find_many(COLLECTIONS["suppression_acks"], limit)


# @router.get("/acks/{alarm_id}")
# def get_ack_by_alarm(alarm_id: str):
#     return find_one_by_field(
#         COLLECTIONS["suppression_acks"],
#         "ack.alarm_id",
#         alarm_id
#     )