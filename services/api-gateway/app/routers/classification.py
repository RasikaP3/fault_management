from fastapi import APIRouter
from app.database import find_many, find_one_by_field
from app.config import COLLECTIONS

router = APIRouter()


@router.get("/classified-alarms")
def get_classified_alarms(limit: int = 50):
    return find_many(COLLECTIONS["classified_alarms"], limit)


@router.get("/classified-alarms/{alarm_id}")
def get_classified_alarm(alarm_id: str):
    return find_one_by_field(
        COLLECTIONS["classified_alarms"],
        "alarm_id",
        alarm_id
    )