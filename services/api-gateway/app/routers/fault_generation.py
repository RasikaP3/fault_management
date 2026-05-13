from fastapi import APIRouter
from app.database import find_many, find_one_by_field, find_many_by_query, count_docs
from app.config import COLLECTIONS

router = APIRouter()


@router.get("/raw-events")
def get_raw_events(limit: int = 50):
    return find_many(COLLECTIONS["raw_events"], limit)


@router.get("/raw-events/{alarm_id}")
def get_raw_event(alarm_id: str):
    return find_one_by_field(
        COLLECTIONS["raw_events"],
        "alarm_id",
        alarm_id
    )


# @router.get("/by-device/{device_name}")
# def get_raw_events_by_device(device_name: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["raw_events"],
#         {"device_name": device_name},
#         limit
#     )


# @router.get("/by-source/{source}")
# def get_raw_events_by_source(source: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["raw_events"],
#         {"source": source},
#         limit
#     )


# @router.get("/by-severity/{severity}")
# def get_raw_events_by_severity(severity: str, limit: int = 50):
#     return find_many_by_query(
#         COLLECTIONS["raw_events"],
#         {"severity": severity},
#         limit
#     )


@router.get("/summary")
def fault_generation_summary():
    return {
        "total_raw_events": count_docs(COLLECTIONS["raw_events"]),
        "critical_events": count_docs(COLLECTIONS["raw_events"], {"severity": "critical"}),
        "warning_events": count_docs(COLLECTIONS["raw_events"], {"severity": "warning"})
    }