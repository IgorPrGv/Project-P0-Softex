"""Configure the execution logs."""

import logging
import os
from pathlib import Path

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "app.log"
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def setup_logging(level_name: str | None = None) -> None:
    """Write the application logs to logs/app.log."""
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

    # Library logs could expose the request content.
    for name in ("openai", "httpx", "httpx2", "httpcore", "httpcore2"):
        logging.getLogger(name).setLevel(logging.WARNING)
