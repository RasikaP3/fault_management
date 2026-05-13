from fastapi import FastAPI

from app.routers import (
    auth,
    dashboard,
    fault_generation,
    monitoring,
    classification,
    suppression,
    incident,
    ticket,
    dispatch,
    communication,
    analytics,
    network,
    workflow,
    settings,
    orchestration
)

app = FastAPI(
    title="Agentic NOC Fault Management API",
    description="APIs for dashboard, alarms, incidents, tickets, topology, workflow and NOC assistant",
    version="3.0.0"
)

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])

app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(fault_generation.router, prefix="/api/fault-generation", tags=["Fault Generation"])
app.include_router(classification.router, prefix="/api/classification", tags=["Classification"])
app.include_router(suppression.router, prefix="/api/suppression", tags=["Suppression"])
app.include_router(incident.router, prefix="/api/notification", tags=["Notification Management"])
app.include_router(ticket.router, prefix="/api/tickets", tags=["Change / Ticket Management"])
app.include_router(dispatch.router, prefix="/api/dispatch", tags=["Dispatch"])
# app.include_router(monitoring.router, prefix="/api/faults", tags=["Fault Management"])
app.include_router(communication.router, prefix="/api/communication", tags=["Communication"])
app.include_router(orchestration.router, prefix="/api/orchestration", tags=["Orchestration"])
# app.include_router(analytics.router, prefix="/api/analytics", tags=["Fault Analytics"])
# app.include_router(network.router, prefix="/api/network", tags=["Network Topology"])
app.include_router(settings.router, prefix="/api/settings", tags=["Settings"])
# app.include_router(workflow.router, prefix="/api/workflow", tags=["Fault Management Process"])

# Technical pipeline APIs






@app.get("/")
def root():
    return {
        "message": "Agentic NOC API Gateway Running",
        "swagger": "/docs",
        "version": "3.0.0"
    }


@app.get("/health")
def health():
    return {"status": "UP"}