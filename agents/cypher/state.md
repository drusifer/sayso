# Cypher state

## Context

- **Repository state at `/pack` (2027-01-01):** clean working tree (`git status --short` empty); `HEAD` is `23b0c4c` (`origin/main` — `docs: groom 1.0.0 architecture, user guide, README, SDLC, and lessons`); SaySo `v1.0.0` released/published and tagged at `c86181c` (previous tag `v0.9.0` at `993dc78`, last release supporting Python 3.11).
- **Sprint 9 completed (Local TinyASR standalone CPU STT, Tier 1):**
  - Stories authored & Gate 1 revised: `docs/sprints/USER_STORIES_SPRINT9.md` (`STORY-SAYSO-35`..`39`, Revision 1 approved by Smith after tightening explicit **Download models (~34 MiB)** / **Cancel** trigger, binary **Output text** draft visibility, local model-loading status, and Hold-to-talk stop at 5-min limit).
  - Retro & launch completed: posted Cypher retro, `*pm review sprint9` (`LAUNCH-READY`, source/non-live), `*pm launch sprint9` (`S9-C.5`), and handed off to Oracle `S9-C.6`.
  - Release evidence at `S9-C.5`: Tank `S9-C.1` PASS (`1215 passed, 5 skipped` + fix `65 passed, 1 skipped` + `2 passed`, lint `10.00/10`, Bandit 0, wheel `852562` B / `122` entries / 0 weights/binaries, gitleaks 419 commits / 0 leaks, clean setup x2), Trin `39/39` UAT, Oracle `S9-C.2` (`S`), Smith `S9-C.3` `APPROVE`, Switch `SEC-021`/`022`/`023`/`025` Fixed and `SEC-020` code verified (`SEC-024`/`007`/`014` Low/Med residuals).
  - Python floor: `>=3.12` (3.11 users remain on `v0.9.0` / `993dc78`). No `CHANGELOG.md` in repo at closeout.
- **Key carry-overs (`docs/sprints/BACKLOG_SPRINT9.md`):**
  - Pending owner verification: `[Linux]` native live download/cancel, 16 kHz mic, IBus commit, 5-min limit with Hold held, 420px long `outputDraft` wrap, TUI uncached `Space`; `[Windows]` (`win_amd64` / Python 3.14 `tinyasr==0.3.0` + `av==19.1.0`, download/cancel, CPU dictation, draft display, `SEC-014`).
  - Security residuals: `SEC-007` (lockfile/`pip-audit`), `SEC-024` (`av==19.1.0` ~112 MB unused FFmpeg libs eagerly loaded on first Local dictation), `SEC-014` (Windows UIA password silence), `SEC-011` (Linux `fix` acceptance expires 2027-03-09).
  - Product/doc backlog: add `REQ-LOCAL-ASR-1` (plus historical `REQ-WIN-1` / `REQ-FIX-1`) to `docs/PRD.md`; owner 2026-12-30 feature ideas (customizable slash codewords with prompt templates, per-text-box dictation history for cleanup); optional multi-language (`tinylid`) / cache-clear UI if requested.
- **Older historical drafts:** `docs/sprints/COMPARE_1.md` and `docs/sprints/USER_STORIES_SPRINT6.md` remain superseded as active tasks.

## Current Task

**Status:** Completed (Sprint 9 closed, `v1.0.0` released at `c86181c`, groomed docs pushed at `23b0c4c`). Idle pending owner direction for next sprint/feature.

### Progress
- [x] Authored Sprint 9 user stories (`STORY-SAYSO-35`..`39`) in `docs/sprints/USER_STORIES_SPRINT9.md`
- [x] Applied Revision 1 blocking fixes & polish after Smith Gate 1 reject
- [x] Posted Sprint 9 retrospective line (`*sprint retro`)
- [x] Executed `S9-C.5` (`*pm review sprint9` + `*pm launch sprint9` + handoff to `@Oracle *ora report S9-C.6`)
- [x] Packed state before `/clear` (no builds, tests, code edits, or commits run during pack)

## Next Steps

1. On `/unpack`, read the tail of `agents/CHAT.md` and check `git log -n 3 --oneline` to confirm nothing new landed past `23b0c4c` (`v1.0.0` at `c86181c`).
2. Read `docs/sprints/BACKLOG_SPRINT9.md` and `docs/PRD.md` only when assigned Sprint 10 scoping or a `*pm` command.
3. Wait for explicit owner direction before starting Sprint 10 stories (`*pm story sprint10`), prioritizing `BACKLOG_SPRINT9.md`, syncing `REQ-LOCAL-ASR-1` / `REQ-WIN-1` / `REQ-FIX-1` into `docs/PRD.md`, or recording owner `[Linux]` / `[Windows]` verification feedback.

*Last updated: 2027-01-01*
