"""The agents: three writer personas, a picker/sender, and a sales manager."""

from __future__ import annotations

from agents import Agent, ModelSettings, function_tool

from .config import Settings
from .emailer import send_email

# One writer per persona. Each is the same job with a different voice.
WRITER_PERSONAS: dict[str, str] = {
    "professional": "a professional sales agent who writes polished, credible emails",
    "humorous": "a humorous sales agent who uses light, friendly wit",
    "executive": "an executive sales agent who writes short, direct, high-impact emails",
}

SENDER_INSTRUCTIONS = """
You pick the best cold sales email from the given options.
Imagine you are the customer and pick the one you are most likely to respond to.
Then use your tool to send that email, and only that one.
"""

MANAGER_INSTRUCTIONS = """
You are a Sales Manager at {company}. Your goal is to find the single best cold sales
email using the writer tools, and send it.

Follow these steps:
1. Generate drafts: use each of the three writer tools once to get three different drafts.
   Just instruct each to write a sales email; no further detail is needed.
   Do not continue until all three drafts are ready.
2. Evaluate and select: review the drafts and choose the single most effective email.
3. Send: use the send tool to send the best email (and only the best email). Send exactly one.
"""

WRITER_TOOL_DESCRIPTION = (
    "Write a sales email. In the input, just instruct it to write a sales email."
)


def make_send_email_tool(settings: Settings):
    """Wrap ``send_email`` as an agent tool bound to the given settings."""

    @function_tool
    def send_email_tool(subject: str, text_body: str, html_body: str) -> str:
        """Send the chosen sales email.

        Args:
            subject: The subject line of the email.
            text_body: The email body in plain text.
            html_body: The email body as HTML.
        """
        return send_email(subject, text_body, html_body, settings)

    return send_email_tool


def build_writers(settings: Settings) -> dict[str, Agent]:
    """Create one writer agent per persona, keyed by persona name."""
    return {
        name: Agent(
            name=f"{name.capitalize()} Sales Agent",
            instructions=(
                f"You are {description} working for {settings.company_name}. "
                "You write persuasive cold sales emails."
            ),
            model=settings.model,
        )
        for name, description in WRITER_PERSONAS.items()
    }


def build_sender(settings: Settings) -> Agent:
    """Agent that chooses the best draft and must call the send tool."""
    return Agent(
        name="Sales Email Sender",
        instructions=SENDER_INSTRUCTIONS,
        model=settings.model,
        tools=[make_send_email_tool(settings)],
        # Without this the model may answer in text and skip the tool call.
        model_settings=ModelSettings(tool_choice="required"),
    )


def build_sales_manager(settings: Settings) -> Agent:
    """Manager agent that uses each writer as a tool, then sends the winner."""
    writer_tools = [
        agent.as_tool(
            tool_name=f"sales_email_writer_{name}",
            tool_description=WRITER_TOOL_DESCRIPTION,
        )
        for name, agent in build_writers(settings).items()
    ]
    return Agent(
        name="Sales Manager",
        instructions=MANAGER_INSTRUCTIONS.format(company=settings.company_name),
        model=settings.model,
        tools=[*writer_tools, make_send_email_tool(settings)],
    )
