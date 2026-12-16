# Project Status

- **Project:** Promise Ledger (`promise-ledger`)
- **Version:** `0.1.0`
- **Status:** Working offline MVP + full test suite + verified upstream fix patches; ready for live provider run & demo video capture
- **Target Runtime:** `openminion==0.1.27` on Python 3.11+ (verified on Python 3.14.7, Windows 10 Pro 10.0.19045)

## Completed
- Deterministic core pipeline (`notes`, `grounding`, `reconcile`, `store`, `board`, `report`) with zero OpenMinion coupling.
- OpenMinion 0.1 integration (`presets`, `runtime`, `tools`, `extract`, `nudge`, `ask`, `memory_mirror`, `attribution`).
- 4-week synthetic corpus exercising `CONFLICT`, `OVERDUE`, `MOVED`, and `SILENT` flags plus B-F2 `"not found"` text.
- Offline test suite (`pytest -q`: 24 passed, 4 strict `xfail` encoding all 4 novel upstream bugs; `ruff check`: 0 errors).
- Four novel upstream bug reports verified on `openminion==0.1.27` and `dev` HEAD `9240d6d`, plus two tested minimal fix patches.

## Pending Before Final Submission
- Execute one live provider run (`gemini` / `groq` / `cerebras` free tier) to capture live `examples/runs/<preset>/` outputs and record the 3-minute demo video.
- File approved upstream issues/PRs on `openminion/openminion` and open the PR on `cortensor/community-projects`.
