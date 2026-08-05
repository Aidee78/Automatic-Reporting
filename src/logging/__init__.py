"""
Application logging infrastructure.

This package provides a centralized logging system for the
Production Output Report application.

Features
--------
- Console logging
- Rotating file logging
- Email logging (Phase 2)
- Custom formatters
- Custom filters
- Centralized logger creation

Typical Usage
-------------
Configure logging once during application startup:

    from infrastructure.logging import configure_logging

    configure_logging()

Then obtain loggers anywhere in the application:

    from infrastructure.logging import get_logger

    logger = get_logger(__name__)

    logger.info("Application started.")
"""

from .configuration import configure_logging
from .logger import (
    get_logger,
    get_root_logger,
    set_level,
)

__all__ = [
    "configure_logging",
    "get_logger",
    "get_root_logger",
    "set_level",
]