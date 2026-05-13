import json


def save_event_to_file(event, file_path, max_events=100):
    file_path.parent.mkdir(exist_ok=True, parents=True)

    if file_path.exists():
        try:
            with open(file_path, "r") as f:
                data = json.load(f)

            if not isinstance(data, list):
                data = []
        except Exception:
            data = []
    else:
        data = []

    data.append(event)
    data = data[-max_events:]

    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)


def get_all_events(file_path, limit=50):
    if not file_path.exists():
        return []

    try:
        with open(file_path, "r") as f:
            data = json.load(f)

        if isinstance(data, dict):
            data = [data]

        return data[-limit:]

    except Exception as e:
        print("ERROR:", e)
        return []


def get_event_by_id(file_path, alarm_id):
    if not file_path.exists():
        return None

    try:
        with open(file_path, "r") as f:
            data = json.load(f)
    except Exception:
        return None

    for event in data:
        if event.get("alarm_id") == alarm_id:
            return event

    return None