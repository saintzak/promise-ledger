"""Streaming Q&A over the ledger via APIRuntime.submit_turn."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from promise_ledger.models import Commitment
from promise_ledger.runtime import ALLOWED_APPROVAL_TOOLS, RuntimeBundle, make_session_id


@dataclass
class StreamResult:
    """Collected output of a streaming APIRuntime.submit_turn call."""

    session_id: str
    final_text: str
    status_events: list[str] = field(default_factory=list)
    approvals_seen: int = 0


def _chunk_field(chunk: Any, key: str) -> Any:
    data = getattr(chunk, "data", None)
    if isinstance(data, dict) and key in data:
        return data[key]
    return getattr(chunk, key, None)


def _format_ledger_context(commitments: dict[str, Commitment] | None) -> str:
    if not commitments:
        return ""
    lines = ["Authoritative SQLite ledger state (use only these facts):"]
    for cid, comp in sorted(commitments.items()):
        due_s = comp.due.isoformat() if comp.due else "none"
        lines.append(
            f"- {cid} | {comp.subject} | owner={comp.owner_role} | "
            f"status={comp.status} | due={due_s}"
        )
    return "\n".join(lines) + "\n\n"


def ask_streaming(
    bundle: RuntimeBundle,
    question: str,
    *,
    commitments: dict[str, Commitment] | None = None,
    ledger_name: str = "default",
    on_status: Callable[[str], None] | None = None,
    allow_write_nudge: bool = False,
) -> StreamResult:
    """Submit a ledger-grounded question via APIRuntime.submit_turn and stream TurnChunks."""
    session_id = make_session_id(ledger_name, "ask", question)
    prompt = _format_ledger_context(commitments) + f"Question: {question}"
    handle = bundle.runtime.submit_turn(
        payload={
            "message": prompt,
            "agent": "ledger",
            "session_id": session_id,
            "timeout_seconds": bundle.timeout_seconds,
        }
    )

    status_events: list[str] = []
    final_parts: list[str] = []
    approvals_seen = 0

    for chunk in handle.stream(timeout_s=bundle.timeout_seconds):
        kind = str(getattr(chunk, "kind", "") or getattr(chunk, "type", ""))
        if kind == "status":
            key = str(_chunk_field(chunk, "status_key") or "")
            detail = str(_chunk_field(chunk, "detail_text") or _chunk_field(chunk, "text") or "")
            msg = f"{key}: {detail}".strip(": ")
            if msg:
                status_events.append(msg)
                if on_status is not None:
                    on_status(msg)
        elif kind == "approval":
            approvals_seen += 1
            tool_name = str(_chunk_field(chunk, "tool_name") or "")
            approval_id = str(_chunk_field(chunk, "approval_id") or "")
            decision = (
                "allow_once"
                if allow_write_nudge and tool_name in ALLOWED_APPROVAL_TOOLS
                else "deny"
            )
            if approval_id:
                handle.resolve_approval(approval_id=approval_id, decision=decision)
        elif kind in {"final_text", "text", "delta"}:
            text = str(_chunk_field(chunk, "text") or _chunk_field(chunk, "content") or "")
            if text:
                final_parts.append(text)

    return StreamResult(
        session_id=session_id,
        final_text="".join(final_parts).strip(),
        status_events=status_events,
        approvals_seen=approvals_seen,
    )
