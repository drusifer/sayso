# Phase 7: Closeout Checks (SDLC, Docs & Acceptance)

**Goal**: Verify SDLC/package/security conformance, groom user/sprint docs and ADRs, and execute Smith's end-to-end UX acceptance review before sprint launch.

## Acceptance criteria

- Tank confirms `pyproject.toml`, `docs/SDLC.md`, imports, `bobp make package` (zero model weights), clean-copy setup/targeted tests/lint, and `bobp make security-scan` conform (`S9-C.1`).
- Oracle updates `docs/USER_GUIDE.md` (Local TinyASR, Settings switch, TUI `[d]`, 5-minute limit, offline reuse), fixes `ARCH_SPRINT9.md:7` (`ADR-0021`–`ADR-0025` → `ADR-0026`–`ADR-0029`) and stale `USER_STORIES_SPRINT9.md:6` status line, updates `ADR-0026..0029` statuses, records lessons, and passes SDLC rubric + mirror checks (`S9-C.2`).
- Smith reviews Trin's `UAT_PLAN_SPRINT9.md` evidence and performs UX acceptance against `STORY-SAYSO-35..39`, honestly marking untried `[Linux]` / `[Windows]` live items as pending owner verification (`S9-C.3`).

## Constraints

- No live mic, real LLM, install, commit, push, or release without explicit owner request (`docs/SDLC.md`).
- Pre-existing gitleaks/`security-scan-sast`/`pip-audit` gaps stay explicitly listed rather than silently claimed fixed.

## Dependencies

- `phase-6-ui-tui-settings-gates` (`S9-6.1`–`S9-6.3`) passed; Mouse posts `--cmd "phase close"` before entry.
