import json
from kafka import KafkaConsumer
from app.config import KAFKA_BROKER, ACK_TOPIC


def create_ack_consumer():
    """
    Kafka consumer for ACK events from orchestration agents.
    """

    consumer = KafkaConsumer(
        ACK_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id="fault-generation-ack-group",
        value_deserializer=lambda value: json.loads(value.decode("utf-8"))
    )

    return consumer


# 🔥 OPTIONAL (VERY USEFUL FOR DEBUGGING)
def consume_acks():
    consumer = create_ack_consumer()

    print(f"👂 Listening for ACKs on {ACK_TOPIC}")

    for msg in consumer:
        ack = msg.value

        alarm_id = ack.get("alarm_id")
        status = str(ack.get("status", "")).strip().upper()

        if status in ["SUCCESS", "ACKNOWLEDGED", "RECEIVED"]:
            print(f"✅ ACK RECEIVED | {ack.get('alarm_id')} | {status} | {ack}")
        else:
            print(f"❌ ACK RECEIVED || {ack.get('alarm_id')} | FAILED | {ack}")

            print(json.dumps(ack, indent=2))