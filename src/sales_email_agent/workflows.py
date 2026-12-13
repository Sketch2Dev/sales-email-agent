"""The two orchestration styles: driven by code, or driven by an LLM manager."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from agents import Runner, trace

from .config import Settings
from .team import build_sales_manager, build_sender, build_writers

MANAGER_TASK = "Write and send the best cold sales email, following your instructions."


@dataclass
class PipelineResult:
    drafts: dict[str, str]
    outcome: str


async def run_pipeline(settings: Settings, request: str) -> PipelineResult:
    """Code-orchestrated: writers run in parallel, then one agent picks and sends."""
    writers = build_writers(settings)
    with trace("Pipeline: parallel writers -> sender"):
        results = await asyncio.gather(*(Runner.run(a, request) for a in writers.values()))
        drafts = {name: r.final_output for name, r in zip(writers, results, strict=True)}

        combined = "Cold sales emails:\n\n" + "\n\nEmail:\n\n".join(drafts.values())
        sent = await Runner.run(build_sender(settings), combined)
    return PipelineResult(drafts=drafts, outcome=str(sent.final_output))


async def run_manager(settings: Settings) -> str:
    """LLM-orchestrated: a sales manager decides how to use the writer tools."""
    with trace("Sales Manager"):
        result = await Runner.run(build_sales_manager(settings), MANAGER_TASK)
    return str(result.final_output)
