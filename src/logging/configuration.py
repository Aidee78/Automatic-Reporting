"""
Application logging configuration.

This module configures the application's logging infrastructure.

Logging is configured exactly once during application startup.

Features
--------
- Console logging
- Rotating file logging
- Automatic log directory creation
- Configurable log level
- Custom formatters
- Custom filters
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from .filters import (
    MinimumLevelFilter,
    SensitiveDataFilter,
)
from .formatters import (
    ConsoleFormatter,
    FileFormatter,
)


# -------------------------------------------------------------------------
# Configuration Constants
# -------------------------------------------------------------------------

LOG_DIRECTORY = (Path(__file__).parent / "../../logs").resolve()

LOG_FILE_NAME = "application.log"

LOG_FILE_PATH = LOG_DIRECTORY / LOG_FILE_NAME

MAX_LOG_SIZE = 10 * 1024 * 1024      # 10 MB

BACKUP_COUNT = 10


# -------------------------------------------------------------------------
# Logging Configuration
# -------------------------------------------------------------------------

def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """
    Configure the application's logging system.

    This function should be called exactly once during
    application startup.

    Parameters
    ----------
    level
        Root logging level.

    Returns
    -------
    logging.Logger
        Configured root logger.
    """

    root_logger = logging.getLogger()

    # Prevent duplicate handlers if configure_logging()
    # is accidentally called multiple times.

    if root_logger.handlers:
        return root_logger

    root_logger.setLevel(level)

    LOG_DIRECTORY.mkdir(parents=True,exist_ok=True)

    # ------------------------------------------------------------------
    # Console Handler
    # ------------------------------------------------------------------

    console_handler = logging.StreamHandler()

    console_handler.setLevel(logging.CRITICAL)

    console_handler.setFormatter(ConsoleFormatter())

    console_handler.addFilter(MinimumLevelFilter(level))

    console_handler.addFilter(SensitiveDataFilter())

    root_logger.addHandler(console_handler)

    # ------------------------------------------------------------------
    # File Handler
    # ------------------------------------------------------------------

    file_handler = RotatingFileHandler(filename=LOG_FILE_PATH,maxBytes=MAX_LOG_SIZE,backupCount=BACKUP_COUNT,encoding="utf-8",mode="a")

    file_handler.setLevel(logging.DEBUG)

    file_handler.setFormatter(FileFormatter())

    file_handler.addFilter(SensitiveDataFilter())

    root_logger.addHandler(file_handler)
    root_logger.debug("Logging system initialized.")

    return root_logger