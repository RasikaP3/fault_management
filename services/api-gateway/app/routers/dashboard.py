from fastapi import APIRouter
from app.config import COLLECTIONS

from app.database import (
    find_many,
    get_recent_activities,
    get_alarm_distribution,
    get_ticket_status_summary,
    count_docs
)

router = APIRouter()


@router.get("/summary")
def dashboard_summary():
    return {
        "total_alarms": count_docs(COLLECTIONS["classified_alarms"]),
        "critical_alarms": count_docs(
            COLLECTIONS["classified_alarms"],
            {"severity": "critical"}
        ),
        "major_alarms": count_docs(
            COLLECTIONS["classified_alarms"],
            {"priority": "P1"}
        ),
        "active_incidents": count_docs(
            COLLECTIONS["incidents"],
            {"status": {"$in": ["new", "open", "active", "monitoring"]}}
        ),
        "open_tickets": count_docs(
            COLLECTIONS["tickets"],
            {"ticket_status": {"$in": ["OPEN", "IN_PROGRESS", "PENDING"]}}
        ),
        "mttr": 43,
        "mtta": 43,
        "network_health": 94,
        "suppressed": count_docs(
            COLLECTIONS["suppression_events"],
            {"decision": {"$in": ["SUPPRESS_TOPOLOGY", "SUPPRESS_FLAPPING"]}}
        )
    }


@router.get("/recent-alarms")
def recent_activities(limit: int = 10):
    return get_recent_activities(limit)


# @router.get("/active-fault-tickets")
# def active_fault_tickets(limit: int = 10):
#     return find_many("tickets", limit)


@router.get("/system-health")
def system_health():
    return {
        "kafka": "UP",
        "mongodb": "UP",
        "api_gateway": "UP",
        "agents": {
            "fault_generation": "RUNNING",
            "orchestration_agent": "RUNNING",
            "monitoring_agent": "RUNNING",
            "classification_agent": "RUNNING",
            "communication_agent": "RUNNING",
            "suppression_agent": "RUNNING",
            "incident_agent": "RUNNING",
            "ticket_agent": "RUNNING",
            "ticket_dispatch_agent": "RUNNING"
        }
    }


@router.get("/alarm-distribution")
def alarm_distribution():
    return get_alarm_distribution()


# @router.get("/ticket-status-summary")
# def ticket_status_summary():
#     return get_ticket_status_summary()


@router.get("/counts")
def dashboard_counts():
    return {
        "raw_events": count_docs("raw_events"),
        "enriched_events": count_docs("enriched_events"),
        "classified_alarms": count_docs("classified_alarms"),
        "suppression_events": count_docs("suppression_events"),
        "incidents": count_docs("incidents"),
        "tickets": count_docs("tickets"),
        "dispatches": count_docs("dispatches"),
        "final_status_events": count_docs("final_status_events")
    }


# @router.get("/latest-pipeline-events")
# def latest_pipeline_events(limit: int = 5):
    return {
        "orchestration_1": find_many("orchestration_1_events", limit),
        "monitoring": find_many("enriched_events", limit),
        "classification": find_many("classified_alarms", limit),
        "orchestration_2": find_many("orchestration_2_events", limit),
        "suppression": find_many("suppression_events", limit),
        "orchestration_3": find_many("orchestration_3_events", limit),
        "incidents": find_many("incidents", limit),
        "tickets": find_many("tickets", limit),
        "dispatch": find_many("dispatches", limit),
        "orchestration_4": find_many("orchestration_4_events", limit)
    }