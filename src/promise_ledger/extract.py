"""Extraction workflow using OpenMinion Agent(output_type=Changeset)."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from openminion import AgentOutputValidationError, ProviderError, TurnTimeoutError

from promise_ledger.models import Changeset, Note
from promise_ledger.runtime import (
    RuntimeBundle,
    guarded_approval_callback,
    make_session_id,
)
from promise_ledger.tools import ToolContext, build_read_tools

_EXTRACT_INSTRUCTIONS = """You extract structured commitment operations from a single meeting note.
Return a Changeset matching the schema:
- op: one of "new", "move", "done", "drop", "restate"
- commitment_ref: existing commitment_id for move/done/drop/restate (call open_commitments first)
- subject: concise commitment title (<= 120 chars)
- owner_role: role handle only (e.g. release-lead, backend-lead), never a personal name
- due: ISO date YYYY-MM-DD or null
- source_quote: exact verbatim substring copied from the note text proving the op and date
Never invent dates or quotes not present in the note."""

_MAX_RATE_LIMIT_ATTEMPTS = 3


@dataclass
class ExtractionResult:
    """Outcome of extracting a single note through OpenMinion."""

    note_id: str
    changeset: Changeset | None
    status: str
    error: str | None = None
    metadata: dict[str, Any] | None = None


def _is_rate_limit_error(exc: Exception) -> bool:
    code = str(getattr(exc, "code", "") or "").upper()
    if code == "RATE_LIMITED":
        return True
    status_code = getattr(exc, "status_code", None)
    return status_code == 429


def extract_note(
    bundle: RuntimeBundle,
    note: Note,
    ctx: ToolContext,
    *,
    ledger_name: str = "default",
) -> ExtractionResult:
    """Run one isolated OpenMinion Agent turn to extract a Changeset for a note."""
    read_tools = build_read_tools(ctx)
    prompt = (
        f"Extract all commitment operations from note {note.note_id} "
        f"(meeting_date={note.meeting_date.isoformat()}).\n\n"
        f"NOTE TEXT:\n{note.text}"
    )

    last_err: str | None = None
    for attempt in range(1, _MAX_RATE_LIMIT_ATTEMPTS + 1):
        session_id = make_session_id(
            ledger_name,
            "extract",
            f"{note.sha256}:a{attempt}",
        )
        agent = bundle.build_agent(
            instructions=_EXTRACT_INSTRUCTIONS,
            session_id=session_id,
            tools=read_tools,
            output_type=Changeset,
        )
        try:
            res = agent.run(
                prompt,
                session_id=session_id,
                timeout_seconds=bundle.timeout_seconds,
                approval_callback=guarded_approval_callback(allow_write_nudge=False),
            )
            output = res.output
            if isinstance(output, Changeset):
                return ExtractionResult(
                    note_id=note.note_id,
                    changeset=output,
                    status="ok",
                    metadata=dict(res.metadata or {}),
                )
            return ExtractionResult(
                note_id=note.note_id,
                changeset=None,
                status="needs_human",
                error=f"Unexpected output type: {type(output).__name__}",
                metadata=dict(res.metadata or {}),
            )
        except AgentOutputValidationError as exc:
            last_err = f"AgentOutputValidationError: {exc}"
            if attempt < 2:
                continue
            return ExtractionResult(
                note_id=note.note_id,
                changeset=None,
                status="needs_human",
                error=last_err,
            )
        except TurnTimeoutError as exc:
            return ExtractionResult(
                note_id=note.note_id,
                changeset=None,
                status="needs_retry",
                error=f"TurnTimeoutError: {exc}",
            )
        except ProviderError as exc:
            last_err = f"ProviderError: {exc}"
            if _is_rate_limit_error(exc) and attempt < _MAX_RATE_LIMIT_ATTEMPTS:
                time.sleep(2.0 ** (attempt - 1))
                continue
            return ExtractionResult(
                note_id=note.note_id,
                changeset=None,
                status="needs_retry",
                error=last_err,
            )

    return ExtractionResult(
        note_id=note.note_id,
        changeset=None,
        status="needs_retry",
        error=last_err or "extraction_failed",
    )
