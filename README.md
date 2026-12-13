# Sales Email Agent

![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

A multi-agent system built with the **OpenAI Agents SDK**. Several writer agents draft cold sales
emails in different voices, one agent picks the email a customer is most likely to answer, and the
winner is sent over SMTP.

The project implements the same task in **two orchestration styles**, so you can compare them:

| Mode | Who decides the steps? | Best for |
| --- | --- | --- |
| `pipeline` | **Your code** runs the writers in parallel, then hands the drafts to a sender agent | Predictable, cheaper, easy to debug |
| `manager` | **An LLM** (the Sales Manager) decides how to call the writer tools and when to send | Flexible, but less predictable |

<!--
Add a short demo GIF here once you have recorded one:
![Demo](docs/demo.gif)
-->

## How it works

```mermaid
flowchart LR
    subgraph Pipeline["pipeline mode (code-orchestrated)"]
        direction LR
        R[Request] --> W1[Professional writer]
        R --> W2[Humorous writer]
        R --> W3[Executive writer]
        W1 --> S[Sender agent<br/>picks the best draft]
        W2 --> S
        W3 --> S
        S -->|send_email_tool| E[(SMTP)]
    end
```

```mermaid
flowchart LR
    subgraph Manager["manager mode (LLM-orchestrated)"]
        direction LR
        M[Sales Manager agent] -->|tool call| T1[writer: professional]
        M -->|tool call| T2[writer: humorous]
        M -->|tool call| T3[writer: executive]
        M -->|send_email_tool| E[(SMTP)]
    end
```

## Quick start

**Requirements:** Python 3.10+ and an [OpenAI API key](https://platform.openai.com/api-keys).

```bash
git clone https://github.com/<Sketch2Dev>/sales-email-agent.git
cd sales-email-agent

# with uv (recommended)
uv sync
# or with pip
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .

cp .env.example .env     # then edit .env and add your OPENAI_API_KEY
```

Run it. **By default nothing is sent**: the chosen email is printed to your terminal (dry run).

```bash
sales-email-agent                                   # pipeline mode, dry run
sales-email-agent --mode manager                    # let an LLM manager orchestrate
sales-email-agent --product "an AI claims tracker"  # tell the writers what to sell
```

Dry-run output looks like this (the email text itself will vary on every run):

```text
--- DRY RUN: email NOT sent ---
To:      prospect@example.com
Subject: <subject chosen by the agent>

<plain-text body of the winning email>
--- end of dry run ---
```

### Sending a real email

1. In `.env`, set `EMAIL_SMTP_SERVER`, `EMAIL_ADDRESS`, `EMAIL_APP_PASSWORD` (for Gmail, create an
   [App Password](https://myaccount.google.com/apppasswords)) and optionally `EMAIL_RECIPIENT`.
2. Run with the explicit flag:

```bash
sales-email-agent --live --recipient someone@example.com
```

If `EMAIL_RECIPIENT` is empty, the email is sent to `EMAIL_ADDRESS` (yourself), which is the safe way to test.

## Configuration

All settings are environment variables (see [`.env.example`](.env.example)).

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | *(required)* | OpenAI credentials |
| `MODEL_NAME` | `gpt-5.4-mini` | Model used by every agent |
| `DRY_RUN` | `true` | When `true`, emails are printed, never sent |
| `EMAIL_SMTP_SERVER` / `EMAIL_SMTP_PORT` | `-` / `587` | SMTP server (STARTTLS) |
| `EMAIL_ADDRESS` / `EMAIL_APP_PASSWORD` | `-` | SMTP login and sender |
| `EMAIL_RECIPIENT` | sender | Who receives the email |
| `COMPANY_NAME` | `ComplAI` | Company the agents write for |

## Project structure

```text
src/sales_email_agent/
├── config.py      # Settings loaded from environment (dry-run on by default)
├── emailer.py     # SMTP sending, no agent code, fully unit-tested
├── team.py        # Writer personas, sender agent, sales manager agent
├── workflows.py   # run_pipeline (code-orchestrated) and run_manager (LLM-orchestrated)
└── cli.py         # Command-line interface
tests/             # pytest suite (no network or API key needed)
```

## Design decisions

- **Dry run by default.** An agent that sends email should never do so by accident. Sending requires
  the explicit `--live` flag.
- **`tool_choice="required"` on the sender.** Without it, the model sometimes answers in text and
  skips the send tool, so the email is never sent.
- **Parallel writers.** The three drafts are independent, so they run concurrently with `asyncio.gather`.
- **Email logic is separate from agent logic.** `emailer.py` has no SDK dependency, so it is easy to test
  with a mocked SMTP server.

## Limitations

- Drafts are evaluated by an LLM's judgment only. There is no real feedback on which email converts.
- The email goes to one recipient per run, and there is no human approval step before a live send.
- Cold-email regulations (for example CAN-SPAM and GDPR) apply to real outreach. Make sure you have
  a lawful basis before emailing real prospects.

## Roadmap

- [ ] Human approval step before sending
- [ ] Guardrails on draft content (for example, flag spammy or misleading claims)
- [ ] Mail-merge from a CSV of prospects
- [ ] Simple web UI (Gradio)

## Development

```bash
pip install -e ".[dev]"
ruff check .
pytest
```

## License

[MIT](LICENSE) © Asanka Dissanayaka
