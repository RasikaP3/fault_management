from datetime import datetime, timedelta

from app.agents.flapping_agent import flapping_agent
from app.agents.topology_agent import topology_agent


decisions = []
communication_logs = []
mtta_records = []
mttr_records = []


def get_ts(alarm):
    created_at = alarm.get("createdAt")

    if not created_at:
        return datetime.utcnow()

    return datetime.fromisoformat(
        created_at.replace("Z", "+00:00")
    ).replace(tzinfo=None)


def inject_lifecycle(alarm, decision):
    ts_open = get_ts(alarm)

    if decision == "SUPPRESS_FLAPPING":
        return ts_open + timedelta(seconds=10), ts_open + timedelta(seconds=30)

    if decision == "SUPPRESS_TOPOLOGY":
        return ts_open + timedelta(seconds=30), ts_open + timedelta(seconds=120)

    if decision == "CREATE_INCIDENT":
        return ts_open + timedelta(seconds=60), ts_open + timedelta(seconds=300)

    if decision == "MONITOR_ONLY":
        return ts_open + timedelta(seconds=20), ts_open + timedelta(seconds=90)

    return None, None


def update_metrics(alarm, decision):
    ack, clear = inject_lifecycle(alarm, decision)

    if not ack:
        return

    ts_open = get_ts(alarm)

    mtta_records.append({
        "alarm_id": alarm.get("alarm_id"),
        "mtta_seconds": (ack - ts_open).total_seconds(),
        "decision": decision
    })

    mttr_records.append({
        "alarm_id": alarm.get("alarm_id"),
        "mttr_seconds": (clear - ts_open).total_seconds(),
        "decision": decision
    })


def communication_agent(state):
    alarm = state["alarm"]

    if state["decision"] == "SUPPRESS_TOPOLOGY":
        return {
            "type": "topology",
            "alarm_id": alarm.get("alarm_id"),
            "device_name": alarm.get("device_name"),
            "root_device": state.get("root_device"),
            "impact_radius": state.get("impact_radius", 0),
            "message": f"Suppressed due to root {state.get('root_device')}"
        }

    if state["decision"] == "SUPPRESS_FLAPPING":
        return {
            "type": "flapping",
            "alarm_id": alarm.get("alarm_id"),
            "device_name": alarm.get("device_name"),
            "flap_count": state.get("flap_count", 0),
            "message": "Flapping detected. Suppressed."
        }

    return None


def decision_node(state):
    alarm = state["alarm"]

    if state.get("topology_suppressed"):
        state["decision"] = "SUPPRESS_TOPOLOGY"

    elif state.get("is_flapping"):
        state["decision"] = "SUPPRESS_FLAPPING"

    elif alarm.get("orchestrator_action") == "MONITOR_CORRELATED":
        state["decision"] = "MONITOR_ONLY"

    else:
        state["decision"] = "CREATE_INCIDENT"

    return state


def build_suppression_event(alarm, state, ack, clear):
    suppressed_alarm = {
        "alarm_id": alarm.get("alarm_id"),
        "alarm_key": alarm.get("alarm_key"),
        "alarm_type": alarm.get("alarm_type"),
        "category": alarm.get("category"),

        "device_name": alarm.get("device_name"),
        "device_type": alarm.get("device_type"),
        "location": alarm.get("location"),
        "parent_device": alarm.get("parent_device"),
        "child_alarms": alarm.get("child_alarms", []),

        "source": alarm.get("source"),
        "severity": alarm.get("severity"),
        "priority": alarm.get("priority"),

        "root_cause": alarm.get("root_cause"),
        "root_cause_probability": alarm.get("root_cause_probability"),
        "category_confidence": alarm.get("category_confidence"),

        "is_correlated": alarm.get("is_correlated"),
        "correlation_id": alarm.get("correlation_id"),
        "correlation_score": alarm.get("correlation_score"),
        "correlation_reason": alarm.get("correlation_reason"),

        "services_affected": alarm.get("services_affected", 0),
        "customers_affected": alarm.get("customers_affected", 0),
        "impact_score": alarm.get("impact_score", 0),
        "is_anomaly": alarm.get("is_anomaly", False),

        "message": alarm.get("message"),
        "createdAt": alarm.get("createdAt"),
        "status": alarm.get("status", "OPEN"),

        "decision": state["decision"],
        "is_flapping": state.get("is_flapping"),
        "flap_count": state.get("flap_count"),
        "topology_suppressed": state.get("topology_suppressed"),
        "root_device": state.get("root_device"),
        "impact_radius": state.get("impact_radius")
    }

    if ack:
        suppressed_alarm["ack"] = ack.isoformat()

    if clear:
        suppressed_alarm["clear"] = clear.isoformat()

    source = alarm.get("source")

    if source == "telemetry" and alarm.get("telemetry"):
        suppressed_alarm["telemetry"] = alarm.get("telemetry")

    elif source == "snmp" and alarm.get("snmp"):
        suppressed_alarm["snmp"] = alarm.get("snmp")

    elif source == "syslog" and alarm.get("syslog"):
        suppressed_alarm["syslog"] = alarm.get("syslog")

    return suppressed_alarm


def process_alarm_service(alarm):
    state = {
        "alarm": alarm,
        "is_flapping": False,
        "flap_count": 0,
        "topology_suppressed": False,
        "root_device": None,
        "impact_radius": 0,
        "decision": ""
    }

    state = flapping_agent(state)
    state = topology_agent(state)
    state = decision_node(state)

    update_metrics(alarm, state["decision"])

    ack, clear = inject_lifecycle(alarm, state["decision"])

    suppressed_alarm = build_suppression_event(
        alarm=alarm,
        state=state,
        ack=ack,
        clear=clear
    )

    comm_msg = communication_agent(state)

    if comm_msg:
        communication_logs.append(comm_msg)

    record = {
        "alarm_id": alarm.get("alarm_id"),
        "device_name": alarm.get("device_name"),
        "decision": state["decision"],
        "is_flapping": state.get("is_flapping"),
        "topology_suppressed": state.get("topology_suppressed"),
        "root_device": state.get("root_device"),
        "impact_radius": state.get("impact_radius")
    }

    decisions.append(record)

    return suppressed_alarm