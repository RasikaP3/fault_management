TOPOLOGY = {
    "core-1": ["agg-1", "agg-2"],
    "agg-1": ["acc-1", "acc-2"],
    "agg-2": ["acc-3", "acc-4"],
    "acc-1": ["s1", "pc1", "s2"],
    "acc-2": ["s3", "s4", "pc2"],
    "acc-3": ["pc3", "s5", "pc4"],
    "acc-4": ["s6", "pc5", "pc6"]
}

ALL_DEVICES = list(set(
    list(TOPOLOGY.keys()) +
    [device for children in TOPOLOGY.values() for device in children]
))

INTERFACES = ["ge-0/0/1", "ge-0/0/2", "ge-0/0/3"]


def get_device_role(device):
    if device.startswith("core"):
        return "core"
    if device.startswith("agg"):
        return "aggregation"
    if device.startswith("acc"):
        return "access"
    return "edge"


def get_device_tier(device):
    if device.startswith("core"):
        return "core"
    if device.startswith("agg"):
        return "agg"
    if device.startswith("acc"):
        return "acc"
    return "edge"


def get_parent_device(device):
    for parent, children in TOPOLOGY.items():
        if device in children:
            return parent
    return None