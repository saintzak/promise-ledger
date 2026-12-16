# What We Learned Building on OpenMinion 0.1

Six concrete, actionable findings for the OpenMinion and Cortensor engineering teams:

1. **Expose a minimal 4-method public Memory SDK surface.**
   In `openminion==0.1.27`, building a memory-dependent application required importing internal `openminion.modules.memory` symbols via `runtime.resolve_memory_assembly(agent_id).service`. A small public API on `APIRuntime` covering `write_record`, `supersede_by_contradiction`, `export_bundle_snapshot`, and `import_bundle_snapshot` (plus typed `list_active_records`) would remove the need to pin against internal modules.

2. **Make SQLite bundle import handle self-referential supersession cycles in two passes.**
   `memory_records` enforces foreign keys on both `supersedes_id` and `superseded_by_id`. Any bundle containing a superseded pair crashes `import_bundle_snapshot` with `sqlite3.IntegrityError: FOREIGN KEY constraint failed` in both `preserve` and `regenerate` ID modes. Inserting records with nulled links first and patching remapped links in a second pass fixes both modes cleanly (verified patch included in `docs/findings/patches/0001-memory-import-two-pass-supersession-links.patch`).

3. **Scope `setup --provider cortensor-portal` to `model_connections` instead of global `providers.openai`.**
   Overwriting `providers.openai` silently redirects sibling OpenAI agents in the same workspace to Cortensor Portal (`oss-20b` + `CORTENSOR_API_KEY`). Writing Portal settings exclusively under `model_connections[].provider_config_overrides` prevents cross-agent hijacking.

4. **Stop scanning valid assistant answer text in `_looks_like_offchain_result_pending`.**
   Once `_response_has_text_or_tool_calls(payload)` is `True`, scanning `json.dumps(payload)` for `"not found"` or `"s3"` triggers false-positive retry storms on ordinary answers (such as `"The draft runbook was not found in the shared folder"`). Short-circuiting to `False` when text/tool calls exist fixes the false positive (verified patch included in `docs/findings/patches/0002-cortensor-pending-check-skip-answer-text.patch`).

5. **Propagate provider `timeout_seconds` into SDK turn defaults and surface Portal incident state accurately.**
   SDK calls (`Agent.run` / `submit_turn`) default to `90.00s` (`runtime.chat_turn_timeout_seconds`), which prematurely kills slow Portal/Router turns (live public `/public/stats/summary` on `2026-12-16` showed `54.22%` 24h failures and `p95` pinned at the `420s` upstream timeout ceiling while `/health` still reported `"ok"`). Passing explicit `timeout_seconds` per preset and running extraction with `memory_enabled: false` (reserving `memory_enabled: true` for isolated per-row recall/attribution) also cuts token usage and prevents raw note text from auto-capturing into memory.

6. **Support prefix/category deny rules in `action_policy.rules` and suppress blocked tools from the system prompt.**
   Untrusted inputs (meeting notes) require least-privilege tool isolation. Currently `action_policy.rules` rejects glob patterns (`file.*`) and requires listing every exact canonical tool name, while the system prompt still lists built-in `enabled_tools` even when `Agent(tools=[...])` restricts the tool schema.
