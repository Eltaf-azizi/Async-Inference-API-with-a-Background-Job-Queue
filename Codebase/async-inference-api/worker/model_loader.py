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


def get_pipeline():
    global _pipeline
    if _pipeline is None:
        with _lock:
            if _pipeline is None:
                logger.info("Loading HuggingFace pipeline: %s", settings.hf_model_name)
                from transformers import pipeline  # deferred heavy import
                _pipeline = pipeline(
                    settings.hf_task,
                    model=settings.hf_model_name,
                    device=-1,  # CPU; set >=0 for GPU
                    truncation=True,
                )
                logger.info("HuggingFace pipeline ready")
    return _pipeline
    