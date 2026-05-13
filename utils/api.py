# api.py

from fastapi import FastAPI, HTTPException
from typing import List, Dict
from datetime import datetime
from Agents.Orchestration import get_all_alarms, get_alarm_by_id
from Agents.orchestration_agent import get_incidents, create_incident, update_incident
app = FastAPI(title="Fault Management API")

BASE_URL = "/v1"

# ==============================
# 🔐 AUTH APIs
# ==============================

@app.post(f"{BASE_URL}/auth/login")
def login(data: dict):
    return {
        "token": "jwt-token",
        "user": {
            "name": "Admin User",
            "email": "admin@telecom.com",
            "role": data.get("role")
        }
    }

@app.delete(f"{BASE_URL}/auth/logout")
def logout():
    return {"message": "Logged out successfully"}

@app.post(f"{BASE_URL}/auth/register")
def register(data: dict):
    return {"message": "User registered"}

# ==============================
# 📊 DASHBOARD APIs
# ==============================

@app.get(f"{BASE_URL}/dashboard/stats")
def dashboard_stats():
    return {
        "totalAlarms": 247,
        "criticalAlarms": 18,
        "openTickets": 43,
        "resolvedToday": 76,
        "networkHealth": 94,
        "avgResolution": "2.4h",
        "activeIncidents": 5,
        "suppressed": 12
    }

@app.get(f"{BASE_URL}/dashboard/recent-alarms")
def recent_alarms():
    return [{"id": "A001", "severity": "critical"}]

@app.get(f"{BASE_URL}/dashboard/trend")
def dashboard_trend():
    return [
        {"time": "00:00", "critical": 4, "major": 12, "minor": 20}
    ]

# ==============================
# 🚨 ALARM MANAGEMENT
# ==============================

#------- get the list of the alarms -----------
@app.get(f"{BASE_URL}/alarms")
def get_alarms():
    try:
        alarms = get_all_alarms()
        return alarms
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

#---------- get the alarm with ID ----------------
@app.get(f"{BASE_URL}/alarms/{{alarm_id}}")
def get_alarm(alarm_id: str):
    try:
        alarm = get_alarm_by_id(alarm_id)

        if not alarm:
            raise HTTPException(status_code=404, detail="Alarm not found")

        return alarm

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.patch(f"{BASE_URL}/alarms/{{alarm_id}}/acknowledge")
def ack_alarm(alarm_id: str):
    return {"message": f"Alarm {alarm_id} acknowledged"}

@app.patch(f"{BASE_URL}/alarms/{{alarm_id}}/clear")
def clear_alarm(alarm_id: str):
    return {"message": f"Alarm {alarm_id} cleared"}

# ==============================
# 🔥 SUPRESSION
# ==============================

@app.post("/alarm/process")
def process_alarm(alarm: dict):
    return process_alarm_service(alarm)


@app.post("/alarm/process-kafka")
def process_alarm_kafka(alarm: dict):
    return process_and_publish_alarm(alarm)


@app.get("/alarms")
def get_alarms():
    return get_enriched_alarms_service()

# ==============================
# 🔥 INCIDENT MANAGEMENT
# ==============================

@app.get(f"{BASE_URL}/incidents")
def get_incidents():
    return [{"id": "INC-2401", "status": "Active"}]

@app.post(f"{BASE_URL}/incidents")
def create_incident(data: dict):
    return {"id": "INC-NEW", **data}

@app.patch(f"{BASE_URL}/incidents/{{incident_id}}")
def update_incident(incident_id: str, data: dict):
    return {"id": incident_id, **data}

# ==============================
# 🎫 TICKET MANAGEMENT
# ==============================

@app.get("/")
def home():
    return get_home()


@app.get("/dashboard")
def dashboard():
    return get_dashboard_data(collection, MONGO_OK)


@app.get("/tickets")
def get_all():
    return get_all_tickets(collection, MONGO_OK)


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: str):
    return get_ticket_by_id(collection, MONGO_OK, ticket_id)

# ==============================
# 🎫 TICKET dispatch
# ==============================

@app.post("/login")
def login(name: str):
    return login_engineer_service(name)

@app.post("/dispatch")
def dispatch(ticket: dict):
    return dispatch_ticket_service(ticket)

@app.get("/engineers")
def engineers():
    return get_engineer_status_service()    

# ==============================
# 🌐 NETWORK
# ==============================

@app.get(f"{BASE_URL}/network/topology")
def topology():
    return {
        "nodes": [{"id": "core1", "label": "Core Router 1", "status": "critical"}],
        "links": [["core1", "dist1"]]
    }

@app.get(f"{BASE_URL}/network/devices")
def devices():
    return [{"name": "RTR-CORE-01", "status": "critical"}]

# ==============================
# 🤖 AGENTIC WORKFLOW
# ==============================

@app.get(f"{BASE_URL}/workflows")
def workflows():
    return [{"id": "fault-management"}]

@app.post(f"{BASE_URL}/workflows/{{workflow_id}}/run")
def run_workflow(workflow_id: str):
    return {
        "executionId": "EXEC-001",
        "status": "running"
    }

@app.get(f"{BASE_URL}/workflows/fault-management")
def fault_workflow():
    return {
        "id": "fault-management",
        "steps": [
            {"id": "monitoring", "status": "queued"},
            {"id": "incident", "status": "queued"}
        ]
    }

@app.post(f"{BASE_URL}/workflows/fault-management/run")
def run_fault_workflow():
    return {
        "executionId": "EXEC-20260420-001",
        "status": "running",
        "startedAt": datetime.utcnow()
    }

@app.get(f"{BASE_URL}/workflows/executions/{{execution_id}}")
def execution_status(execution_id: str):
    return {"executionId": execution_id, "status": "running"}

@app.get(f"{BASE_URL}/workflows/executions/{{execution_id}}/logs")
def execution_logs(execution_id: str):
    return [
        {
            "id": "LOG-001",
            "timestamp": datetime.utcnow(),
            "message": "Monitoring completed"
        }
    ]

@app.post(f"{BASE_URL}/noc-assistant/chat")
def noc_chat(data: dict):
    return {
        "answer": "Critical routing fault detected and handled."
    }

# ==============================
# 📈 ANALYTICS
# ==============================

# @app.get(f"{BASE_URL}/analytics/faults")
# def analytics_faults():
#     return [{"month": "Apr", "critical": 42}]

# @app.get(f"{BASE_URL}/analytics/categories")
# def analytics_categories():
#     return [{"name": "Routing", "value": 32}]

# ==============================
# ⚙️ SETTINGS
# ==============================

@app.get(f"{BASE_URL}/settings")
def get_settings():
    return {"notifications": {"email": True}}

@app.put(f"{BASE_URL}/settings")
def update_settings(data: dict):
    return {"message": "Settings updated"}