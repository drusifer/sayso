# Sprint 6 Linux parity — Smith planning review

2026-12-10. Reviewed `docs/sprints/ARCH_SPRINT6_PARITY.md` (Morpheus draft), current
`docs/USER_GUIDE.md`, and the existing main/app/window/talk-mode surfaces. This is
document review of the combined story and architecture, not build acceptance.
No application, microphone, desktop integration, or model was run.

**Verdict: APPROVE Gates 1 and 2 for planning. No blocking UX findings.**

| Rubric | Dimension | Result and evidence |
|---|---|---|
| STORIES | OUT | PASS: owner can resume the same Linux workflows and later take the shared app to Windows (section 1). |
| STORIES | TEST | PASS: P1–P34 identify observable outcomes and distinguish synthetic from owner desktop checks. Baseline wording is pinned to current guide/code. |
| STORIES | FAIL | PASS: missing server/key, disconnected capture, refused portal, private fields, failed cleanup and uncertain fix retain explicit recovery (P3–P7, P11, P18, P21, P25). |
| STORIES | SCOPE | PASS: Windows/macOS execution and new features are excluded; visible command and size changes are disclosed. |
| STORIES | SIZE | PASS: large umbrella story is bounded by separately checkable phases and explicit dependencies in section 8; owner checks remain open until evidenced. |
| STORIES | DESIGN | PASS: parity criteria describe recognizable behavior; Qt and shared modules reflect the owner's chosen direction; package details stay in design sections. |
| ARCH | BOUND | PASS: core, neutral services, widgets and three OS ports have explicit responsibilities. |
| ARCH | FLOW | PASS: dictation, callback/thread ownership, capture and command flows are traceable (5.3–5.7). |
| ARCH | FAIL | PASS: section 6 defines service failures; existing recovery strings and safeguards remain part of acceptance. |
| ARCH | USER | PASS: keyboard/screen-reader criteria, preserved settings, explicit fallback and reversible migration are covered (P28–P34, 5.6, phases 6–7). |
| ARCH | DECS | PASS: neutral package choices and limited OS departures are justified; duplicates have removal points rather than becoming permanent second implementations. |
| ARCH | FEAS | PASS for planning: dependencies and mechanisms are assigned to Tank Phase 0; technical unknowns and owner checks are named, not represented as verified. |

## Carry-forward checks, not planning blockers

1. **Help users recover — command interface (5.7).** Before Phase 2 acceptance,
   specify/test `sayso --help`, invalid-verb exit, launch failure, occupied/stale socket,
   and bounded response timeout. A verb accepted by a socket is not proof that the
   microphone started. Retain the current missing-key and missing-server feedback
   when the initial toggle starts without a window. Owner: Neo/Trin.
2. **Error prevention — preview and upgrade (5.6, P33).** `preview` intentionally
   quits the installed app. Explain this before an owner runs it, and make clear that
   both versions share settings. Before Phase 6 acceptance, document exact return-to-
   0.7.0 steps that restore toggle shortcut, hold autostart, and the old service without
   deleting configuration; do not claim rollback works from the plan alone. Owner: Tank.
3. **Visibility and accessibility — P30/P31.** Carry the prototype's keyboard focus-ring,
   field-label, and Settings Enter/Escape findings into Phase 5 verification. Verify
   meaningful status is not conveyed by color alone. Screen-reader, real theme,
   Wayland clipboard and raise behavior remain owner checks. Owner: Neo/Trin/Smith.
4. **Consistency — audio and notifications (P15–P18).** Check default microphone
   switching during a dictation, not just the displayed name. Test notification
   replace/withdraw and error recovery against P18 before declaring parity. The design
   already records these as unknown; synthetic success does not close desktop checks.

Only Phase 6 owner adoption followed by Phase 7 removal satisfies the full story.
Keep Windows planning parked and do not start the old task.md Phase 2a.
