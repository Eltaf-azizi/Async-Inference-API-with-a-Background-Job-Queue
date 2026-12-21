"""Worker behaviour tests (signal handling)."""

import signal
from unittest.mock import MagicMock

from worker import shutdown as shutdown_mod
from worker.shutdown import install_signal_handlers


def test_install_signal_handlers_installs_handlers():
    mock_worker = MagicMock()
    install_signal_handlers(mock_worker)
    # Restore defaults so pytest is not affected.
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    signal.signal(signal.SIGINT, signal.SIG_DFL)

