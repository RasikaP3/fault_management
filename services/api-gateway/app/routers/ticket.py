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
# 🎫 TICKETS
# =========================

@router.get("/")
def get_tickets(limit: int = 50):
    return find_many(COLLECTIONS["tickets"], limit)


@router.get("/{ticket_id}")
def get_ticket(ticket_id: str):
    return find_one_by_field(
        COLLECTIONS["tickets"],
        "ticket_id",
        ticket_id
    )


# =========================
# 🔍 FILTERING
# =========================

@router.get("/status/{status}")
def get_tickets_by_status(status: str, limit: int = 50):
    return find_many_by_query(
        COLLECTIONS["tickets"],
        {"ticket_status": status},
        limit
    )


@router.get("/priority/{priority}")
def get_tickets_by_priority(priority: str, limit: int = 50):
    return find_many_by_query(
        COLLECTIONS["tickets"],
        {"priority": priority},
        limit
    )


# @router.get("/device/{device_name}")
# def get_tickets_by_device(device_name: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["tickets"],
#         {"device_name": device_name},
#         limit
#     )


# @router.get("/incident/{incident_id}")
# def get_tickets_by_incident(incident_id: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["tickets"],
#         {"incident_id": incident_id},
#         limit
#     )


# =========================
# 📊 SUMMARY
# =========================

@router.get("/summary/stats")
def ticket_summary():
    return {
        "total_tickets": count_docs(COLLECTIONS["tickets"]),
        "open_tickets": count_docs(
            COLLECTIONS["tickets"],
            {"ticket_status": "OPEN"}
        ),
        "closed_tickets": count_docs(
            COLLECTIONS["tickets"],
            {"ticket_status": "CLOSED"}
        ),
        "p1_tickets": count_docs(
            COLLECTIONS["tickets"],
            {"priority": "P1"}
        ),
        "p2_tickets": count_docs(
            COLLECTIONS["tickets"],
            {"priority": "P2"}
        )
    }


@router.get("/sla/compliance")
def sla_compliance():
    total = count_docs(COLLECTIONS["tickets"])

    if total == 0:
        return {
            "total": 0,
            "within_sla": 0,
            "breached": 0,
            "compliance_percent": 0
        }

    breached = count_docs(
        COLLECTIONS["tickets"],
        {"sla_status": "BREACHED"}
    )

    within_sla = total - breached

    return {
        "total": total,
        "within_sla": within_sla,
        "breached": breached,
        "compliance_percent": round((within_sla / total) * 100, 2)
    }


# =========================
# 🚚 DISPATCH REQUESTS
# =========================

@router.get("/dispatch-requests/all")
def get_dispatch_requests(limit: int = 50):
    return find_many("dispatch_requests", limit)


@router.get("/dispatch-requests/{ticket_id}")
def get_dispatch_request(ticket_id: str):
    return find_one_by_field(
        "dispatch_requests",
        "ticket.ticket_id",
        ticket_id
    )