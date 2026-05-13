from fastapi import APIRouter, Query
from app.database import (
    find_many,
    find_one_by_field,
    find_many_by_query
)
from app.config import COLLECTIONS

router = APIRouter()


# =========================
# 🚚 ALL DISPATCHES
# =========================

@router.get("/")
def get_dispatches(limit: int = 50):
    return find_many(COLLECTIONS["dispatches"], limit)


# =========================
# 🔍 GET DISPATCH BY TICKET
# =========================

@router.get("/{ticket_id}")
def get_dispatch(ticket_id: str):
    return find_one_by_field(
        COLLECTIONS["dispatches"],
        "ticket.ticket_id",
        ticket_id
    )


# =========================
# 👷 FIELD FORCE EVENTS
# =========================

# @router.get("/field-force/events")
# def get_field_force_events(limit: int = 50):
#     return find_many("field_force_events", limit)


# =========================
# 📊 DISPATCH BY STATUS
# =========================

# @router.get("/status/{status}")
# def get_dispatch_by_status(status: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["dispatches"],
#         {"status": status},
#         limit
#     )


# =========================
# 👨‍🔧 DISPATCH BY ENGINEER
# =========================

@router.get("/engineer/{engineer_id}")
def get_dispatch_by_engineer(engineer_id: str, limit: int = 50):
    return find_many_by_query(
        COLLECTIONS["dispatches"],
        {"assigned_engineer.engineer_id": engineer_id},
        limit
    )


# =========================
# ⏱ ACTIVE DISPATCHES
# =========================

@router.get("/active")
def get_active_dispatches(limit: int = 50):
    return find_many_by_query(
        COLLECTIONS["dispatches"],
        {"status": {"$in": ["ASSIGNED", "IN_PROGRESS"]}},
        limit
    )


# =========================
# ✅ COMPLETED DISPATCHES
# =========================

@router.get("/completed")
def get_completed_dispatches(limit: int = 50):
    return find_many_by_query(
        COLLECTIONS["dispatches"],
        {"status": "COMPLETED"},
        limit
    )


# =========================
# 📍 LIVE TRACKING (Figma Map)
# =========================

# @router.get("/tracking/live")
# def get_live_tracking(limit: int = 50):
#     return find_many("field_force_events", limit)


# =========================
# 📦 DISPATCH SUMMARY (Dashboard)
# =========================

@router.get("/summary")
def dispatch_summary():
    return {
        "total_dispatches": len(find_many(COLLECTIONS["dispatches"], 1000)),
        "active": len(find_many_by_query(
            COLLECTIONS["dispatches"],
            {"status": {"$in": ["ASSIGNED", "IN_PROGRESS"]}},
            1000
        )),
        "completed": len(find_many_by_query(
            COLLECTIONS["dispatches"],
            {"status": "COMPLETED"},
            1000
        ))
    }