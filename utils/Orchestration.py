from kafka import KafkaConsumer, KafkaProducer
from pymongo import MongoClient
import json
import threading

# =============================
# CONFIG
# =============================
KAFKA_BROKER = "localhost:9092"

RAW_TOPIC = "rawEvents"
MONITORING_TOPIC = "monitoringTopic"
FINAL_TOPIC = "orchestrationTopic"
NOTIFICATION_TOPIC = "notificationEvents"
# =============================
# PRODUCER
# =============================
producer = KafkaProducer(
    bootstrap_servers=KAFKA_BROKER,
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

# =============================
# MONGODB
# =============================
client = MongoClient("mongodb://localhost:27017")
db = client["noc_alarm_system"]
ui_alarms_col = db["ui_alarms"]



notification_logs = []
# =============================
# CONSUMERS FACTORY
# =============================
def create_consumers():
    raw_consumer = KafkaConsumer(
        RAW_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        auto_offset_reset='latest',
        group_id='orchestrator-raw-group',
        value_deserializer=lambda x: json.loads(x.decode('utf-8'))
    )

    final_consumer = KafkaConsumer(
        FINAL_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        auto_offset_reset='latest',
        group_id='orchestrator-final-group',
        value_deserializer=lambda x: json.loads(x.decode('utf-8'))
    )

    notification_consumer = KafkaConsumer(
    NOTIFICATION_TOPIC,
    bootstrap_servers=KAFKA_BROKER,
    auto_offset_reset='latest',
    group_id='orchestrator-notification-group',
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

    return raw_consumer, final_consumer, notification_consumer


# =============================
# PIPELINE START (RAW → MONITORING)
# =============================
def run_pipeline(raw_consumer):
    print("🚀 Orchestrator Pipeline Started")

    for msg in raw_consumer:
        event = msg.value

        try:
            alarm_id = event.get("alarm_id")
            print(f"\n📥 RAW RECEIVED: {alarm_id}")

             # Step 1: send to monitoring
            producer.send(MONITORING_TOPIC, event)
            print(f"➡️ FORWARDED → monitoringTopic: {alarm_id}")
            
             # Step 2: send to suppression agent
            producer.send(FINAL_TOPIC, event)
            print(f"➡️ FORWARDED → orchestrationTopic (suppression): {alarm_id}")

            producer.flush()

            print(f"➡️ FORWARDED → monitoringTopic: {alarm_id}")

        except Exception as e:
            print(f"❌ Pipeline Error: {e}")


# =============================
# FINAL CONSUMER (UI STORAGE)
# =============================
def consume_final_events(final_consumer):
    print("📡 Listening for FINAL alarms (UI layer)...")

    for msg in final_consumer:
        alarm = msg.value

        try:
            alarm_id = alarm.get("alarm_id")
            print(f"\n📥 FINAL RECEIVED: {alarm_id}")

            ui_alarms_col.update_one(
                {"alarm_id": alarm_id},
                {"$set": alarm},
                upsert=True
            )

            print(f"💾 SAVED TO UI DB: {alarm_id}")

        except Exception as e:
            print(f"❌ DB Save Error: {e}")


def consume_notifications(notification_consumer):
    print("📡 Listening for NOTIFICATION events...")

    for msg in notification_consumer:
        event = msg.value

        try:
            alarm_id = event.get("alarm_id")
            print(f"📨 NOTIFICATION RECEIVED: {alarm_id}")

            notification_logs.append(event)

            # optional DB save (same pattern as UI)
            ui_alarms_col.update_one(
                {"alarm_id": alarm_id},
                {"$set": {"notification": event}},
                upsert=True
            )

            print(f"💾 NOTIFICATION SAVED: {alarm_id}")

        except Exception as e:
            print(f"❌ Notification Error: {e}")

# =============================
# API FUNCTIONS (USED BY FASTAPI)
# =============================
def get_all_alarms(limit=50):
    return list(
        ui_alarms_col
        .find({}, {"_id": 0})
        .sort("createdAt", -1)
        .limit(limit)
    )


def get_alarm_by_id(alarm_id):
    return ui_alarms_col.find_one(
        {"alarm_id": alarm_id},
        {"_id": 0}
    )

def get_all_notifications(limit=50):
    return notification_logs[-limit:]

def get_notification_by_alarm(alarm_id):
    return ui_alarms_col.find_one(
        {"alarm_id": alarm_id},
        {"_id": 0, "notification": 1}
    )    

# =============================
# MAIN ENTRY
# =============================
if __name__ == "__main__":

    raw_consumer, final_consumer, notification_consumer = create_consumers()

    # Start pipeline thread
    threading.Thread(
        target=run_pipeline,
        args=(raw_consumer,),
        daemon=True
    ).start()

    # Notification consumer thread
    threading.Thread(
        target=consume_notifications,
        args=(notification_consumer,),
        daemon=True
    ).start()

    # Final consumer (blocking)
    consume_final_events(final_consumer)