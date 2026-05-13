import time
import threading

from app.config import TOPIC_NAME, OUTPUT_FILE, MAX_EVENTS, EVENT_INTERVAL_SECONDS
from app.kafka.producer import create_kafka_producer
from app.kafka.ack_consumer import create_ack_consumer
from app.generators.event_generator import generate_event
from app.storage.file_storage import save_event_to_file
from app.storage.ack_storage import save_ack_event
from app.utils.logger import get_logger

logger = get_logger()


def listen_for_ack():
    ack_consumer = create_ack_consumer()

    logger.info("👂 Listening for ACKs on faultAckEvents")

    for msg in ack_consumer:
        ack_event = msg.value
        alarm_id = ack_event.get("alarm_id")

        save_ack_event(ack_event)

        status = str(ack_event.get("status", "")).strip().upper()

        if status == "ACKNOWLEDGED":
            logger.info(f"✅ ACK RECEIVED | {alarm_id} | {status} | {ack_event}")
        else:
            logger.error(f"❌ ACK RECEIVED | {alarm_id} | FAILED | {ack_event}")

def run():
    producer = create_kafka_producer()

    logger.info("🚀 Starting Fault Generator")
    logger.info(f"📡 Sending to Kafka topic: {TOPIC_NAME}")

    threading.Thread(
        target=listen_for_ack,
        daemon=True
    ).start()

    count = 0

    try:
        while True:
            event = generate_event()

            producer.send(TOPIC_NAME, value=event)
            producer.flush()

            count += 1

            logger.info(
                f"📤 Event {count} | "
                f"{event['alarm_id']} | "
                f"{event['device_name']} | "
                f"{event['alarm_type']} | "
                f"{event['source']}"
            )

            save_event_to_file(
                event=event,
                file_path=OUTPUT_FILE,
                max_events=MAX_EVENTS
            )

            time.sleep(EVENT_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        logger.info(f"⏹️ Stopped after {count} events")
        producer.close()

    except Exception as e:
        logger.exception(f"❌ Fault Generator crashed: {e}")


if __name__ == "__main__":
    run()