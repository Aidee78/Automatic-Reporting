"""
Provides application loggers.

This module is the single entry point for obtaining loggers throughout the
application. It intentionally does NOT configure logging; configuration is
performed once during application startup by `configuration.configure_logging()`.

Usage
-----
from logging.logger import get_logger

logger = get_logger(__name__)

logger.info("Application started")
logger.error("Workbook could not be opened")
"""

from __future__ import annotations

import logging
from typing import Optional


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Return a configured logger.

    Parameters
    ----------
    name:
        Usually pass __name__ from the calling module.

    Returns
    -------
    logging.Logger
        A logger instance.

    Examples
    --------
    >>> logger = get_logger(__name__)
    >>> logger.info("Workbook saved.")
    """

    return logging.getLogger(name)


def get_root_logger() -> logging.Logger:
    """
    Return the application's root logger.

    This is primarily intended for use by the logging infrastructure itself,
    not by application modules.

    Returns
    -------
    logging.Logger
    """

    return logging.getLogger()


def set_level(level: int) -> None:
    """
    Change the global logging level at runtime.

    Useful during debugging or when enabling verbose logging without
    restarting the application.

    Parameters
    ----------
    level:
        A standard logging level.

        Examples:
            logging.DEBUG
            logging.INFO
            logging.WARNING
            logging.ERROR
            logging.CRITICAL
    """

    get_root_logger().setLevel(level)