"""
Custom email logging handler.

Unlike Python's built-in SMTPHandler, this implementation is designed
for production applications and supports future enhancements such as

- HTML emails
- Rich tracebacks
- Attachments
- Rate limiting
- Multiple recipients
- Custom templates
"""

from __future__ import annotations

import logging
import smtplib
import ssl
import traceback
from datetime import datetime
from email.message import EmailMessage
from typing import Iterable


class EmailHandler(logging.Handler):
    """
    Sends CRITICAL log records via email.
    """

    def __init__(
        self,
        *,
        smtp_server: str,
        smtp_port: int,
        username: str,
        password: str,
        sender: str,
        recipients: Iterable[str],
        subject_prefix: str = "[Production Output Report]",
        use_tls: bool = True,
    ) -> None:

        super().__init__(level=logging.CRITICAL)

        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password

        self.sender = sender
        self.recipients = list(recipients)

        self.subject_prefix = subject_prefix

        self.use_tls = use_tls

    def emit(
        self,
        record: logging.LogRecord,
    ) -> None:

        try:

            email = self._build_email(record)

            self._send(email)

        except Exception:

            self.handleError(record)

    def _build_email(
        self,
        record: logging.LogRecord,
    ) -> EmailMessage:

        message = EmailMessage()

        message["From"] = self.sender

        message["To"] = ", ".join(self.recipients)

        message["Subject"] = (
            f"{self.subject_prefix} "
            f"{record.levelname}"
        )

        body = self._build_body(record)

        message.set_content(body)

        return message

    def _build_body(
        self,
        record: logging.LogRecord,
    ) -> str:

        lines = [

            "Production Output Report",

            "",

            f"Time: {datetime.now():%Y-%m-%d %H:%M:%S}",

            f"Level: {record.levelname}",

            f"Logger: {record.name}",

            f"Module: {record.module}",

            f"Function: {record.funcName}",

            f"Line: {record.lineno}",

            "",

            "Message:",

            record.getMessage(),

            "",
        ]

        if record.exc_info:

            lines.extend(

                [

                    "Traceback:",

                    "",

                    "".join(
                        traceback.format_exception(
                            *record.exc_info
                        )
                    ),
                ]
            )

        return "\n".join(lines)

    def _send(
        self,
        message: EmailMessage,
    ) -> None:

        context = ssl.create_default_context()

        if self.use_tls:

            with smtplib.SMTP(
                self.smtp_server,
                self.smtp_port,
            ) as smtp:

                smtp.starttls(context=context)

                smtp.login(
                    self.username,
                    self.password,
                )

                smtp.send_message(message)

        else:

            with smtplib.SMTP_SSL(
                self.smtp_server,
                self.smtp_port,
                context=context,
            ) as smtp:

                smtp.login(
                    self.username,
                    self.password,
                )

                smtp.send_message(message)