# Sprint 9: Local TinyASR CPU Dictation

- **Goal**: Let users without a Kyutai server dictate English locally on CPU with explicit, SHA-256-verified, offline-reused TinyASR models (~33.8 MiB). Keep Remote Kyutai, credentials, Cleanup/`prompt`/`fix`, password privacy, desktop QML, and `sayso tui` intact with zero silent fallback.
- **Tier**: Tier 1 (Major) — raises Python floor `>=3.12`, adds prebuilt native wheel `tinyasr>=0.3,<0.4`, adds explicit HTTPS model downloads, and adds 16 kHz local streaming.
- **Branch**: `main` (per `docs/SDLC.md`; commit, push, install, and release require explicit owner authorization).

## Rules binding every task

- **Sources**: [USER_STORIES_SPRINT9.md](../../../docs/sprints/USER_STORIES_SPRINT9.md), [ARCH_SPRINT9.md](../../../docs/sprints/ARCH_SPRINT9.md), [DECISIONS.md](../../../docs/DECISIONS.md) (`ADR-0026`..`0029`), [Security Gate 2b](../../switch/reviews/sprint9.md) (`SEC-020`..`023`), and [SDLC.md](../../../docs/SDLC.md).
- **Stage 0 & Planning Gates passed**: `docs/SDLC.md` present; Smith Gate 1 (`OUT=S TEST=S FAIL=S SCOPE=S SIZE=A DESIGN=A`) and Gate 2 (`ARCH: S/S/S/S/S/S`, `DECISION: S/S/S/S`) approved; Switch Gate 2b cleared (`No blocking findings`, 4 tracked conditions).
- **Prior board archive**: Previous root `task.md` preserved byte-identically in `docs/sprints/TASK_SPRINT8.md` (Sprint 8 / Windows readiness items remain historical/open there until scheduled).
- **Hard boundaries**: Do not edit OS text-entry or hotkey edge modules (`ibus_engine.py`, `field_replace.py`, `win/text_entry.py`, `win/replacer.py`, `linux/host.py`, `win/host.py`, `portal_shortcut.py`, `win_hotkey.py`). Do not bundle model weights in git or wheel. Do not add `tinylid` or silent Local↔Remote fallback.
- **Verification honesty**: Automated tests use fakes/synthetic 16 kHz audio with zero live network, mic, or LLM calls. Report untried native Windows criteria as `"built, not verified on Windows"`.
- **Commands & edits**: Use `bobp make <target>` (targeted `test-q` during iteration, `lint`, `security-scan`, `setup`, `package`). Never commit/push/install/release unasked. Post `--cmd "phase <N>"` markers at phase entry.
- **Carried security notes**: `SEC-007` (unlocked deps/`pip-audit`), `SEC-008` (hold-to-talk), `SEC-011` (Linux `fix` acceptance, expires 2027-03-09, untouched), and `SEC-014` (Windows UIA password silence extending to `draft` on Windows). Pre-existing gitleaks/SAST hook gaps remain noted outside Sprint 9 scope unless the owner asks to expand.
