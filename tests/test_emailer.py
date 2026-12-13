import pytest

from sales_email_agent import emailer
from sales_email_agent.config import Settings
from sales_email_agent.emailer import EmailConfigError, send_email

LIVE = Settings(
    smtp_server="smtp.example.com",
    email_address="me@example.com",
    email_app_password="pw",
    recipient="prospect@example.com",
    dry_run=False,
)


def test_dry_run_never_touches_smtp(monkeypatch, capsys):
    def boom(*a, **k):
        raise AssertionError("SMTP must not be used in dry-run mode")

    monkeypatch.setattr(emailer.smtplib, "SMTP", boom)
    result = send_email("Hi", "plain body", "<p>html</p>", Settings(dry_run=True))
    assert "not sent" in result
    assert "plain body" in capsys.readouterr().out


def test_live_send_without_config_raises():
    with pytest.raises(EmailConfigError):
        send_email("Hi", "t", "<p>h</p>", Settings(dry_run=False))


def test_live_send_uses_smtp(monkeypatch):
    sent = {}

    class FakeSMTP:
        def __init__(self, server, port, timeout=None):
            sent["server"], sent["port"] = server, port

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def starttls(self):
            sent["tls"] = True

        def login(self, user, password):
            sent["login"] = (user, password)

        def send_message(self, msg):
            sent["to"], sent["subject"] = msg["To"], msg["Subject"]

    monkeypatch.setattr(emailer.smtplib, "SMTP", FakeSMTP)
    send_email("Subject line", "text", "<p>html</p>", LIVE)

    assert sent["tls"] is True
    assert sent["login"] == ("me@example.com", "pw")
    assert sent["to"] == "prospect@example.com"
    assert sent["subject"] == "Subject line"
