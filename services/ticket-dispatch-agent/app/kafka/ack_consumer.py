import json
from kafka import KafkaConsumer

from app.config import KAFKA_BROKER, DISPATCH_ACK_TOPIC


def create_ack_consumer():
    return KafkaConsumer(
        DISPATCH_ACK_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id="ticket-dispatch-ack-group",
        value_deserializer=lambda value: json.loads(value.decode("utf-8"))
    )