# Cypher state

## Context

- 2026-12-18 COMPARE-1 product draft: `docs/sprints/COMPARE_1.md`. Equal full-precision Jev probabilities use actual completion order; rounded equality does not count. Scores absent when no judge runs; metadata collection must not add judge/provider requests. Older Windows scope below is historical and superseded by current task.md parity decisions.

- 2026-12-10 Sprint 6 (Windows support, Qt): stories written, `docs/sprints/USER_STORIES_SPRINT6.md` (STORY-SAYSO-19 to 26), Tier 1. Order: Windows typing/hold-key trial first, then dictate, hold, password boxes, Settings, window fixes, install; Linux unchanged at every phase.
- Assumptions (reversible, user did not answer): Qt window on Windows only; user can try builds on Windows (unverified); "needs work" = Smith's prototype findings; Windows v1 is dictation only (my scoping call); macOS out; key not Win+Z, fixed after trial; closing quits.
- Every AC is tagged [Here] / [Windows] / [Both]. Untried [Windows] criteria mean "built, not verified on Windows".
- Open questions for the user: Windows machine, version and how a build reaches it (no commit/push without their say); whether Cleanup/prompt/fix are needed on Windows and which model.
- Sprint 5 (`fix`) closed source-complete 2026-12-09; backlog `docs/sprints/BACKLOG_SPRINT5.md`.

## Current Task

**Status:** 2026-12-18 COMPARE-1 product portion 100% drafted; combined design and independent review pending. No implementation, builds, tests, or runtime actions performed.

## Next Steps

1. Read current COMPARE-1 in task.md and `docs/sprints/COMPARE_1.md` on resume.
2. Morpheus appends bounded design; conductor routes Smith review and Mouse board synchronization before implementation.
3. Apply product review deltas only if returned. The older sprint steps below are historical, not an active assignment.

1. Smith re-reviews Gate 1.
2. Switch confirms at the design gate: untypable words stay in Output text unless the box is KNOWN to be a password box (20.9 / 22.3).
3. Apply the user's answers to the three open questions (Cleanup in scope would add a story).
4. Add `REQ-WIN-1` to `docs/PRD.md` after Gate 1; `REQ-FIX-1` is also still missing (B57).

*Last updated: 2026-12-10*
