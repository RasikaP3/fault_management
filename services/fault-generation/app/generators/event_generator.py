import random
import uuid

from app.utils.time_utils import now
from app.topology.network_topology import (
    ALL_DEVICES,
    INTERFACES,
    get_device_role,
    get_parent_device
)
from app.generators.telemetry_generator import generate_telemetry_metrics
from app.generators.syslog_generator import SYSLOG_TEMPLATES


def random_ip():
    return f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"


def generate_event():
    device = random.choice(ALL_DEVICES)

    alarm_type, source = random.choice([
        ("performance_degradation", "telemetry"),
        ("link_failure", "snmp"),
        ("hardware_failure", "snmp"),
        ("config_issue", "syslog"),
        ("power_failure", "syslog")
    ])

    event = {
        "alarm_id": str(uuid.uuid4()),
        "alarm_key": f"{device}_{alarm_type}",
        "alarm_type": alarm_type,
        "parent_device": get_parent_device(device),

        "device_name": device,
        "host_name": f"{device}.lab.local",
        "device_role": get_device_role(device),
        "device_ip": random_ip(),
        "device_interface": random.choice(INTERFACES),

        "source": source,
        "createdAt": now()
    }

    # ✅ ADD ONLY RELEVANT SOURCE

    if source == "telemetry":
        metrics = generate_telemetry_metrics(device)

        event.update({
            "severity": "warning",
            "telemetry": metrics,
            "message": f"High CPU {metrics['cpu_utilization']}%, Latency {metrics['latency_ms']}ms"
        })

    elif source == "snmp":
        snmp_data = {
            "ifName": random.choice(INTERFACES),
            "ifOperStatus": "down",
            "ifInErrors": random.randint(10, 200)
        }

        event.update({
            "severity": "critical",
            "snmp": snmp_data,
            "message": "SNMP trap received - interface issue"
        })

    elif source == "syslog":
        syslog_msg = SYSLOG_TEMPLATES[alarm_type].format(
            iface=random.choice(INTERFACES)
        )

        event.update({
            "severity": "critical",
            "syslog": {
                "message": syslog_msg
            },
            "message": syslog_msg
        })

    return event