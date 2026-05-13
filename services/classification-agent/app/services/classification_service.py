import uuid

from app.vector.faiss_store import FAISSStore

faiss_store = FAISSStore()

SIMILARITY_THRESHOLD = 0.6


def to_native(obj):
    if isinstance(obj, dict):
        return {key: to_native(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [to_native(value) for value in obj]
    if hasattr(obj, "item"):
        return obj.item()
    return obj


def is_duplicate(alarm, similar_alarms, threshold=0.95):
    for similar_alarm in similar_alarms:
        if similar_alarm.get("score", 0) >= threshold:
            return True
    return False


def classify_alarm(alarm, count=0):
    alarm_type = str(alarm.get("alarm_type", "")).lower()
    message = str(alarm.get("message", "")).lower()

    device_name = alarm.get("device_name", "")
    device_type = alarm.get("device_type", "")
    source = alarm.get("source")

    severity = str(alarm.get("severity") or "low").lower()

    services_affected = alarm.get("services_affected", 0) or 0
    customers_affected = alarm.get("customers_affected", 0) or 0

    impact_score = alarm.get("impact_score")

    if impact_score is None:
        impact_score = min(
            1.0,
            (services_affected * 0.2) + (customers_affected * 0.1)
        )

    priority = alarm.get("priority")

    if not priority:
        if severity == "critical" or impact_score >= 0.8:
            priority = "P1"
        elif impact_score >= 0.5:
            priority = "P2"
        elif impact_score >= 0.2:
            priority = "P3"
        else:
            priority = "P4"

    is_anomaly = alarm.get("is_anomaly", False)

    parent_device = alarm.get("parent_device")
    neighbors = alarm.get("topology_neighbors", [])

    text = " ".join([
        alarm_type,
        message,
        source or "",
        str(alarm.get("telemetry", "")),
        str(alarm.get("snmp", "")),
        str(alarm.get("syslog", ""))
    ]).lower()

    category = "unknown"
    confidence = 0.5
    root_cause = "unknown"

    similar_alarms = faiss_store.search(alarm, k=3)

    filtered_similar = [
        item for item in similar_alarms
        if item.get("score", 0) >= SIMILARITY_THRESHOLD
    ]

    similarity_score = 0

    if filtered_similar:
        top_match = max(filtered_similar, key=lambda item: item.get("score", 0))
        similarity_score = top_match.get("score", 0)

    if source == "telemetry" or alarm_type == "performance_degradation":
        if "cpu" in text:
            root_cause = "CPU saturation due to process spike"
        elif "memory" in text:
            root_cause = "Memory leak causing sustained heap growth"
        else:
            root_cause = "Resource utilization issue"

        category = "performance_degradation"
        confidence = 0.9

    elif alarm_type in ["link_down", "link_failure"] or "link_failure" in text:
        category = "link_failure"
        root_cause = "Physical link failure, interface down or fiber issue"
        confidence = 0.95

    elif "flap" in text:
        category = "flapping_issue"
        root_cause = "Intermittent interface instability"
        confidence = 0.85

    elif alarm_type == "power_failure" or "power" in text or "shutdown" in text:
        category = "power_failure"
        root_cause = "Power supply interruption"
        confidence = 0.9

    elif alarm_type == "config_issue" or "config" in text or "route" in text:
        category = "configuration_issue"
        root_cause = "Configuration mismatch"
        confidence = 0.85

    elif alarm_type == "hardware_failure" or "hardware" in text or "temperature" in text:
        category = "hardware_failure"
        root_cause = "Hardware component failure"
        confidence = 0.9

    if filtered_similar:
        top_match = max(filtered_similar, key=lambda item: item.get("score", 0))

        if top_match.get("root_cause"):
            root_cause = top_match["root_cause"]

        confidence_boost = min(0.15, similarity_score * 0.15)
        confidence += confidence_boost

    if is_anomaly:
        confidence += 0.05

    confidence = min(confidence, 0.95)

    is_correlated = False
    correlation_score = 0.0
    correlation_reason = None

    if parent_device:
        is_correlated = True
        correlation_score = 0.9
        correlation_reason = f"Dependency failure from parent device {parent_device}"

    elif source == "telemetry" and impact_score > 0.6:
        is_correlated = True
        correlation_score = 0.8
        correlation_reason = "High telemetry impact detected"

    elif len(neighbors) > 0:
        is_correlated = True
        correlation_score = 0.6
        correlation_reason = "Topology adjacency correlation"

    correlation_id = None

    if is_correlated:
        correlation_id = "CORR-" + str(uuid.uuid4())[:8]

    severity_weight = {
        "critical": 1.0,
        "major": 0.8,
        "minor": 0.6,
        "warning": 0.6,
        "low": 0.5
    }.get(severity, 0.5)

    root_cause_probability = round(
        (confidence * 0.5) +
        (impact_score * 0.3) +
        (severity_weight * 0.2),
        2
    )

    root_cause_probability = min(root_cause_probability, 0.95)

    classified_alarm = {
        "alarm_id": alarm.get("alarm_id"),
        "alarm_key": alarm.get("alarm_key"),
        "alarm_type": alarm_type,
        "category": category,

        "device_name": device_name,
        "device_type": device_type,
        "location": alarm.get("location"),
        "parent_device": parent_device,
        "child_alarms": neighbors,

        "source": source,
        "severity": severity,
        "priority": priority,

        "root_cause": root_cause,
        "root_cause_probability": root_cause_probability,
        "category_confidence": round(confidence, 2),

        "is_correlated": is_correlated,
        "correlation_id": correlation_id,
        "correlation_score": correlation_score,
        "correlation_reason": correlation_reason,

        "services_affected": services_affected,
        "customers_affected": customers_affected,
        "impact_score": round(impact_score, 2),
        "is_anomaly": is_anomaly,

        "message": message,
        "createdAt": alarm.get("createdAt"),
        "status": "OPEN"
    }

    if source == "telemetry" and alarm.get("telemetry"):
        classified_alarm["telemetry"] = alarm.get("telemetry")

    elif source == "snmp" and alarm.get("snmp"):
        classified_alarm["snmp"] = alarm.get("snmp")

    elif source == "syslog" and alarm.get("syslog"):
        classified_alarm["syslog"] = alarm.get("syslog")

    if faiss_store.index is None:
        faiss_store.add(to_native(classified_alarm))
    elif not is_duplicate(classified_alarm, filtered_similar):
        faiss_store.add(to_native(classified_alarm))

    return to_native(classified_alarm)