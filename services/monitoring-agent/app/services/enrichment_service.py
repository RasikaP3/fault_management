from app.database.mongo import (
    devices_col,
    topology_col,
    services_col,
    customers_col,
    raw_events_col,
    enriched_events_col
)


def get_device_metadata(device_name):
    device = devices_col.find_one({"device_name": device_name})

    if not device:
        return {
            "device_type": None,
            "location": None,
            "vendor": None
        }

    return {
        "device_type": device.get("type"),
        "location": device.get("location"),
        "vendor": device.get("vendor")
    }


def get_services(device_name):
    services = services_col.find({"devices": device_name})
    return [svc.get("service_name") for svc in services if svc.get("service_name")]


def get_services_affected(device_name):
    return services_col.count_documents({"devices": device_name})


def get_customers_affected(device_name):
    services = services_col.find({"devices": device_name})
    service_ids = [svc.get("service_id") for svc in services if svc.get("service_id")]

    if not service_ids:
        return 0

    return customers_col.count_documents({
        "service_id": {
            "$in": service_ids
        }
    })


def get_topology_neighbors(device_name):
    neighbors = []

    parent_doc = topology_col.find_one({"destination": device_name})
    parent = parent_doc.get("source") if parent_doc else None

    if parent:
        siblings = topology_col.find({
            "source": parent,
            "destination": {
                "$ne": device_name
            }
        })

        neighbors.extend([
            sibling.get("destination")
            for sibling in siblings
            if sibling.get("destination")
        ])

    downstream = topology_col.find({"source": device_name})

    neighbors.extend([
        child.get("destination")
        for child in downstream
        if child.get("destination")
    ])

    return list(set(neighbors))


def process_alarm(event):
    device_name = event.get("device_name")

    raw_events_col.update_one(
        {"alarm_id": event.get("alarm_id")},
        {"$set": event},
        upsert=True
    )

    metadata = get_device_metadata(device_name)
    services_list = get_services(device_name)
    services_count = get_services_affected(device_name)
    customers_count = get_customers_affected(device_name)
    neighbors = get_topology_neighbors(device_name)

    enriched_alarm = {
        "alarm_id": event.get("alarm_id"),
        "alarm_key": event.get("alarm_key"),
        "alarm_type": event.get("alarm_type"),
        "parent_device": event.get("parent_device"),
        "createdAt": event.get("createdAt"),

        "device_name": device_name,
        "host_name": event.get("host_name"),
        "device_role": event.get("device_role"),
        "device_type": metadata.get("device_type"),
        "device_ip": event.get("device_ip"),
        "device_interface": event.get("device_interface"),
        "location": metadata.get("location"),
        "vendor": metadata.get("vendor"),

        "source": event.get("source"),
        "severity": event.get("severity"),
        "message": event.get("message"),

        "services": services_list,
        "services_affected": services_count,
        "customers_affected": customers_count,
        "topology_neighbors": neighbors
    }

    source = event.get("source")

    if source == "telemetry" and event.get("telemetry"):
        enriched_alarm["telemetry"] = event.get("telemetry")

    elif source == "snmp" and event.get("snmp"):
        enriched_alarm["snmp"] = event.get("snmp")

    elif source == "syslog" and event.get("syslog"):
        enriched_alarm["syslog"] = event.get("syslog")

    enriched_events_col.update_one(
        {"alarm_id": enriched_alarm.get("alarm_id")},
        {"$set": enriched_alarm},
        upsert=True
    )

    return enriched_alarm