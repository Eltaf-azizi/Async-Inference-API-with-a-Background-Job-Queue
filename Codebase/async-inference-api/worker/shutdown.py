"""Graceful shutdown handler for the RQ worker."""

import logging
import signal

logger = logging.getLogger(__name__)


def install_signal_handlers(worker) -> None:
    """Install SIGTERM/SIGINT handlers so in-flight jobs finish before exit."""

    def _handler(signum, _frame):
        logger.info("Received signal %s — requesting graceful stop", signum)
        worker.request_stop()

    signal.signal(signal.SIGTERM, _handler)
    signal.signal(signal.SIGINT, _handler)