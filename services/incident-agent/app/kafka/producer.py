import json
from kafka import KafkaProducer

from app.config import KAFKA_BROKER


def create_producer():
    return KafkaProducer(
        bootstrap_servers=KAFKA_BROKER,
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        retries=3
    )