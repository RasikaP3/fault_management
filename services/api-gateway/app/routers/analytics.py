from fastapi import APIRouter

from app.database import (
    get_faults_by_severity,
    get_faults_by_location,
    get_top_affected_devices,
    aggregate,
    count_docs
)

router = APIRouter()


# @router.get("/summary")
# def analytics_summary():
    # return {
    #     "total_raw_events": count_docs("raw_events"),
    #     "total_enriched_events": count_docs("enriched_events"),
    #     "total_classified_alarms": count_docs("classified_alarms"),
    #     "total_suppression_events": count_docs("suppression_events"),
    #     "total_incidents": count_docs("incidents"),
    #     "total_tickets": count_docs("tickets"),
    #     "total_dispatches": count_docs("dispatches")
    # }


@router.get("/faults-by-severity")
def faults_by_severity():
    return get_faults_by_severity()


@router.get("/faults-by-location")
def faults_by_location():
    return get_faults_by_location()


@router.get("/top-affected-devices")
def top_affected_devices(limit: int = 10):
    return get_top_affected_devices(limit)


@router.get("/faults-by-category")
def faults_by_category():
    pipeline = [
        {
            "$group": {
                "_id": "$category",
                "count": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "count": -1
            }
        }
    ]

    return aggregate("classified_alarms", pipeline)


@router.get("/faults-by-priority")
def faults_by_priority():
    pipeline = [
        {
            "$group": {
                "_id": "$priority",
                "count": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "_id": 1
            }
        }
    ]

    return aggregate("classified_alarms", pipeline)


@router.get("/suppression-by-decision")
def suppression_by_decision():
    pipeline = [
        {
            "$group": {
                "_id": "$decision",
                "count": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "count": -1
            }
        }
    ]

    return aggregate("suppression_events", pipeline)


@router.get("/tickets-by-status")
def tickets_by_status():
    pipeline = [
        {
            "$group": {
                "_id": "$ticket_status",
                "count": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "count": -1
            }
        }
    ]

    return aggregate("tickets", pipeline)


@router.get("/tickets-by-priority")
def tickets_by_priority():
    pipeline = [
        {
            "$group": {
                "_id": "$priority",
                "count": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "_id": 1
            }
        }
    ]

    return aggregate("tickets", pipeline)


@router.get("/dispatch-by-status")
def dispatch_by_status():
    pipeline = [
        {
            "$group": {
                "_id": "$status",
                "count": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "count": -1
            }
        }
    ]

    return aggregate("dispatches", pipeline)


@router.get("/faults-over-time")
def faults_over_time():
    pipeline = [
        {
            "$group": {
                "_id": {
                    "$substr": ["$createdAt", 0, 10]
                },
                "count": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "_id": 1
            }
        }
    ]

    return aggregate("raw_events", pipeline)