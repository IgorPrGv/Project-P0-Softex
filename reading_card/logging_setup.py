"""Configure execution logs.

Logs go to logs/app.log (ignored by git). They record what helps to understand a run
(model, duration, input size, finish reason, token usage, error type) and never the
API key, the abstract or the model answer.
"""

import logging
import os
from pathlib import Path

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "app.log"
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def setup_logging(level_name: str | None = None) -> None:
    """Send the application logs to logs/app.log. LOG_LEVEL defaults to INFO."""
    level_name = (level_name or os.environ.get("LOG_LEVEL") or "INFO").strip().upper()
    level = logging.getLevelNamesMapping().get(level_name, logging.INFO)

    LOG_DIR.mkdir(exist_ok=True)
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter(LOG_FORMAT))

    app_logger = logging.getLogger("reading_card")
    app_logger.setLevel(level)
    for old_handler in app_logger.handlers:
        old_handler.close()
    app_logger.handlers = [handler]
    app_logger.propagate = False

    # SDK and HTTP libraries stay quiet: their DEBUG output can include request bodies.
    for name in ("openai", "httpx", "httpx2", "httpcore", "httpcore2"):
        logging.getLogger(name).setLevel(logging.WARNING)
