def topology_agent(state):
    alarm = state["alarm"]

    parent = alarm.get("parent_device")
    is_correlated = alarm.get("is_correlated", False)
    root_prob = alarm.get("root_cause_probability", 0)

    suppressed = False
    root_device = None

    if is_correlated and parent and root_prob >= 0.6:
        suppressed = True
        root_device = parent

    services_affected = alarm.get("services_affected", 0) or 0
    customers_affected = alarm.get("customers_affected", 0) or 0

    impact = services_affected + customers_affected

    state["topology_suppressed"] = suppressed
    state["root_device"] = root_device
    state["impact_radius"] = impact

    return state