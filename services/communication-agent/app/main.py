import threading
import time

from app.agents.communication_agent_1 import run as run_communication_agent_1
from app.agents.communication_agent_2 import run as run_communication_agent_2
from app.agents.communication_agent_3 import run as run_communication_agent_3
from app.utils.logger import get_logger

logger = get_logger()


def run():
    logger.info("📡 Communication Agent Service Started")

    threading.Thread(
        target=run_communication_agent_1,
        daemon=True
    ).start()

    threading.Thread(
        target=run_communication_agent_2,
        daemon=True
    ).start()

    threading.Thread(
        target=run_communication_agent_3,
        daemon=True
    ).start()

    while True:
        time.sleep(5)


if __name__ == "__main__":
    run()