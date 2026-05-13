from datetime import timedelta, datetime
from collections import defaultdict

FLAP_WINDOW = timedelta(seconds=120)
FLAP_THRESHOLD = 3

flap_memory = defaultdict(list)
flap_state = {}


def get_ts(alarm):
    created_at = alarm.get("createdAt")

    if not created_at:
        return datetime.utcnow()

    return datetime.fromisoformat(
        created_at.replace("Z", "+00:00")
    ).replace(tzinfo=None)


def flapping_agent(state):
    alarm = state["alarm"]

    device = alarm.get("device_name")

    if not device:
        state["is_flapping"] = False
        return state

    ts = get_ts(alarm)

    history = flap_memory[device]

    history = [
        item for item in history
        if (ts - item) <= FLAP_WINDOW
    ]

    if alarm.get("status") == "OPEN":
        history.append(ts)

    flap_memory[device] = history

    is_flapping = len(history) >= FLAP_THRESHOLD

    flap_state[device] = is_flapping

    state["is_flapping"] = is_flapping
    state["flap_count"] = len(history)

    return state