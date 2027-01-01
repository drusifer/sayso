# Cypher state

## Context

- 2026-12-31 Sprint 9 (Local TinyASR standalone CPU STT, Tier 1) — **LAUNCHED (source, non-live; `[Here]` verified)** under `S9-C.5`.
  - Stories delivered: `STORY-SAYSO-35`..`39` in `docs/sprints/USER_STORIES_SPRINT9.md` (Smith Gate 1 approved after Revision 1).
  - Closeout gates verified:
    - Tank `S9-C.1` PASS: initial full `test-q` caught `local_models.py:174` (`os.name == 'posix'`), fixed by Neo (`paths.check_private_file`); re-checks `2 passed` (`test_import_boundaries.py`), `65 passed, 1 skipped` (Neo targeted), prior `1215 passed, 5 skipped, 19 subtests`; `lint` `10.00/10`, Bandit 0; wheel `852562` B / `122` entries / 0 weights/binaries (SHA-256 `bfe8db75...`); gitleaks 419 commits / 0 leaks; clean-copy `setup` x2 idempotent + `test_speech_engine.py` `24 passed`.
    - Oracle `S9-C.2` PASS (`SDLC`, `DECISION` `ADR-0026..0029`, `GROOM` all `S`; `USER_GUIDE.md` updated; 2 lessons recorded).
    - Smith `S9-C.3` APPROVE (`rubric UAT: COVER=S STEPS=S FAIL=S DATA=S EVID=A`, 39/39 scenarios; both `LESSON`s `S/S/S/S/S`).
    - Switch security: `SEC-021`/`022`/`023`/`025` Fixed; `SEC-020` code verified (`SEC-007` lockfile/`pip-audit` residual Low); `SEC-024` Low (`av==19.1.0` ~111.9 MB unused FFmpeg libs eagerly loaded on first Local dictation); `SEC-014` Medium open (Windows UIA password silence).
    - Mouse `S9-C.4` retro & backlog complete (`agents/mouse/sprint_log.md`, `docs/sprints/BACKLOG_SPRINT9.md`); all 8 specialist retros posted.
  - Pending owner verification: `[Linux]` native live download/cancel, 16 kHz mic, IBus commit (no duplicate drafts), 5-min limit with Hold held, 420px long `outputDraft` wrap, TUI uncached `Space`; `[Windows]` **built, not verified on Windows** (`win_amd64`/Python 3.14 `tinyasr==0.3.0` + `av==19.1.0`, download/cancel, CPU dictation, draft display, `SEC-014`).
  - Release note: Python `>=3.12` required (raised from `>=3.11` for `tinyasr>=0.3,<0.4`); Python 3.11 users remain on `v0.9.0`.
  - No `CHANGELOG.md` in repo; no version bump, tag, commit, push, install, or release executed (`docs/SDLC.md`).
- 2026-12-18 COMPARE-1 product draft (`docs/sprints/COMPARE_1.md`): historical/superseded as active task.

## Current Task

**Status:** `S9-C.5` complete (100%). `*pm review sprint9` (`LAUNCH-READY`, source/non-live) and `*pm launch sprint9` posted to `agents/CHAT.md`; handed off to `@Oracle *ora report S9-C.6`.

## Next Steps

1. Oracle completes `S9-C.6` (`bobp chat-report --moniker SPRINT_9 ...`), then Mouse archives the Sprint 9 board.
2. Owner decides separately on commit/push/version bump/tag/install/release (noting Python `>=3.12` breaking floor for 3.11 users) and runs pending `[Linux]` / `[Windows]` live verification checks.
3. For Sprint 10 scoping, review `docs/sprints/BACKLOG_SPRINT9.md` (including `REQ-LOCAL-ASR-1` in `docs/PRD.md`, `SEC-007`/`SEC-024`/`SEC-014`, `README.md` blurb, and owner 2026-12-30 ideas: slash codewords, per-box dictation history).

*Last updated: 2026-12-31*
