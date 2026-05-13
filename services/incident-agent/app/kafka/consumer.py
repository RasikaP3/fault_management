import json
from kafka import KafkaConsumer

from app.config import KAFKA_BROKER, INCIDENT_INPUT_TOPIC


def create_consumer():
    return KafkaConsumer(
        INCIDENT_INPUT_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id="incident-agent-group",
        value_deserializer=lambda value: json.loads(value.decode("utf-8"))
    )