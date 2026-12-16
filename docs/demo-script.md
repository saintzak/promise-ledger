# Demo Script (Target Runtime: 2m 45s)

Keep the terminal font large (16pt+), clear the screen before recording, and run against the synthetic 4-week corpus (`examples/corpus/`).

## Focal Moment 1: Grounded Extraction & Deterministic Board (0:00 – 0:55)

1. Show `examples/corpus/week-03.md` and `week-04.md` side by side (`release-lead` moves `c-01` to `2026-12-18` in W50; `backend-lead` cites stale `2026-12-11` in W51).
2. Run:
   ```bash
   python -m promise_ledger ingest examples/corpus --preset gemini --yes
   python -m promise_ledger board --as-of 2026-12-16
   ```
3. Point out the 4 flags (`CONFLICT`, `OVERDUE`, `MOVED`, `SILENT`), highlighting `[CONFLICT] c-01` with **both verbatim quotes** and SHA-256 note prefixes.

## Focal Moment 2: Approval-Gated Dangerous Tool (0:55 – 1:40)

1. Run nudge with deny (default) and show `outbox/` remains empty:
   ```bash
   python -m promise_ledger nudge c-01 --as-of 2026-12-16 --preset gemini
   ```
2. Run nudge with `--allow` and show `outbox/c-01.md` written strictly inside `outbox/`:
   ```bash
   python -m promise_ledger nudge c-01 --as-of 2026-12-16 --preset gemini --allow
   ```

## Focal Moment 3: Handover Absorbs Real Upstream FK Crash + Attribution (1:40 – 2:45)

1. Run cross-runtime handover:
   ```bash
   python -m promise_ledger handover --preset gemini
   ```
2. Highlight the JSON output:
   - `"upstream_import_succeeded": false`
   - `"upstream_error": "IntegrityError: FOREIGN KEY constraint failed"`
   - `"rebuilt_from_ledger": true`
   - `"target_active_count": 5`
3. Run three-layer attribution and pytest summary:
   ```bash
   python -m promise_ledger attribute --preset gemini
   pytest -q
   ```
4. Close on the 3 strict `xfail` regression tests and the two verified fix patches under `docs/findings/patches/`.
