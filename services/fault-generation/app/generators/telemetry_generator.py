import random
from app.topology.network_topology import get_device_tier

DEVICE_BASELINES = {
    "core": {"cpu": 40, "latency": 50, "packet_loss": 0.2},
    "agg":  {"cpu": 45, "latency": 80, "packet_loss": 0.4},
    "acc":  {"cpu": 50, "latency": 120, "packet_loss": 0.8},
    "edge": {"cpu": 35, "latency": 150, "packet_loss": 1.2}
}


def generate_telemetry_metrics(device):
    tier = get_device_tier(device)
    base = DEVICE_BASELINES[tier]

    return {
        "cpu_utilization": round(random.gauss(base["cpu"] + 45, 5), 2),
        "latency_ms": round(random.gauss(base["latency"] + 150, 30), 1),
        "packet_loss_percent": round(random.gauss(base["packet_loss"] + 2, 0.5), 2)
    }