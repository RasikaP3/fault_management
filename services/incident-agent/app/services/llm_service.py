import requests

from app.config import NVIDIA_API_KEY, NOC_LANGUAGE

MODELS = [
    "deepseek-ai/deepseek-r1-distill-qwen-14b"
]

TONE_MAP = {
    "P1": "urgent, direct, action-oriented",
    "P2": "assertive and professional",
    "P3": "calm and informative",
    "P4": "factual and brief"
}


def call_llm(prompt, max_tokens=300):
    if not NVIDIA_API_KEY:
        return None

    for model in MODELS:
        try:
            response = requests.post(
                "https://integrate.api.nvidia.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {NVIDIA_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "max_tokens": max_tokens,
                    "temperature": 0.2
                },
                timeout=30
            )

            if response.status_code == 200:
                text = response.json()["choices"][0]["message"]["content"].strip()
                if text:
                    return text

        except Exception:
            return None

    return None


def generate_incident_messages(alarm, incident):
    priority = (incident.get("priority") or "P4").upper()
    tone = TONE_MAP.get(priority, TONE_MAP["P4"])

    device = incident.get("device_name", "device")
    alarm_type = incident.get("incident_type") or incident.get("normalized_alarm_type") or "Incident"
    root_cause = incident.get("root_cause", "unknown")
    customers = incident.get("customers_affected", 0)
    services = incident.get("services_affected", 0)
    impact = incident.get("impact_score", 0.0)
    location = incident.get("location", "")

    summary = alarm.get("summary") or call_llm(
        f"Write a 2 sentence NOC technical incident summary. "
        f"Tone: {tone}. Language: {NOC_LANGUAGE}. "
        f"Device: {device}. Alarm: {alarm_type}. Root cause: {root_cause}. "
        f"Priority: {priority}. Location: {location}. "
        f"Customers affected: {customers}. Impact score: {impact}.",
        max_tokens=120
    ) or f"{alarm_type} detected on {device}. Probable root cause: {root_cause}."

    executive_brief = alarm.get("executive_brief") or call_llm(
        f"Write a 2 sentence executive brief. "
        f"Priority: {priority}. Device: {device}. Alarm: {alarm_type}. "
        f"Customers affected: {customers}. Services affected: {services}.",
        max_tokens=100
    ) or f"{priority} incident on {device} affecting {customers} customer(s)."

    customer_message = alarm.get("customer_message") or call_llm(
        f"Write a non-technical customer service notice in 1 sentence. "
        f"Do not mention internal device names. Services affected: {services}.",
        max_tokens=80
    ) or "We are investigating a service issue and working to restore normal operations."

    root_cause_note = alarm.get("root_cause_note") or root_cause

    priority_message = alarm.get("priority_message") or (
        f"[{priority}] {alarm_type} on {device} requires attention."
    )

    return {
        "summary": summary,
        "executive_brief": executive_brief,
        "customer_message": customer_message,
        "root_cause_note": root_cause_note,
        "priority_message": priority_message
    }