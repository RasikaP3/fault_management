import json
from difflib import SequenceMatcher
from typing import Any, Dict, List

from app.config import FAISS_STORE_FILE


class FAISSStore:
    """
    Lightweight similarity store using JSON + SequenceMatcher.

    IMPORTANT:
    This store should be used by INCIDENT AGENT, not classification-agent.

    Flow:
    1. Incident-agent receives event after classification/suppression.
    2. Incident-agent searches previous incidents.
    3. Incident-agent creates top_similar_root_causes.
    4. Incident-agent stores final incident record into faiss_store.json.
    """

    def __init__(self):
        self.items: List[Dict[str, Any]] = []
        self.index = None
        self.load()

    def _unwrap_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        if isinstance(event, dict) and "event" in event and isinstance(event["event"], dict):
            return event["event"]
        return event or {}

    def _normalize_record(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        incident = self._unwrap_event(incident)

        return {
            "incident_id": incident.get("incident_id"),
            "alarm_id": incident.get("alarm_id"),
            "alarm_key": incident.get("alarm_key"),
            "alarm_type": incident.get("alarm_type"),
            "normalized_alarm_type": incident.get("normalized_alarm_type"),
            "category": incident.get("category"),
            "root_cause": incident.get("root_cause"),
            "root_cause_probability": incident.get("root_cause_probability"),
            "message": incident.get("message"),
            "severity": incident.get("severity"),
            "source": incident.get("source"),
            "device_type": incident.get("device_type"),
            "device_name": incident.get("device_name"),
            "location": incident.get("location"),
            "services_affected": incident.get("services_affected"),
            "impact": incident.get("impact"),
            "priority": incident.get("priority"),
            "createdAt": incident.get("createdAt"),
        }

    def _alarm_text(self, event: Dict[str, Any]) -> str:
        event = self._unwrap_event(event)

        parts = [
            str(event.get("alarm_type") or ""),
            str(event.get("normalized_alarm_type") or ""),
            str(event.get("category") or ""),
            str(event.get("root_cause") or ""),
            str(event.get("message") or ""),
            str(event.get("severity") or ""),
            str(event.get("source") or ""),
            str(event.get("device_type") or ""),
            str(event.get("impact") or ""),
            str(event.get("priority") or ""),
        ]

        return " ".join(parts).lower().strip()

    def load(self) -> None:
        try:
            if not FAISS_STORE_FILE.exists():
                FAISS_STORE_FILE.parent.mkdir(parents=True, exist_ok=True)
                with open(FAISS_STORE_FILE, "w", encoding="utf-8") as file:
                    json.dump([], file, indent=2)

                self.items = []
                self.index = None
                return

            with open(FAISS_STORE_FILE, "r", encoding="utf-8") as file:
                content = file.read().strip()

            if not content:
                self.items = []
                self.index = None
                return

            data = json.loads(content)

            if isinstance(data, list):
                self.items = data
            elif isinstance(data, dict):
                self.items = data.get("items", [])
            else:
                self.items = []

            self.index = True if self.items else None

        except Exception as error:
            print(f"FAISS STORE LOAD ERROR: {error}")
            self.items = []
            self.index = None

    def save(self) -> None:
        try:
            FAISS_STORE_FILE.parent.mkdir(parents=True, exist_ok=True)

            with open(FAISS_STORE_FILE, "w", encoding="utf-8") as file:
                json.dump(self.items[-500:], file, indent=2)

        except Exception as error:
            print(f"FAISS STORE SAVE ERROR: {error}")

    def _is_duplicate(self, record: Dict[str, Any]) -> bool:
        incident_id = record.get("incident_id")
        alarm_id = record.get("alarm_id")

        if incident_id:
            return any(item.get("incident_id") == incident_id for item in self.items)

        if alarm_id:
            return any(item.get("alarm_id") == alarm_id for item in self.items)

        return False

    def add_incident(self, incident: Dict[str, Any]) -> None:
        """
        Store final incident into faiss_store.json.
        Call this ONLY from incident-agent after incident is created.
        """
        record = self._normalize_record(incident)

        if not any([
            record.get("incident_id"),
            record.get("alarm_type"),
            record.get("category"),
            record.get("root_cause"),
            record.get("message"),
        ]):
            print("FAISS STORE SKIPPED: empty incident record")
            return

        if self._is_duplicate(record):
            print(
                "FAISS STORE SKIPPED: duplicate "
                f"incident_id={record.get('incident_id')} alarm_id={record.get('alarm_id')}"
            )
            return

        self.items.append(record)
        self.index = True
        self.save()

        print(
            "FAISS STORE ADDED FROM INCIDENT AGENT: "
            f"incident_id={record.get('incident_id')}, "
            f"alarm_type={record.get('alarm_type')}, "
            f"category={record.get('category')}, "
            f"root_cause={record.get('root_cause')}"
        )

    def search(self, event: Dict[str, Any], k: int = 3, min_score: float = 0.15) -> List[Dict[str, Any]]:
        """
        Search previous incidents and return top similar root causes.
        """
        self.load()

        if not self.items:
            print("FAISS STORE SEARCH: no previous incidents found")
            return []

        query_text = self._alarm_text(event)

        if not query_text:
            print("FAISS STORE SEARCH: empty query text")
            return []

        scored = []

        for item in self.items:
            item_text = self._alarm_text(item)
            if not item_text:
                continue

            score = SequenceMatcher(None, query_text, item_text).ratio()

            if score >= min_score:
                scored.append({
                    "incident_id": item.get("incident_id"),
                    "alarm_id": item.get("alarm_id"),
                    "alarm_key": item.get("alarm_key"),
                    "alarm_type": item.get("alarm_type"),
                    "normalized_alarm_type": item.get("normalized_alarm_type"),
                    "category": item.get("category"),
                    "root_cause": item.get("root_cause"),
                    "root_cause_probability": item.get("root_cause_probability"),
                    "message": item.get("message"),
                    "severity": item.get("severity"),
                    "source": item.get("source"),
                    "device_type": item.get("device_type"),
                    "device_name": item.get("device_name"),
                    "location": item.get("location"),
                    "impact": item.get("impact"),
                    "priority": item.get("priority"),
                    "similarity_score": round(score, 2),
                })

        scored.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)

        result = scored[:k]

        print(
            "FAISS STORE SEARCH: "
            f"stored_incidents={len(self.items)}, "
            f"matches={len(result)}, "
            f"query='{query_text}'"
        )

        return result