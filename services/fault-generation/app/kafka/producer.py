import json
from kafka import KafkaProducer
from app.config import KAFKA_BROKER


def create_kafka_producer():
    return KafkaProducer(
        bootstrap_servers=KAFKA_BROKER,
        value_serializer=lambda v: json.dumps(v).encode("utf-8")
    )