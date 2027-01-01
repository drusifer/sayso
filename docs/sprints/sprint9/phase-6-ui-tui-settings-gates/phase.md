# Phase 6: Gates for Settings, QML & TUI Surfaces

**Goal**: Independently verify, security-review, and architecture-review `phase-5-ui-tui-settings` before entering Sprint 9 closeout.

## Acceptance criteria

- Trin updates `docs/sprints/UAT_PLAN_SPRINT9.md` (Phase 5 slice) and verifies Settings engine switching preserves `stt.env` and legacy key, Save failure leaves files untouched, closing Settings does not abort download, Main/Settings/TUI calm uncached prompts + `[d]` + Settings note, draft-only `outputCard`/`output-box` visibility, stale `"missing or damaged"` error cleared on re-download ready, `Text.PlainText` & `rich.text.Text` against HTML/Rich-markup dictated strings, `private=True` blanks `PresentationState.draft`, and 5-min limit visible in `status_text` (`STORY-SAYSO-36`, `37`, `38`, `39`).
- Switch completes Step 5a `*sec review` on the `phase-5-ui-tui-settings` diff with `bobp make security-scan`, `SAST:` line, and `security gate (phase 5)` verdict.
- Morpheus completes `*lead review` confirming DRY single projection, copy alignment with `ARCH_SPRINT9.md` & Smith carry-forwards, and no extra timers or UI forks.

## Constraints

- Reviewer is always a distinct persona from Neo; offscreen Qt/TUI tests only.
- Two failed fix rounds trigger Oracle consultation and user escalation (Anti-Loop).

## Dependencies

- `phase-5-ui-tui-settings` (`S9-5.1`, `S9-5.2`) completed.
