from __future__ import annotations

import logging
import mimetypes
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from app.utils.config import get_settings
from app.utils.helpers import format_local_timestamp

logger = logging.getLogger(__name__)


class EmailAlertService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._host = self.settings.smtp_host
        self._port = self.settings.smtp_port
        self._user = self.settings.smtp_user
        self._password = self.settings.smtp_password
        self._use_tls = self.settings.smtp_use_tls
        self._use_ssl = self.settings.smtp_use_ssl
        self._sender = self.settings.email_sender
        self._recipients = [
            address.strip()
            for address in self.settings.email_recipients.split(',')
            if address.strip()
        ]

    @property
    def enabled(self) -> bool:
        return bool(self._host and self._port and self._sender and self._recipients)

    def send_fall_alert(self, confidence: float, screenshot_path: Path | None = None) -> bool:
        timestamp = format_local_timestamp(datetime.now().astimezone())
        subject = f"{self.settings.email_subject_prefix} (Confidence: {confidence:.2f})"
        body = (
            f"{self.settings.alert_message_prefix}\n"
            f"Time: {timestamp}\n"
            f"Confidence: {confidence:.2f}\n"
        )

        message = EmailMessage()
        message['Subject'] = subject
        message['From'] = self._sender
        message['To'] = ', '.join(self._recipients)
        message.set_content(body)

        if screenshot_path and screenshot_path.exists():
            self._attach_screenshot(message, screenshot_path)

        return self._send_message(message)

    def send_test_alert(self) -> bool:
        subject = f"{self.settings.email_subject_prefix} (Test)"
        message = EmailMessage()
        message['Subject'] = subject
        message['From'] = self._sender
        message['To'] = ', '.join(self._recipients)
        message.set_content('System Test Alert: Email integration is active.')
        return self._send_message(message)

    def _attach_screenshot(self, message: EmailMessage, image_path: Path) -> None:
        mime_type, _ = mimetypes.guess_type(image_path.name)
        maintype, subtype = ('application', 'octet-stream')
        if mime_type:
            parts = mime_type.split('/', 1)
            if len(parts) == 2:
                maintype, subtype = parts

        try:
            with image_path.open('rb') as image_file:
                message.add_attachment(
                    image_file.read(),
                    maintype=maintype,
                    subtype=subtype,
                    filename=image_path.name,
                )
        except OSError as exc:
            logger.exception('Failed to attach screenshot: %s', exc)

    def _send_message(self, message: EmailMessage) -> bool:
        if not self.enabled:
            logger.warning('Email settings missing. Skipping email alert.')
            return False

        try:
            if self._use_ssl:
                with smtplib.SMTP_SSL(self._host, self._port, timeout=15) as server:
                    self._login_if_needed(server)
                    server.send_message(message)
            else:
                with smtplib.SMTP(self._host, self._port, timeout=15) as server:
                    if self._use_tls:
                        server.starttls()
                    self._login_if_needed(server)
                    server.send_message(message)
            return True
        except (smtplib.SMTPException, OSError) as exc:
            logger.exception('Failed to send email alert: %s', exc)
            return False

    def _login_if_needed(self, server: smtplib.SMTP) -> None:
        if self._user:
            server.login(self._user, self._password)
