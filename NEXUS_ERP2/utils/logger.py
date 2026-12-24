# Logger (utils)
import logging
import os

os.makedirs("reports", exist_ok=True)

logging.basicConfig(
    filename="reports/nexus_activity.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def log_activity(message):
    logging.info(message)


def log_error(message):
    logging.error(message)