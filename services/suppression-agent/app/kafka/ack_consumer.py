import json
from kafka import KafkaConsumer

from app.config import KAFKA_BROKER, ACK_TOPIC


def create_ack_consumer():
    return KafkaConsumer(
        ACK_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id="suppression-ack-group",
        value_deserializer=lambda value: json.loads(value.decode("utf-8"))
    )