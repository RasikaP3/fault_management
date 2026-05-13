import threading
import time

from app.agents.orchestration_agent_1 import run as run_orchestration_agent_1
from app.agents.orchestration_agent_2 import run as run_orchestration_agent_2
from app.agents.orchestration_agent_3 import run as run_orchestration_agent_3
from app.agents.orchestration_agent_4 import run as run_orchestration_agent_4
from app.utils.logger import get_logger

logger = get_logger()


def start_thread(name, target):
    thread = threading.Thread(
        target=target,
        name=name,
        daemon=True
    )
    thread.start()
    logger.info(f"✅ Started {name}")
    return thread


def run():
    logger.info("🚀 Multi-stage Orchestration Agent Started")

    start_thread("orchestration_agent_1", run_orchestration_agent_1)
    start_thread("orchestration_agent_2", run_orchestration_agent_2)
    start_thread("orchestration_agent_3", run_orchestration_agent_3)
    start_thread("orchestration_agent_4", run_orchestration_agent_4)

    while True:
        time.sleep(10)


if __name__ == "__main__":
    run()