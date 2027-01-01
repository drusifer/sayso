# Phase 8: Closeout Retro, Launch & Report

**Goal**: Capture the Sprint 9 retrospective and velocity tally, issue Cypher's launch decision based on evidenced scope, and generate the post-launch chat report.

## Acceptance criteria

- Mouse records Sprint 9 velocity (L1–L4), retro highlights, and backlog follow-ups (`SEC-007`, `SEC-014`, gitleaks/`security-scan-sast`/`pip-audit` gaps, Windows `win_amd64` / live owner checks, archived `TASK_SPRINT8.md` items) in `agents/mouse/sprint_log.md` (`S9-C.4`).
- Cypher posts the launch verdict citing evidenced `[Here]` vs pending `[Linux]`/`[Windows]` checks; commit, push, version, tag, install, and release remain separate owner decisions (`S9-C.5`).
- Oracle runs `bobp chat-report --moniker SPRINT_9 --summary "..."` after launch (`S9-C.6`).

## Constraints

- Do not tag, release, commit, push, or install without explicit owner request (`docs/SDLC.md`).
- Sprint folder archive move (`docs/sprints/sprint9/`, `task.md` `"sprint": null`) runs only after `S9-C.5`/`S9-C.6` complete.

## Dependencies

- `phase-7-closeout-checks` (`S9-C.1`–`S9-C.3`) passed.
