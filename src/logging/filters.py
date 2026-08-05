"""
Application logging filters.

Filters determine whether a LogRecord should be processed by a handler.

Keeping filters in one module makes it easy to reuse them across
console, file, email, and future logging destinations.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable


class MinimumLevelFilter(logging.Filter):
    """
    Allows records whose level is greater than or equal to
    the configured minimum level.

    Example
    -------
    INFO handler:
        INFO
        WARNING
        ERROR
        CRITICAL

    DEBUG records are ignored.
    """

    def __init__(self, minimum_level: int) -> None:
        super().__init__()
        self._minimum_level = minimum_level

    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno >= self._minimum_level


class MaximumLevelFilter(logging.Filter):
    """
    Allows records whose level is less than or equal to
    the configured maximum level.

    Useful when different handlers should receive different
    ranges of log levels.
    """

    def __init__(self, maximum_level: int) -> None:
        super().__init__()
        self._maximum_level = maximum_level

    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno <= self._maximum_level


class LevelRangeFilter(logging.Filter):
    """
    Allows only records within a specific inclusive range.

    Example
    -------
    INFO -> ERROR

    INFO
    WARNING
    ERROR

    DEBUG and CRITICAL are ignored.
    """

    def __init__(
        self,
        minimum_level: int,
        maximum_level: int,
    ) -> None:

        super().__init__()

        self._minimum_level = minimum_level
        self._maximum_level = maximum_level

    def filter(self, record: logging.LogRecord) -> bool:

        return (
            self._minimum_level
            <= record.levelno
            <= self._maximum_level
        )


class ExactLevelFilter(logging.Filter):
    """
    Allows only one specific logging level.

    Example
    -------
    Only WARNING messages.
    """

    def __init__(self, level: int) -> None:
        super().__init__()
        self._level = level

    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno == self._level


class ExcludeModulesFilter(logging.Filter):
    """
    Prevent logs from specific modules from being emitted.

    Example
    -------
    Ignore noisy third-party libraries.

    ExcludeModulesFilter(
        "urllib3",
        "openpyxl"
    )
    """

    def __init__(self, *modules: str) -> None:
        super().__init__()
        self._modules = tuple(modules)

    def filter(self, record: logging.LogRecord) -> bool:

        return not record.name.startswith(self._modules)


class IncludeModulesFilter(logging.Filter):
    """
    Allow logs only from selected modules.

    Example
    -------
    IncludeModulesFilter(
        "production_output_report.mail",
        "production_output_report.application",
    )
    """

    def __init__(self, *modules: str) -> None:
        super().__init__()
        self._modules = tuple(modules)

    def filter(self, record: logging.LogRecord) -> bool:

        return record.name.startswith(self._modules)


class SensitiveDataFilter(logging.Filter):
    """
    Removes sensitive values from log messages.

    This filter protects against accidentally logging secrets
    such as access tokens, passwords or API keys.

    It sanitizes only the message contained in the LogRecord.
    """

    DEFAULT_REPLACEMENTS = (
        "access_token",
        "refresh_token",
        "client_secret",
        "password",
        "authorization",
        "bearer",
        "api_key",
    )

    def __init__(
        self,
        keywords: Iterable[str] | None = None,
    ) -> None:

        super().__init__()

        self._keywords = tuple(
            k.lower()
            for k in (
                keywords
                if keywords is not None
                else self.DEFAULT_REPLACEMENTS
            )
        )

    def filter(self, record: logging.LogRecord) -> bool:

        message = record.getMessage()

        lower_message = message.lower()

        for keyword in self._keywords:

            if keyword in lower_message:

                record.msg = (
                    "[REDACTED] Sensitive information "
                    "was removed from this log entry."
                )

                record.args = ()

                break

        return True