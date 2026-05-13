from datetime import datetime
from math import radians, cos, sin, asin, sqrt

from app.database.mongo import engineers_col, dispatches_col, field_force_col

def remove_mongo_id(data):
    if isinstance(data, dict):
        data.pop("_id", None)
        return {key: remove_mongo_id(value) for key, value in data.items()}

    if isinstance(data, list):
        return [remove_mongo_id(item) for item in data]

    return data

ENGINEER_SEED = [
    {"name": "Kiran", "skill": "hardware", "shift": "Morning", "workload": 0, "location": "Pune", "lat": 18.5204, "lon": 73.8567, "status": "idle"},
    {"name": "Amit", "skill": "network", "shift": "Morning", "workload": 0, "location": "Pune", "lat": 18.5204, "lon": 73.8567, "status": "idle"},
    {"name": "Rahul", "skill": "config", "shift": "Morning", "workload": 0, "location": "Mumbai", "lat": 19.0760, "lon": 72.8777, "status": "idle"},
    {"name": "Karan", "skill": "network", "shift": "Morning", "workload": 0, "location": "Pune", "lat": 18.5204, "lon": 73.8567, "status": "idle"},

    {"name": "Sneha", "skill": "config", "shift": "Afternoon", "workload": 0, "location": "Pune", "lat": 18.5204, "lon": 73.8567, "status": "idle"},
    {"name": "Vikram", "skill": "hardware", "shift": "Afternoon", "workload": 0, "location": "Delhi", "lat": 28.6139, "lon": 77.2090, "status": "idle"},
    {"name": "Ankit", "skill": "network", "shift": "Afternoon", "workload": 0, "location": "Pune", "lat": 18.5204, "lon": 73.8567, "status": "idle"},
    {"name": "Pooja", "skill": "network", "shift": "Afternoon", "workload": 0, "location": "Mumbai", "lat": 19.0760, "lon": 72.8777, "status": "idle"},

    {"name": "Arjun", "skill": "network", "shift": "Night", "workload": 0, "location": "Pune", "lat": 18.5204, "lon": 73.8567, "status": "idle"},
    {"name": "Neha", "skill": "hardware", "shift": "Night", "workload": 0, "location": "Mumbai", "lat": 19.0760, "lon": 72.8777, "status": "idle"},
    {"name": "Rohit", "skill": "config", "shift": "Night", "workload": 0, "location": "Pune", "lat": 18.5204, "lon": 73.8567, "status": "idle"},
    {"name": "Suresh", "skill": "hardware", "shift": "Night", "workload": 0, "location": "Delhi", "lat": 28.6139, "lon": 77.2090, "status": "idle"},
]

LOCATIONS_COORDS = {
    "Pune": (18.5204, 73.8567),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "DC1": (19.0760, 72.8777),
    "DC2": (18.5204, 73.8567),
    "DC3": (28.6139, 77.2090),
    "Branch-1": (19.0760, 72.8777),
    "Branch-2": (18.5204, 73.8567),
    "Branch-3": (28.6139, 77.2090),
}

DEFAULT_LOCATION = "Pune"


def seed_engineers():
    if engineers_col.count_documents({}) == 0:
        engineers_col.insert_many(ENGINEER_SEED)


def current_shift():
    hour = datetime.now().hour

    if 6 <= hour < 14:
        return "Morning"

    if 14 <= hour < 22:
        return "Afternoon"

    return "Night"


def detect_skill(ticket):
    combined = " ".join([
        str(ticket.get("alarm_type", "")),
        str(ticket.get("incident_type", "")),
        str(ticket.get("normalized_alarm_type", "")),
        str(ticket.get("category", "")),
        str(ticket.get("root_cause", "")),
    ]).lower()

    if any(word in combined for word in ["network", "connectivity", "link", "routing", "bgp", "ospf", "mpls"]):
        return "network"

    if any(word in combined for word in ["hardware", "component", "power", "facilities", "fan", "sfp"]):
        return "hardware"

    if any(word in combined for word in ["config", "configuration", "software", "security", "acl"]):
        return "config"

    return "network"


def resolve_location(ticket):
    location = ticket.get("location") or DEFAULT_LOCATION

    if location in LOCATIONS_COORDS:
        return location, LOCATIONS_COORDS[location]

    return DEFAULT_LOCATION, LOCATIONS_COORDS[DEFAULT_LOCATION]


