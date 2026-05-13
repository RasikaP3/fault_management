import json
from difflib import SequenceMatcher
from typing import Any, Dict, List

from app.config import FAISS_STORE_FILE


class FAISSStore:
    """
    Lightweight similarity store using JSON + SequenceMatcher.

    NOTE:
    This is not real FAISS vector search yet.
    It stores classified alarms in faiss_store.json and allows
    incident-agent to search similar historical root causes.
    """

    def __init__(self):
        self.items: List[Dict[str, Any]] = []
        self.index = None
        self.load()

    def _unwrap_event(self, alarm: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handles both formats:
        1. Direct event object
        2. Wrapped object: {"processedAt": "...", "event": {...}}
        """
        if isinstance(alarm, dict) and "event" in alarm and isinstance(alarm["event"], dict):
            return alarm["event"]
        return alarm or {}

    def _normalize_record(self, alarm: Dict[str, Any]) -> Dict[str, Any]:
        """
        Store only stable fields needed for similarity search.
        This avoids storing huge payloads and avoids dynamic fields
        like timestamps, correlation ids, ack/clear times, etc.
        """
        alarm = self._unwrap_event(alarm)

        return {
            "alarm_id": alarm.get("alarm_id"),
            "alarm_key": alarm.get("alarm_key"),
            "alarm_type": alarm.get("alarm_type"),
            "normalized_alarm_type": alarm.get("normalized_alarm_type"),
            "category": alarm.get("category"),
            "root_cause": alarm.get("root_cause"),
            "root_cause_probability": alarm.get("root_cause_probability"),
            "message": alarm.get("message"),
            "severity": alarm.get("severity"),
            "source": alarm.get("source"),
            "device_type": alarm.get("device_type"),
            "device_name": alarm.get("device_name"),
            "location": alarm.get("location"),
        }

    def _alarm_text(self, alarm: Dict[str, Any]) -> str:
        """
        Build stable searchable text.
        Keep this focused on fields that repeat across incidents.
        """
        alarm = self._unwrap_event(alarm)

        parts = [
            str(alarm.get("alarm_type") or ""),
            str(alarm.get("normalized_alarm_type") or ""),
            str(alarm.get("category") or ""),
            str(alarm.get("root_cause") or ""),
            str(alarm.get("source") or ""),
            str(alarm.get("severity") or ""),
        ]

        return " ".join(parts).lower().strip()

    def load(self) -> None:
        """
        Load existing faiss_store.json.
        Supports both list format and dict format: {"items": [...]}.
        """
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
        """
        Save only latest 500 records to avoid file growing forever.
        """
        try:
            FAISS_STORE_FILE.parent.mkdir(parents=True, exist_ok=True)

            with open(FAISS_STORE_FILE, "w", encoding="utf-8") as file:
                json.dump(self.items[-500:], file, indent=2)

        except Exception as error:
            print(f"FAISS STORE SAVE ERROR: {error}")

    def _is_duplicate(self, record: Dict[str, Any]) -> bool:
        """
        Avoid adding the same alarm again.
        """
        alarm_id = record.get("alarm_id")
        if not alarm_id:
            return False

        return any(item.get("alarm_id") == alarm_id for item in self.items)

    def add(self, alarm: Dict[str, Any]) -> None:
        """
        Add classified alarm into faiss_store.json.

        IMPORTANT:
        Call this method inside classification-agent after the event
        has category/root_cause populated.
        """
        record = self._normalize_record(alarm)

        # Do not store empty/useless records
        if not any([
            record.get("alarm_type"),
            record.get("category"),
            record.get("root_cause"),
            record.get("message"),
        ]):
            print("FAISS STORE SKIPPED: empty record")
            return

        if self._is_duplicate(record):
            print(f"FAISS STORE SKIPPED: duplicate alarm_id={record.get('alarm_id')}")
            return

        self.items.append(record)
        self.index = True
        self.save()

        print(
            "FAISS STORE ADDED: "
            f"alarm_type={record.get('alarm_type')}, "
            f"category={record.get('category')}, "
            f"root_cause={record.get('root_cause')}"
        )

    def search(self, alarm: Dict[str, Any], k: int = 3, min_score: float = 0.15) -> List[Dict[str, Any]]:
        """
        Search similar historical alarms.
        Returns top K matching root causes.
        """
        self.load()

        if not self.items:
            print("FAISS STORE SEARCH: no items found in faiss_store.json")
            return []

        query_text = self._alarm_text(alarm)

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
                    "similarity_score": round(score, 2),
                })

        scored.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)

        result = scored[:k]

        print(
            "FAISS STORE SEARCH: "
            f"items={len(self.items)}, matches={len(result)}, query='{query_text}'"
        )

        return result
