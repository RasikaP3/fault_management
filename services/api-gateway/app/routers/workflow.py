from fastapi import APIRouter

from app.database import find_many, count_docs
from app.config import COLLECTIONS

router = APIRouter()


@router.get("/live-status")
def live_status():
    return {
        "flow": [
            {
                "stage": "fault-generation",
                "topic": "rawEvents",
                "count": count_docs(COLLECTIONS["raw_events"])
            },
            {
                "stage": "orchestration-1",
                "topic": "monitoringTopic",
                "count": count_docs(COLLECTIONS["orch_1"])
            },
            {
                "stage": "monitoring",
                "topic": "enrichedEvents",
                "count": count_docs(COLLECTIONS["enriched_events"])
            },
            {
                "stage": "classification",
                "topic": "classifiedalarms",
                "count": count_docs(COLLECTIONS["classified_alarms"])
            },
            {
                "stage": "communication-1",
                "topic": "communication1Events",
                "count": count_docs(COLLECTIONS["comm_1_logs"])
            },
            {
                "stage": "orchestration-2",
                "topic": "suppressionInputEvents",
                "count": count_docs(COLLECTIONS["orch_2"])
            },
            {
                "stage": "suppression",
                "topic": "suppressionEvents",
                "count": count_docs(COLLECTIONS["suppression_events"])
            },
            {
                "stage": "communication-2",
                "topic": "communication2Events",
                "count": count_docs(COLLECTIONS["comm_2_logs"])
            },
            {
                "stage": "orchestration-3",
                "topic": "incidentEvents",
                "count": count_docs(COLLECTIONS["orch_3"])
            },
            {
                "stage": "incident",
                "topic": "ticketEvents",
                "count": count_docs(COLLECTIONS["incidents"])
            },
            {
                "stage": "ticket",
                "topic": "dispatchEvents",
                "count": count_docs(COLLECTIONS["tickets"])
            },
            {
                "stage": "ticket-dispatch",
                "topic": "dispatchCompletedEvents",
                "count": count_docs(COLLECTIONS["dispatches"])
            },
            {
                "stage": "communication-3",
                "topic": "communication3Events",
                "count": count_docs(COLLECTIONS["comm_3_logs"])
            },
            {
                "stage": "orchestration-4",
                "topic": "finalStatusEvents",
                "count": count_docs(COLLECTIONS["orch_4"])
            }
        ]
    }


# @router.get("/agent-status")
# def agent_status():
#     return {
#         "fault_generation": "RUNNING",
#         "orchestration_agent_1": "RUNNING",
#         "monitoring_agent": "RUNNING",
#         "classification_agent": "RUNNING",
#         "communication_agent_1": "RUNNING",
#         "orchestration_agent_2": "RUNNING",
#         "suppression_agent": "RUNNING",
#         "communication_agent_2": "RUNNING",
#         "orchestration_agent_3": "RUNNING",
#         "incident_agent": "RUNNING",
#         "ticket_agent": "RUNNING",
#         "ticket_dispatch_agent": "RUNNING",
#         "communication_agent_3": "RUNNING",
#         "orchestration_agent_4": "RUNNING"
#     }


@router.get("/latest-events")
def latest_events(limit: int = 5):
    return {
        "fault_generation": find_many(COLLECTIONS["raw_events"], limit),
        "orchestration_1": find_many(COLLECTIONS["orch_1"], limit),
        "monitoring": find_many(COLLECTIONS["enriched_events"], limit),
        "classification": find_many(COLLECTIONS["classified_alarms"], limit),
        "communication_1": find_many(COLLECTIONS["comm_1_logs"], limit),
        "orchestration_2": find_many(COLLECTIONS["orch_2"], limit),
        "suppression": find_many(COLLECTIONS["suppression_events"], limit),
        "communication_2": find_many(COLLECTIONS["comm_2_logs"], limit),
        "orchestration_3": find_many(COLLECTIONS["orch_3"], limit),
        "incident": find_many(COLLECTIONS["incidents"], limit),
        "ticket": find_many(COLLECTIONS["tickets"], limit),
        "ticket_dispatch": find_many(COLLECTIONS["dispatches"], limit),
        "communication_3": find_many(COLLECTIONS["comm_3_logs"], limit),
        "orchestration_4": find_many(COLLECTIONS["orch_4"], limit),
    }


# @router.get("/ack-status")
# def ack_status(limit: int = 20):
    return {
        "orchestration_acks": find_many(
            COLLECTIONS["orchestration_acks"],
            limit
        ),
        "suppression_acks": find_many(
            COLLECTIONS["suppression_acks"],
            limit
        )
    }


# @router.get("/timeline")
# def workflow_timeline(limit: int = 10):
    return {
        "raw": find_many(COLLECTIONS["raw_events"], limit),
        "orch_1": find_many(COLLECTIONS["orch_1"], limit),
        "monitoring": find_many(COLLECTIONS["enriched_events"], limit),
        "classification": find_many(COLLECTIONS["classified_alarms"], limit),
        "orch_2": find_many(COLLECTIONS["orch_2"], limit),
        "suppression": find_many(COLLECTIONS["suppression_events"], limit),
        "orch_3": find_many(COLLECTIONS["orch_3"], limit),
        "incident": find_many(COLLECTIONS["incidents"], limit),
        "ticket": find_many(COLLECTIONS["tickets"], limit),
        "dispatch": find_many(COLLECTIONS["dispatches"], limit),
        "orch_4": find_many(COLLECTIONS["orch_4"], limit)
    }