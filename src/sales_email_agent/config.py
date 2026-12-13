"""Runtime configuration, read from environment variables (or a local ``.env`` file)."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

DEFAULT_MODEL = "gpt-5.4-mini"
DEFAULT_COMPANY = "ComplAI"


def _env_flag(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """All configuration for one run. Dry-run is ON unless explicitly disabled."""

    model: str = DEFAULT_MODEL
    company_name: str = DEFAULT_COMPANY
    smtp_server: str | None = None
    smtp_port: int = 587
    email_address: str | None = None
    email_app_password: str | None = None
    recipient: str | None = None
    dry_run: bool = True

    @property
    def to_address(self) -> str | None:
        """Where the email goes: ``EMAIL_RECIPIENT``, falling back to the sender."""
        return self.recipient or self.email_address

    @property
    def can_send(self) -> bool:
        """True when every SMTP setting needed for a live send is present."""
        return all(
            [self.smtp_server, self.email_address, self.email_app_password, self.to_address]
        )

    @classmethod
    def from_env(cls) -> Settings:
        load_dotenv()
        return cls(
            model=os.getenv("MODEL_NAME", DEFAULT_MODEL),
            company_name=os.getenv("COMPANY_NAME", DEFAULT_COMPANY),
            smtp_server=os.getenv("EMAIL_SMTP_SERVER"),
            smtp_port=int(os.getenv("EMAIL_SMTP_PORT", "587")),
            email_address=os.getenv("EMAIL_ADDRESS"),
            email_app_password=os.getenv("EMAIL_APP_PASSWORD"),
            recipient=os.getenv("EMAIL_RECIPIENT"),
            dry_run=_env_flag("DRY_RUN", True),
        )
