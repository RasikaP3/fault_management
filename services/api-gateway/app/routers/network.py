from fastapi import APIRouter
from app.database import (
    find_many,
    find_one_by_field,
    find_many_by_query,
    count_docs
)
from app.config import COLLECTIONS

router = APIRouter()


@router.get("/devices")
def get_devices(limit: int = 100):
    return find_many(COLLECTIONS["devices"], limit)


@router.get("/devices/{device_name}")
def get_device(device_name: str):
    return find_one_by_field(
        COLLECTIONS["devices"],
        "device_name",
        device_name
    )


@router.get("/topology")
def get_topology(limit: int = 100):
    return find_many(COLLECTIONS["topology"], limit)


@router.get("/topology/{device_name}")
def get_device_topology(device_name: str):
    return find_many_by_query(
        COLLECTIONS["topology"],
        {
            "$or": [
                {"source": device_name},
                {"destination": device_name}
            ]
        },
        limit=100
    )


@router.get("/alerts")
def get_network_alerts(limit: int = 50):
    return find_many(COLLECTIONS["classified_alarms"], limit)


@router.get("/alerts/device/{device_name}")
def get_alerts_by_device(device_name: str, limit: int = 50):
    return find_many_by_query(
        COLLECTIONS["classified_alarms"],
        {"device_name": device_name},
        limit
    )


@router.get("/alerts/location/{location}")
def get_alerts_by_location(location: str, limit: int = 50):
    return find_many_by_query(
        COLLECTIONS["classified_alarms"],
        {"location": location},
        limit
    )


@router.get("/alert-summary")
def get_alert_summary():
    return {
        "devices": count_docs(COLLECTIONS["devices"]),
        "topology_links": count_docs(COLLECTIONS["topology"]),
        "active_alerts": count_docs(COLLECTIONS["classified_alarms"], {"status": "OPEN"}),
        "critical_alerts": count_docs(COLLECTIONS["classified_alarms"], {"severity": "critical"}),
        "warning_alerts": count_docs(COLLECTIONS["classified_alarms"], {"severity": "warning"})
    }