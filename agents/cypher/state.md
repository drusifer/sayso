# Cypher state

## Context

- 2026-12-10 Sprint 6 (Windows support, Qt): stories written, `docs/sprints/USER_STORIES_SPRINT6.md` (STORY-SAYSO-19 to 26), Tier 1. Order: Windows typing/hold-key trial first, then dictate, hold, password boxes, Settings, window fixes, install; Linux unchanged at every phase.
- Assumptions (reversible, user did not answer): Qt window on Windows only; user can try builds on Windows (unverified); "needs work" = Smith's prototype findings; Windows v1 is dictation only (my scoping call); macOS out; key not Win+Z, fixed after trial; closing quits.
- Every AC is tagged [Here] / [Windows] / [Both]. Untried [Windows] criteria mean "built, not verified on Windows".
- Open questions for the user: Windows machine, version and how a build reaches it (no commit/push without their say); whether Cleanup/prompt/fix are needed on Windows and which model.
- Sprint 5 (`fix`) closed source-complete 2026-12-09; backlog `docs/sprints/BACKLOG_SPRINT5.md`.

## Current Task

**Status:** 2026-12-10 `*pm update sprint-6`: Smith Gate 1 REJECT fixes 1-5 and the cheap optional notes applied to `USER_STORIES_SPRINT6.md`; awaiting Smith re-review. Nothing committed; PRD not yet updated.

## Next Steps

1. Smith re-reviews Gate 1.
2. Switch confirms at the design gate: untypable words stay in Output text unless the box is KNOWN to be a password box (20.9 / 22.3).
3. Apply the user's answers to the three open questions (Cleanup in scope would add a story).
4. Add `REQ-WIN-1` to `docs/PRD.md` after Gate 1; `REQ-FIX-1` is also still missing (B57).

*Last updated: 2026-12-10*
