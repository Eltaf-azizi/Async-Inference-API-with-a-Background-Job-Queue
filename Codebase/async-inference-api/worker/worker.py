"""RQ worker entrypoint."""

import logging

import redis
from rq import Queue, Worker

from api.config import settings
from api.logging_conf import configure_logging
from worker.shutdown import install_signal_handlers

configure_logging()
logger = logging.getLogger(__name__)


def main() -> None:
    connection = redis.from_url(settings.redis_url)
    queues = [Queue(settings.queue_name, connection=connection)]
    worker = Worker(queues, connection=connection)
    install_signal_handlers(worker)
    logger.info("Worker starting on queue '%s'", settings.queue_name)
    worker.work(with_scheduler=False)


if __name__ == "__main__":
    main()