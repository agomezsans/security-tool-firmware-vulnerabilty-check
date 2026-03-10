"""Logging configuration for the application."""

import logging
import sys
from pathlib import Path

from config.settings import settings


def setup_logging() -> logging.Logger:
    """Configure and return the application logger.

    Sets up both console and file handlers with appropriate formatting.

    Returns:
        Configured root logger instance.
    """
    logger = logging.getLogger("fvc")
    logger.setLevel(getattr(logging, settings.log_level.upper(), logging.INFO))

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    log_path = Path(settings.log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


logger = setup_logging()
