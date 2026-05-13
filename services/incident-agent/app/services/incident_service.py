import uuid
import json
from pathlib import Path
from difflib import SequenceMatcher
from datetime import datetime, timedelta

from app.services.llm_service import generate_incident_messages

incident_store = {}

# =========================================================
# FAISS JSON STORE CONFIG
# =========================================================
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
FAISS_STORE_FILE = DATA_DIR / "faiss_store.json"


# =========================================================
# INCIDENT GROUPING KEY
# =========================================================
def similarity_key(alarm):
    device = (alarm.get("device_name") or "UNKNOWN").upper()
    alarm_type = (
        alarm.get("normalized_alarm_type")
        or alarm.get("alarm_type")
        or "UNKNOWN"
    ).upper()
    correlation_id = (
        alarm.get("correlation_id")
        or alarm.get("parent_device")
        or "NA"
    ).upper()

    return f"{device}::{alarm_type}::{correlation_id}"


# =========================================================
# CLEAR CHECK
# =========================================================
def is_cleared(alarm):
    if (alarm.get("status") or "").upper() == "CLEARED":
        return True

    return bool(alarm.get("cleared_at"))


# =========================================================
# ACTION MAPPING
# =========================================================
def map_action(alarm):
    decision = (alarm.get("decision") or "").upper()
    priority = (alarm.get("priority") or "P4").upper()
    confidence = float(
        alarm.get("category_confidence")
        or alarm.get("confidence")
        or 0.5
    )

    if decision in ["SUPPRESS_FLAPPING", "SUPPRESS_TOPOLOGY"]:
        return "suppress"

    if priority in ["P1", "P2"]:
        return "create_ticket"

    if confidence > 0.85:
        return "auto_remediation"

    if confidence < 0.4:
        return "false_positive"

    return "create_ticket"


# =========================================================
# SLA BREACH TIME
# =========================================================
def sla_breach_time(alarm):
    sla_map = {
        "P1": 1,
        "P2": 2,
        "P3": 8,
        "P4": 12,
        "L1": 1,
        "L2": 2,
        "L3": 8,
        "L4": 12
    }

    key = (alarm.get("sla_level") or alarm.get("priority") or "P4").upper()
    hours = sla_map.get(key, 24)

    return (datetime.utcnow() + timedelta(hours=hours)).isoformat()


# =========================================================
# ALARM LOG BUILDER
# =========================================================
def build_alarm_log(alarm, now):
    return {
        "alarm_id": alarm.get("alarm_id"),
        "timestamp": now,
        "message": alarm.get("message") or alarm.get("alarm_type"),
        "severity": alarm.get("severity")
    }


# =========================================================
# NORMALIZE INPUT ALARM
# =========================================================
def normalize_alarm(raw):
    """
    Handles:
    1. Direct Kafka object
    2. Wrapped object: {"processedAt": "...", "event": {...}}
    """
    if isinstance(raw, dict) and "event" in raw and isinstance(raw["event"], dict):
        return raw["event"]

    return raw or {}


# =========================================================
# FAISS STORE LOAD
# =========================================================
def load_faiss_store():
    """
    Load incident history store.
    Maintained by incident-agent only.
    """
    if not FAISS_STORE_FILE.exists():
        FAISS_STORE_FILE.parent.mkdir(parents=True, exist_ok=True)

        with open(FAISS_STORE_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, indent=2)

        return []

    try:
        with open(FAISS_STORE_FILE, "r", encoding="utf-8") as file:
            content = file.read().strip()

        if not content:
            return []

        data = json.loads(content)

        if isinstance(data, list):
            return data

        if isinstance(data, dict):
            return data.get("items", [])

        return []

    except Exception as error:
        print(f"❌ FAISS store load error: {error}")
        return []


# =========================================================
# FAISS STORE SAVE
# =========================================================
def save_faiss_store(items):
    """
    Save latest 500 incident history records.
    """
    try:
        FAISS_STORE_FILE.parent.mkdir(parents=True, exist_ok=True)

        with open(FAISS_STORE_FILE, "w", encoding="utf-8") as file:
            json.dump(items[-500:], file, indent=2)

    except Exception as error:
        print(f"❌ FAISS store save error: {error}")


# =========================================================
# NORMALIZE INCIDENT FOR HISTORY STORE
# =========================================================
def normalize_incident_for_store(incident):
    """
    Store only stable searchable incident fields.
    """

    alarm_logs = incident.get("alarm_logs") or []
    first_alarm_log = alarm_logs[0] if alarm_logs else {}

    alarm_ids = incident.get("alarm_ids") or []
    first_alarm_id = alarm_ids[0] if alarm_ids else None

    return {
        "incident_id": incident.get("incident_id"),
        "alarm_id": first_alarm_id,
        "alarm_type": incident.get("incident_type"),
        # "normalized_alarm_type": incident.get("normalized_alarm_type"),
        "category": incident.get("category"),
        "root_cause": incident.get("root_cause"),
        "root_cause_probability": incident.get("root_cause_probability"),
        "message": first_alarm_log.get("message"),
        "severity": incident.get("severity"),
        "priority": incident.get("priority"),
        "device_name": incident.get("device_name"),
        "device_type": incident.get("device_type"),
        "location": incident.get("location"),
        "source": incident.get("source"),
        "impact_score": incident.get("impact_score"),
        "services_affected": incident.get("services_affected"),
        "customers_affected": incident.get("customers_affected"),
        "status": incident.get("status"),
        "action": incident.get("action"),
        "created_at": incident.get("created_at")
    }


