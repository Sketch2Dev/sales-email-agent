from sales_email_agent.config import Settings
from sales_email_agent.team import WRITER_PERSONAS, build_sales_manager, build_sender, build_writers

SETTINGS = Settings()


def test_one_writer_per_persona():
    writers = build_writers(SETTINGS)
    assert set(writers) == set(WRITER_PERSONAS)


def test_manager_has_distinct_writer_tools_plus_send_tool():
    tools = build_sales_manager(SETTINGS).tools
    names = [t.name for t in tools]
    assert len(names) == len(set(names)), "every tool must have a unique name"
    assert len(tools) == len(WRITER_PERSONAS) + 1
    assert "send_email_tool" in names


def test_sender_is_forced_to_call_its_tool():
    sender = build_sender(SETTINGS)
    assert sender.model_settings.tool_choice == "required"
