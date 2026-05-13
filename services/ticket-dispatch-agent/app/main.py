import json
import threading

from app.config import OUTPUT_TOPIC, FIELD_FORCE_TOPIC
from app.kafka.consumer import create_consumer
from app.kafka.producer import create_producer
from app.kafka.ack_consumer import create_ack_consumer
from app.services.dispatch_service import build_dispatch
from app.services.file_service import write_dispatch_event, write_failed_event
from app.services.ack_service import save_dispatch_ack
from app.utils.logger import get_logger

logger = get_logger()


def listen_for_ack():
    ack_consumer = create_ack_consumer()

    logger.info("👂 Listening for dispatch ACKs on dispatchAckEvents")

    for msg in ack_consumer:
        ack_event = msg.value
        ticket_id = ack_event.get("ticket_id")
        status = ack_event.get("status")

        save_dispatch_ack(ack_event)

        logger.info("📨 DISPATCH ACK RECEIVED:\n%s", json.dumps(ack_event, indent=2))
        logger.info(f"✅ DISPATCH ACK STATUS | {ticket_id} | {status}")


def run():
    logger.info("🚐 Ticket Dispatch Agent Started")
    logger.info("👂 Listening on topic: dispatchEvents")

    threading.Thread(
        target=listen_for_ack,
        daemon=True
    ).start()

    consumer = create_consumer()
    producer = create_producer()

    for msg in consumer:
        raw_event = msg.value

        try:
            logger.info(
                "📥 Dispatch received:\n%s",
                json.dumps(raw_event, indent=2)
            )

            dispatch = build_dispatch(raw_event)

            write_dispatch_event(dispatch)

            producer.send(OUTPUT_TOPIC, value=dispatch)
            producer.flush()

            if dispatch.get("field_force_dispatch"):
                producer.send(
                    FIELD_FORCE_TOPIC,
                    value=dispatch["field_force_dispatch"]
                )
                producer.flush()

            logger.info(
                "✅ Dispatch completed:\n%s",
                json.dumps(dispatch, indent=2)
            )

        except Exception as e:
            logger.exception("❌ Dispatch Error")
            write_failed_event(raw_event, str(e))


if __name__ == "__main__":
    run()