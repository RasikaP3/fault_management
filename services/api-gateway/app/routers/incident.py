from fastapi import APIRouter
from app.database import (
    find_many,
    find_one_by_field,
    find_many_by_query,
    count_docs
)
from app.config import COLLECTIONS

router = APIRouter()


@router.get("/", summary="Get Notifications")
def get_notifications(limit: int = 50):
    return find_many(COLLECTIONS["incidents"], limit)


@router.get("/{notification_id}", summary="Get Notification")
def get_notification(notification_id: str):
    return find_one_by_field(
        COLLECTIONS["incidents"],
        "incident_id",
        notification_id
    )


# @router.get("/status/{status}", summary="Get Notifications By Status")
# def get_notifications_by_status(status: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["incidents"],
#         {"status": status},
#         limit
#     )


# @router.get("/priority/{priority}", summary="Get Notifications By Priority")
# def get_notifications_by_priority(priority: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["incidents"],
#         {"priority": priority},
#         limit
#     )


@router.get("/device/{device_name}", summary="Get Notifications By Device")
def get_notifications_by_device(device_name: str, limit: int = 50):
    return find_many_by_query(
        COLLECTIONS["incidents"],
        {"device_name": device_name},
        limit
    )


@router.get("/summary/stats", summary="Notification Summary")
def notification_summary():
    return {
        "total_incidents": count_docs(COLLECTIONS["incidents"]),
        "new_incidents": count_docs(COLLECTIONS["incidents"], {"status": "new"}),
        "open_incidents": count_docs(COLLECTIONS["incidents"], {"status": "open"}),
        "suppressed_incidents": count_docs(COLLECTIONS["incidents"], {"status": "suppressed"}),
        "closed_incidents": count_docs(COLLECTIONS["incidents"], {"status": "closed"})
    }
