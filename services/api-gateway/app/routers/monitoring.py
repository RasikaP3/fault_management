from fastapi import APIRouter
from app.database import find_many, find_one_by_field

router = APIRouter()


@router.get("/enriched-events")
def get_enriched_events(limit: int = 50):
    return find_many("enriched_events", limit)


@router.get("/enriched-events/{alarm_id}")
def get_enriched_event(alarm_id: str):
    return find_one_by_field("enriched_events", "alarm_id", alarm_id)


@router.get("/devices")
def get_devices(limit: int = 100):
    return find_many("devices", limit)


@router.get("/topology")
def get_topology(limit: int = 100):
    return find_many("topology", limit)