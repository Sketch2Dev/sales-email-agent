"""Command-line entry point: ``sales-email-agent`` or ``python -m sales_email_agent``."""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
from dataclasses import replace

from .config import Settings
from .workflows import run_manager, run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sales-email-agent",
        description="Draft cold sales emails with several agents, pick the best, and send it.",
    )
    parser.add_argument(
        "--mode",
        choices=["pipeline", "manager"],
        default="pipeline",
        help="pipeline: orchestrated by code (default). manager: orchestrated by an LLM.",
    )
    parser.add_argument("--product", help="What the emails should sell (optional).")
    parser.add_argument("--recipient", help="Override EMAIL_RECIPIENT for this run.")
    parser.add_argument(
        "--live",
        action="store_true",
        help="Actually send the email. Without this flag nothing is sent (dry run).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    settings = Settings.from_env()

    if args.live:
        settings = replace(settings, dry_run=False)
    if args.recipient:
        settings = replace(settings, recipient=args.recipient)

    if not os.getenv("OPENAI_API_KEY"):
        print(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and fill it in.",
            file=sys.stderr,
        )
        return 2

    mode = "DRY RUN (nothing will be sent)" if settings.dry_run else "LIVE (email will be sent)"
    print(f"Mode: {args.mode} | {mode}")

    request = "Write a cold sales email"
    if args.product:
        request += f" for {args.product}"
    request += "."

    if args.mode == "pipeline":
        result = asyncio.run(run_pipeline(settings, request))
        print(f"\nDrafts written by: {', '.join(result.drafts)}")
        print(f"\nResult: {result.outcome}")
    else:
        print(f"\nResult: {asyncio.run(run_manager(settings))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
