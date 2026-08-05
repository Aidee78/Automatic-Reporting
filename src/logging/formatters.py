"""
Application logging formatters.
This module defines the formatter classes used throughout the application.
Each formatter has a specific responsibility:

- ConsoleFormatter
    Human-readable output for developers.

- FileFormatter
    Detailed output for troubleshooting and auditing.
"""

from __future__ import annotations

import logging
from datetime import datetime


class BaseFormatter(logging.Formatter):
    """
    Base formatter shared by all application formatters.

    Ensures timestamps use a consistent format.
    """

    default_time_format = "%Y-%m-%d %H:%M:%S"

    def formatTime(self, record: logging.LogRecord, datefmt: str | None = None) -> str:
        dt = datetime.fromtimestamp(record.created)

        if datefmt:
            return dt.strftime(datefmt)

        return f"{dt.strftime(self.default_time_format)}.{int(record.msecs):03d}"


class ConsoleFormatter(BaseFormatter):
    """
    Formatter used for console logging.
    
    Keeps output concise and easy to scan while running
    the application interactively.
    """

    def __init__(self) -> None:
        super().__init__(
            fmt=(
                "[%(asctime)s] "
                "%(levelname)-8s "
                "[%(name)s] "
                "%(filename)s: line %(lineno)d | "
                "%(message)s"
            )
        )

class FileFormatter(BaseFormatter):
    """
    Formatter used for rotating log files.

    Includes considerably more diagnostic information than
    console logging.
    """

    def __init__(self) -> None:

        super().__init__(
            fmt=(
                "%(asctime)s | "
                "%(levelname)-8s | "
                "%(name)s | "
                "%(filename)s: line %(lineno)d | "
                "%(funcName)s() | "
                "%(message)s"
            )
        )