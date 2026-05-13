import hashlib
from datetime import datetime, timedelta


# =========================
# CATEGORY + REMEDIATION
# =========================

ITSM_CATEGORIES = {
    "network_issue": "Network / Connectivity",
    "link_failure": "Network / Connectivity",
    "performance_degradation": "Performance / Capacity",
    "hardware_failure": "Hardware / Infrastructure",
    "power_failure": "Facilities / Power",
}

REMEDIATION_MAP = {
    "link_failure": [
        "Check interface status and cables",
        "Verify upstream/downstream connectivity",
    ],
    "performance_degradation": [
        "Check CPU/memory usage",
        "Identify heavy processes",
    ],
    "power_failure": [
        "Check PSU and power source",
        "Verify UPS and cabling",
    ],
    "_default": [
        "Check logs",
        "Validate system health",
    ]
}


# =========================
# HELPERS
# =========================

def clean_value(value, default=None):
    if value in [None, "", "None", "unknown", {}, []]:
        return default
    return value


def normalize_incident(raw):
    if isinstance(raw, dict) and "event" in raw:
        return raw["event"]
    return raw


def get_ticket_id(incident):
    base = (
        incident.get("incident_id")
        or incident.get("alarm_ids", [""])[0]
    )

    short_hash = hashlib.md5(base.encode()).hexdigest()[:8]
    date_str = datetime.now().strftime("%Y%m%d")

    return f"TKT-{date_str}-{short_hash}"


def get_category(incident):
    key = (
        incident.get("category")
        or incident.get("incident_type")
        or incident.get("alarm_type")
    )
    return ITSM_CATEGORIES.get(key, "General / Other")


def get_resolution_steps(incident):
    key = (
        incident.get("category")
        or incident.get("incident_type")
        or incident.get("alarm_type")
    )
    return REMEDIATION_MAP.get(key, REMEDIATION_MAP["_default"])


def get_sla_due_time(priority):
    SLA_MAP = {
        "P1": 1,
        "P2": 4,
        "P3": 8,
        "P4": 12
    }

    hours = SLA_MAP.get(priority, 12)

    return (
        datetime.utcnow() +
        timedelta(hours=hours)
    ).isoformat()


# =========================
# 🔥 IMPORTANT FIX HERE
# =========================

def compact_source_incident(incident):
    """
    Remove deep nested original_event duplication
    """

    return {
        "incident_id": incident.get("incident_id"),
        "alarm_ids": incident.get("alarm_ids"),
        "device_name": incident.get("device_name"),
        "device_type": incident.get("device_type"),
        "location": incident.get("location"),
        "incident_type": incident.get("incident_type"),
        "category": incident.get("category"),
        "priority": incident.get("priority"),
        "severity": incident.get("severity"),
        "root_cause": incident.get("root_cause"),
        "services_affected": incident.get("services_affected"),
        "customers_affected": incident.get("customers_affected"),
        "impact_score": incident.get("impact_score"),
        "decision": incident.get("decision"),
        "action": incident.get("action"),
        "reasoning": incident.get("reasoning")
    }


# =========================
# MAIN FUNCTION
# =========================

def build_ticket(raw_incident):

    incident = normalize_incident(raw_incident)

    device = clean_value(incident.get("device_name"), "device")
    priority = clean_value(incident.get("priority"), "P4").upper()
    severity = clean_value(incident.get("severity"), priority.lower())

    category = get_category(incident)
    resolution_steps = get_resolution_steps(incident)

    ticket = {
        # =========================
        # IDENTIFIERS
        # =========================
        "ticket_id": get_ticket_id(incident),
        "incident_id": incident.get("incident_id"),
        "alarm_ids": incident.get("alarm_ids", []),

        # =========================
        # DEVICE INFO
        # =========================
        "device_name": device,
        "device_type": incident.get("device_type"),
        "location": incident.get("location"),

        # =========================
        # CLASSIFICATION
        # =========================
        "category": category,
        "incident_type": incident.get("incident_type"),
        "priority": priority,
        "severity": severity,

        # =========================
        # ROOT CAUSE
        # =========================
        "root_cause": clean_value(
            incident.get("root_cause"),
            "Under investigation"
        ),

        # =========================
        # IMPACT
        # =========================
        "services_affected": incident.get("services_affected", 0),
        "customers_affected": incident.get("customers_affected", 0),
        "impact_score": incident.get("impact_score", 0.0),

        # =========================
        # SLA
        # =========================
        "sla_due_time": get_sla_due_time(priority),

        # =========================
        # ACTION
        # =========================
        "decision": incident.get("decision"),
        "action": incident.get("action"),

        # =========================
        # DESCRIPTION
        # =========================
        "summary": f"[AUTO] {priority} | {device} | {incident.get('incident_type')}",
        "description": incident.get("executive_brief"),
        "customer_message": incident.get("customer_message"),

        # =========================
        # RESOLUTION
        # =========================
        "resolution_steps": resolution_steps,

        # =========================
        # TIMESTAMP
        # =========================
        "created_at": datetime.utcnow().isoformat(),
        "ticket_status": "OPEN",

        # =========================
        # 🔥 CLEAN SOURCE INCIDENT
        # =========================
        "source_incident": compact_source_incident(incident)
    }

    return ticket


# =========================
# DISPATCH REQUEST
# =========================

def build_dispatch_request(ticket, incident):
    return {
        "event_type": "dispatch_request",
        "timestamp": datetime.utcnow().isoformat(),
        "ticket": ticket,
        "incident": compact_source_incident(incident)
    }