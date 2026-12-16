"""Approval-gated nudge drafting using @tool(dangerous=True) write_nudge."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from promise_ledger.models import BoardItem
from promise_ledger.runtime import (
    RuntimeBundle,
    guarded_approval_callback,
    make_session_id,
)
from promise_ledger.tools import ToolContext, build_nudge_tool, build_read_tools

_NUDGE_INSTRUCTIONS = """You draft a concise, neutral follow-up nudge for a flagged commitment.
Call write_nudge(commitment_id, text) with the commitment_id and a 2-4 line message
citing the exact evidence quotes. Do not invent facts or call any other mutating tool."""


@dataclass
class NudgeResult:
    """Outcome of an approval-gated nudge run."""

    commitment_id: str
    final_text: str
    approval_events: list[dict[str, Any]]
    outbox_files: list[str]


def draft_nudge(
    bundle: RuntimeBundle,
    item: BoardItem,
    ctx: ToolContext,
    *,
    allow: bool = False,
    prompt_fn: Callable[[str, dict[str, Any], str], bool] | None = None,
    ledger_name: str = "default",
) -> NudgeResult:
    """Run an OpenMinion Agent turn that proposes a dangerous write_nudge call."""
    audit_log: list[dict[str, Any]] = []
    tools = [*build_read_tools(ctx), build_nudge_tool(ctx)]
    session_id = make_session_id(
        ledger_name,
        "nudge",
        f"{item.commitment_id}:{item.flag}:{allow}",
    )
    agent = bundle.build_agent(
        instructions=_NUDGE_INSTRUCTIONS,
        session_id=session_id,
        tools=tools,
    )
    quotes = "\n".join(f'- [{ev.note_id}] "{ev.quote}"' for ev in item.evidence)
    prompt = (
        f"Draft and save a nudge for {item.commitment_id} ({item.flag}) "
        f"owned by {item.owner_role}.\n"
        f"Headline: {item.headline}\n"
        f"Evidence:\n{quotes}"
    )
    before_files = (
        {p.name for p in ctx.outbox_dir.glob("*.md")}
        if ctx.outbox_dir.is_dir()
        else set()
    )
    res = agent.run(
        prompt,
        session_id=session_id,
        timeout_seconds=bundle.timeout_seconds,
        approval_callback=guarded_approval_callback(
            allow_write_nudge=allow,
            audit_log=audit_log,
            prompt_fn=prompt_fn,
        ),
    )
    after_files = (
        {p.name for p in ctx.outbox_dir.glob("*.md")}
        if ctx.outbox_dir.is_dir()
        else set()
    )
    outbox_files = sorted(after_files - before_files)
    return NudgeResult(
        commitment_id=item.commitment_id,
        final_text=str(getattr(res, "text", "") or getattr(res, "output", "") or ""),
        approval_events=audit_log,
        outbox_files=outbox_files,
    )
