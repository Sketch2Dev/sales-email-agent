"""Plain SMTP sending, kept free of any agent code so it is easy to test."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage

from .config import Settings


class EmailConfigError(RuntimeError):
    """Raised when a live send is requested but SMTP settings are incomplete."""


def send_email(subject: str, text_body: str, html_body: str, settings: Settings) -> str:
    """Send a multipart (plain text + HTML) email, or only print it in dry-run mode."""
    if settings.dry_run:
        print("\n--- DRY RUN: email NOT sent ---")
        print(f"To:      {settings.to_address or '(no recipient configured)'}")
        print(f"Subject: {subject}\n")
        print(text_body)
        print("--- end of dry run ---\n")
        return "Dry run: email was not sent."

    if not settings.can_send:
        raise EmailConfigError(
            "Live sending needs EMAIL_SMTP_SERVER, EMAIL_ADDRESS and EMAIL_APP_PASSWORD "
            "(and a recipient). See .env.example."
        )

    msg = EmailMessage()
    msg["From"] = settings.email_address
    msg["To"] = settings.to_address
    msg["Subject"] = subject
    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")

    with smtplib.SMTP(settings.smtp_server, settings.smtp_port, timeout=30) as server:
        server.starttls()
        server.login(settings.email_address, settings.email_app_password)
        server.send_message(msg)

    return f"Email sent to {settings.to_address}."