# =========================================================
# SAVE INCIDENT INTO FAISS HISTORY
# =========================================================
def save_incident_to_faiss(incident):
    """
    Incident-agent stores final incident history here.
    """

    try:
        store = load_faiss_store()
        normalized = normalize_incident_for_store(incident)

        incident_id = normalized.get("incident_id")
        alarm_id = normalized.get("alarm_id")

        if any(item.get("incident_id") == incident_id for item in store):
            print(f"⚠️ Incident already exists in FAISS store: {incident_id}")
            return

        if alarm_id and any(item.get("alarm_id") == alarm_id for item in store):
            print(f"⚠️ Alarm already exists in FAISS store: {alarm_id}")
            return

        store.append(normalized)
        save_faiss_store(store)

        print(
            f"✅ INCIDENT STORED IN FAISS: "
            f"{incident_id} | {normalized.get('root_cause')}"
        )

    except Exception as error:
        print(f"❌ save_incident_to_faiss error: {error}")


# =========================================================
# SIMILARITY TEXT
# =========================================================
def build_similarity_text(event):
    """
    Converts alarm/root-cause data into comparable text.
    """
    return " ".join([
        str(event.get("alarm_type") or ""),
        str(event.get("normalized_alarm_type") or ""),
        str(event.get("category") or ""),
        str(event.get("root_cause") or ""),
        str(event.get("root_cause_note") or ""),
        str(event.get("message") or ""),
        str(event.get("severity") or ""),
        str(event.get("priority") or ""),
        str(event.get("device_type") or ""),
        str(event.get("source") or "")
    ]).lower().strip()


# =========================================================
# SIMILARITY CALCULATION
# =========================================================
def calculate_similarity(text1, text2):
    if not text1 or not text2:
        return 0.0

    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()


# =========================================================
# SEARCH SIMILAR ROOT CAUSES
# =========================================================
def search_similar_root_causes(alarm, top_k=3, min_score=0.35):
    """
    Search previous incidents and return top similar root causes.
    """

    query_text = build_similarity_text(alarm)

    if not query_text:
        return []

    store = load_faiss_store()

    if not store:
        print("⚠️ No historical incidents found")
        return []

    matches = []

    for item in store:
        if not isinstance(item, dict):
            continue

        item_text = build_similarity_text(item)

        if not item_text:
            continue

        score = calculate_similarity(query_text, item_text)

        if score >= min_score:
            matches.append({
                "incident_id": item.get("incident_id"),
                "alarm_id": item.get("alarm_id"),
                "alarm_type": item.get("alarm_type"),
                # "normalized_alarm_type": item.get("normalized_alarm_type"),
                "category": item.get("category"),
                "root_cause": item.get("root_cause"),
                "root_cause_probability": item.get("root_cause_probability"),
                "message": item.get("message"),
                "severity": item.get("severity"),
                "priority": item.get("priority"),
                "device_name": item.get("device_name"),
                "device_type": item.get("device_type"),
                "source": item.get("source"),
                "status": item.get("status"),
                "action": item.get("action"),
                "similarity_score": round(score, 2)
            })

    matches.sort(key=lambda x: x["similarity_score"], reverse=True)
    result = matches[:top_k]

    print(
        f"🔍 Similar incidents found: {len(result)} "
        f"from total history={len(store)}"
    )

    return result

def build_reasoning(alarm, similar_cases):
    """
    Human-readable AI reasoning for incident decisioning.
    """

    reasons = []

    # =====================================================
    # ROOT CAUSE
    # =====================================================
    if alarm.get("root_cause"):
        reasons.append(
            f"Predicted root cause is "
            f"'{alarm.get('root_cause')}' "
            f"with confidence "
            f"{alarm.get('root_cause_probability', 0)}."
        )

    # =====================================================
    # CORRELATION
    # =====================================================
    if alarm.get("is_correlated"):
        reasons.append(
            f"Alarm is correlated with parent/root device "
            f"'{alarm.get('root_device') or alarm.get('parent_device')}'."
        )

    # =====================================================
    # TOPOLOGY SUPPRESSION
    # =====================================================
    if alarm.get("decision") == "SUPPRESS_TOPOLOGY":
        reasons.append(
            "Alarm suppressed due to topology dependency "
            "to avoid duplicate downstream incidents."
        )

    # =====================================================
    # FLAPPING
    # =====================================================
    if alarm.get("is_flapping"):
        reasons.append(
            "Alarm identified as flapping due to repeated "
            "state transitions."
        )

    # =====================================================
    # SIMILAR HISTORICAL INCIDENTS
    # =====================================================
    if similar_cases:

        best_match = similar_cases[0]

        reasons.append(
            f"Found {len(similar_cases)} similar historical "
            f"incident(s). Best similarity score is "
            f"{best_match.get('similarity_score')}."
        )

    # =====================================================
    # HIGH IMPACT
    # =====================================================
    if (alarm.get("priority") or "").upper() in ["P1", "P2"]:
        reasons.append(
            "Incident marked high priority due to "
            "business/service impact."
        )

    # =====================================================
    # TELEMETRY
    # =====================================================
    telemetry = alarm.get("telemetry") or {}

    cpu = telemetry.get("cpu_utilization")
    latency = telemetry.get("latency_ms")

    if cpu:
        reasons.append(f"Observed CPU utilization at {cpu}%.")

    if latency:
        reasons.append(f"Observed latency at {latency}ms.")

    # =====================================================
    # FALLBACK
    # =====================================================
    if not reasons:
        reasons.append(
            "Incident generated from incoming alarm event."
        )

    return " ".join(reasons)