def haversine(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(
        radians,
        [lat1, lon1, lat2, lon2]
    )

    value = (
        sin((lat2 - lat1) / 2) ** 2
        + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    )

    return 6371 * 2 * asin(sqrt(value))


def load_engineers():
    seed_engineers()

    shift = current_shift()

    engineers = list(engineers_col.find(
        {"shift": shift},
        {"_id": 0}
    ))

    if not engineers:
        engineers = ENGINEER_SEED

    return engineers


def assign_engineer(ticket):
    required_skill = detect_skill(ticket)
    ticket_location, (ticket_lat, ticket_lon) = resolve_location(ticket)

    engineers = load_engineers()

    candidates = [
        engineer for engineer in engineers
        if engineer.get("skill") == required_skill
    ]

    if not candidates:
        candidates = engineers

    available_candidates = [
        engineer for engineer in candidates
        if engineer.get("status", "idle") in ["idle", "online", "available"]
    ]

    if not available_candidates:
        available_candidates = candidates

    scored = []

    for engineer in available_candidates:
        distance = haversine(
            ticket_lat,
            ticket_lon,
            engineer.get("lat", ticket_lat),
            engineer.get("lon", ticket_lon)
        )

        score = (
            engineer.get("workload", 0) * 10
            + distance
        )

        scored.append({
            "engineer": engineer,
            "distance_km": round(distance, 2),
            "score": round(score, 2)
        })

    scored.sort(key=lambda item: item["score"])

    selected = scored[0]
    engineer = selected["engineer"]

    engineers_col.update_one(
        {"name": engineer.get("name")},
        {
            "$set": {
                "status": "busy",
                "last_seen": datetime.now().isoformat()
            },
            "$inc": {
                "workload": 1
            }
        },
        upsert=True
    )

    engineer["status"] = "busy"
    engineer["workload"] = engineer.get("workload", 0) + 1
    engineer["distance_km"] = selected["distance_km"]
    engineer["matched_skill"] = required_skill
    engineer["ticket_location"] = ticket_location

    return engineer


def should_field_force(ticket, engineer):
    priority = ticket.get("priority")
    decision = str(ticket.get("decision") or "").upper()

    if "FIELD" in decision:
        return True

    if engineer.get("skill") == "hardware" and priority in ["P1", "P2"]:
        return True

    if ticket.get("category") == "Facilities / Power":
        return True

    return False


def normalize_dispatch_input(raw):
    """
    Handles:
    1. {"ticket": {...}, "incident": {...}}
    2. direct ticket object
    3. {"event": {...}}
    """

    if isinstance(raw, dict) and "event" in raw and isinstance(raw["event"], dict):
        raw = raw["event"]

    if isinstance(raw, dict) and "ticket" in raw:
        return raw.get("ticket"), raw.get("incident", {})

    return raw, {}


def build_dispatch(raw):
    ticket, incident = normalize_dispatch_input(raw)

    if not ticket or not ticket.get("ticket_id"):
        raise ValueError("Missing ticket_id")

    existing = dispatches_col.find_one(
        {"ticket.ticket_id": ticket.get("ticket_id")}
    )

    if existing:
        existing["duplicate"] = True
        return remove_mongo_id(existing)

    engineer = assign_engineer(ticket)

    dispatch = {
        "ticket": ticket,
        "incident": incident,
        "engineer": engineer,
        "dispatch_time": datetime.now().isoformat(),
        "shift": current_shift(),
        "status": "DISPATCHED"
    }

    if should_field_force(ticket, engineer):
        field_force_event = {
            "ticket_id": ticket.get("ticket_id"),
            "engineer": engineer.get("name"),
            "location": ticket.get("location"),
            "priority": ticket.get("priority"),
            "timestamp": datetime.now().isoformat(),
            "status": "FIELD_FORCE_TRIGGERED"
        }

        dispatch["field_force_dispatch"] = field_force_event

        field_force_col.insert_one(field_force_event)

    dispatches_col.update_one(
        {"ticket.ticket_id": ticket.get("ticket_id")},
        {"$set": dispatch},
        upsert=True
    )

    return remove_mongo_id(dispatch)