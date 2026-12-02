import logging
import smtplib
from email.message import EmailMessage
from typing import Any, Dict

from backend.app.core.config import settings

logger = logging.getLogger("protogen.mailer")


class EmailService:
    """SMTP email dispatcher with graceful dev-mode logging fallback."""

    def send_email(self, to_email: str, subject: str, body_text: str) -> Dict[str, Any]:
        if not settings.SMTP_HOST:
            logger.info("SMTP_HOST not configured; skipping network send to %s (%s)", to_email, subject)
            return {"delivered": False, "mode": "log_only", "recipient": to_email}

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = settings.SMTP_FROM_EMAIL
        msg["To"] = to_email
        msg.set_content(body_text)

        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as smtp:
                if settings.SMTP_USE_TLS:
                    smtp.starttls()
                if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                    smtp.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                smtp.send_message(msg)
            return {"delivered": True, "mode": "smtp", "recipient": to_email}
        except Exception as exc:
            logger.warning("Failed to dispatch email to %s: %s", to_email, exc)
            return {"delivered": False, "mode": "smtp_error", "error": str(exc)}


email_service = EmailService()