# =========================================================
# MAIN INCIDENT PROCESSOR
# =========================================================
def process_incident(raw_alarm):
    alarm = normalize_alarm(raw_alarm)

    now = datetime.utcnow().isoformat()
    key = similarity_key(alarm)

    is_new_incident = False

    if key in incident_store and incident_store[key].get("status") != "closed":
        incident = incident_store[key]

        if alarm.get("alarm_id") not in incident.get("alarm_ids", []):
            incident["alarm_ids"].append(alarm.get("alarm_id"))
            incident["updated_at"] = now
            incident.setdefault("alarm_logs", []).append(
                build_alarm_log(alarm, now)
            )

    else:
        is_new_incident = True

        similar_cases = search_similar_root_causes(alarm)
        top_similarity_score = (
            similar_cases[0]["similarity_score"]
            if similar_cases else 0.0
        )

        incident = {
            "incident_id": "INC-" + str(uuid.uuid4())[:8].upper(),
            "alarm_ids": [alarm.get("alarm_id")],
            "alarm_logs": [build_alarm_log(alarm, now)],

            "status": "new",
            "created_at": now,
            "updated_at": now,

            "device_name": alarm.get("device_name"),
            "device_type": alarm.get("device_type"),
            "location": alarm.get("location"),
            "parent_device": alarm.get("parent_device"),
            "child_alarms": alarm.get("child_alarms", []),

            "source": alarm.get("source"),
            "incident_type": alarm.get("alarm_type"),
            "normalized_alarm_type": alarm.get("normalized_alarm_type"),
            "category": alarm.get("category"),
            # "classification_method": alarm.get("classification_method"),

            "root_cause": alarm.get("root_cause") or "unknown",
            "root_cause_probability": alarm.get("root_cause_probability"),
            "root_cause_note": alarm.get("root_cause_note"),

            "top_similar_root_causes": similar_cases,
            "similar_cases_found": len(similar_cases),
            "similarity_score": top_similarity_score,

            "is_correlated": alarm.get("is_correlated", False),
            "correlation_id": alarm.get("correlation_id"),
            "correlation_score": alarm.get("correlation_score", 0.0),
            "correlation_reason": alarm.get("correlation_reason"),

            "priority": alarm.get("priority"),
            "severity": alarm.get("severity"),
            # "sla_level": alarm.get("sla_level"),
            "sla_breach_time": sla_breach_time(alarm),
            "reasoning": build_reasoning(alarm, similar_cases), 
            "impact_score": alarm.get("impact_score") or 0.0,
            "services_affected": alarm.get("services_affected", 0),
            "customers_affected": alarm.get("customers_affected", 0),

            "decision": alarm.get("decision"),
            "is_flapping": alarm.get("is_flapping"),
            "topology_suppressed": alarm.get("topology_suppressed"),
            "root_device": alarm.get("root_device"),
            "impact_radius": alarm.get("impact_radius"),

            "ack": alarm.get("ack"),
            "clear": alarm.get("clear"),

            "alarm_created_at": alarm.get("createdAt"),
            # "communication_agent_2": alarm.get("communication_agent_2"),

            "full_alarm_payload": alarm
        }

        messages = generate_incident_messages(alarm, incident)
        incident.update(messages)

    if is_cleared(alarm):
        incident["status"] = "closed"
        incident["resolved_at"] = alarm.get("cleared_at") or now
        incident["resolution"] = "cleared_event"
        incident_store.pop(key, None)
        incident["action"] = "closed"

    else:
        action = map_action(alarm)

        if action == "suppress":
            incident["status"] = "suppressed"
        elif action == "false_positive":
            incident["status"] = "closed"
            incident["resolution"] = "false_positive"
        elif action == "auto_remediation":
            incident["status"] = "in_progress"
        else:
            incident["status"] = "new"

        incident["action"] = action
        incident_store[key] = incident

    # =====================================================
    # INCIDENT AGENT LEARNS HERE AFTER FINAL STATUS/ACTION
    # =====================================================
    if is_new_incident:
        save_incident_to_faiss(incident)

    return incident, is_new_incident