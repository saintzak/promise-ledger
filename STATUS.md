# Project Status

- **Project:** Promise Ledger (`promise-ledger`)
- **Version:** `0.1.0`
- **Status:** Working offline & live Gemini-verified MVP + upstream fix patches verified on `openminion` `dev`; ready for 2m45s demo video recording and public submission approval
- **Target Runtime:** `openminion==0.1.27` on Python 3.11+ (verified on Python 3.14.7, Windows 10 Pro `10.0.19045`)

## Completed
- Deterministic core pipeline (`notes`, `grounding`, `reconcile`, `store`, `board`, `report`) with zero OpenMinion coupling.
- OpenMinion 0.1 integration (`presets`, `runtime`, `tools`, `extract`, `nudge`, `ask`, `memory_mirror`, `attribution`).
- 4-week synthetic corpus exercising `CONFLICT`, `OVERDUE`, `MOVED`, and `SILENT` flags plus B-F2 `"not found"` text.
- Verified end-to-end live run on `gemini` (`gemini-3.5-flash-lite`) saved under `examples/runs/gemini/`.
- Offline test suite (`pytest -q`: `24 passed, 4 xfailed` encoding all 4 novel upstream bugs; `ruff check`: `0` errors).
- Five upstream findings (`4` novel bugs + `1` diagnostic note for `#1148`) verified on `openminion==0.1.27` and `dev` HEAD `9240d6d`, plus two hardened minimal fix patches passing `20/20` upstream focused tests.

## Pending Before Final Submission
- Record the 2m45s live demo video per `docs/demo-script.md` and upload Public to YouTube.
- Obtain user approval to file the upstream issues on `openminion/openminion` (opening fix PRs after maintainer acknowledgment), push `./repo/` to GitHub (`@saintzak`), open the PR on `cortensor/community-projects`, and submit on DoraHacks `#2418`.
