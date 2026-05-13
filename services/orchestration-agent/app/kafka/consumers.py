import json
from kafka import KafkaConsumer

from app.config import KAFKA_BROKER


def create_consumer(topic, group_id):
    return KafkaConsumer(
        topic,
        bootstrap_servers=KAFKA_BROKER,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id=group_id,
        value_deserializer=lambda value: json.loads(value.decode("utf-8"))
    )