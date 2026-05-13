import json
from kafka import KafkaProducer
from bson import ObjectId

from app.config import KAFKA_BROKER


def json_serializer(obj):
    if isinstance(obj, ObjectId):
        return str(obj)

    raise TypeError(f"Type {type(obj)} not serializable")


def create_producer():
    return KafkaProducer(
        bootstrap_servers=KAFKA_BROKER,
        value_serializer=lambda value: json.dumps(
            value,
            default=json_serializer
        ).encode("utf-8"),
        retries=3
    )