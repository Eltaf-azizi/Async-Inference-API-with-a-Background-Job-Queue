"""The job function executed by the RQ worker.

Must be importable from both the API (to enqueue) and the worker (to run).
The HuggingFace model is loaded lazily, so importing this module is cheap.
"""

import logging

from worker.model_loader import get_pipeline

logger = logging.getLogger(__name__)


def run_inference(text: str) -> dict:
    """Run the sentiment pipeline and return a JSON-serialisable dict."""
    pipe = get_pipeline()
    prediction = pipe(text)
    logger.info("Inference complete for input of length %d", len(text))
    return {"input": text, "prediction": prediction}