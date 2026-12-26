"""Thread-safe lazy singleton for the HuggingFace pipeline.

The `transformers` import is deferred to the first `get_pipeline()` call so
that neither the API process nor the worker process pays the import cost at
startup. The model is loaded exactly once per process.
"""

import logging
import threading

from api.config import settings

logger = logging.getLogger(__name__)

_pipeline = None
_lock = threading.Lock()

