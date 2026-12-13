from sales_email_agent.config import Settings


def test_dry_run_is_on_by_default(monkeypatch):
    monkeypatch.delenv("DRY_RUN", raising=False)
    assert Settings.from_env().dry_run is True


def test_dry_run_can_be_disabled(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "false")
    assert Settings.from_env().dry_run is False


def test_recipient_falls_back_to_sender():
    s = Settings(email_address="me@example.com")
    assert s.to_address == "me@example.com"
    assert Settings(email_address="me@example.com", recipient="x@y.com").to_address == "x@y.com"


def test_can_send_requires_all_smtp_settings():
    assert not Settings(email_address="me@example.com").can_send
    full = Settings(
        smtp_server="smtp.example.com", email_address="me@example.com", email_app_password="pw"
    )
    assert full.can_send
