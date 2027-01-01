# Phase 4: Gates for TinyASR Runtime & Draft Privacy Seam

**Goal**: Independently verify, security-review, and architecture-review `phase-3-tinyasr-runtime` before starting `phase-5-ui-tui-settings`.

## Acceptance criteria

- Trin updates `docs/sprints/UAT_PLAN_SPRINT9.md` (Phase 3 slice) and verifies warm model reuse, same-size/same-mtime swap invalidation (`SEC-022`), `close()` during slow load (`SEC-023`), oversized/control-char `Partial`, Hold release during load, 5-min limit flush + Hold held + Cleanup + private wording, mid-phrase password draft suppression with empty `words` queue (`SEC-022`), late `set_draft` after `finish()`/`shutdown()`, exact `_KNOWN` notifications (no `"speech server"` fallthrough), zero network with Cleanup off, `prompt`/`fix` with Local TinyASR, and unchanged Remote Kyutai (`STORY-SAYSO-35`, `36`, `38`, `39`).
- Switch completes Step 5a `*sec review` on the `phase-3-tinyasr-runtime` diff with `bobp make security-scan`, `SAST:` line, and `security gate (phase 3)` verdict.
- Morpheus completes `*lead review` confirming `ADR-0027`/`ADR-0029`, no draft leaks, and untouched OS edge adapters.

## Constraints

- Reviewer is always a distinct persona from Neo.
- Two failed fix rounds trigger Oracle consultation and user escalation (Anti-Loop).

## Dependencies

- `phase-3-tinyasr-runtime` (`S9-3.1`, `S9-3.2`) completed.
