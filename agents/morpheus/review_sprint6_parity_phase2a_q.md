# Phase 2a + Q architecture/DRY review

2026-12-10, Morpheus. **APPROVE** after Trin synthetic QA PASS and Switch's clear
final Phase 2a/Q snapshot. `rubric LOOP_IMPL: TFIRST=S VERIF=S MODUL=S REGRESS=S BUDGET=S`.

One main routes to Qt; one runtime composes the existing dictation/cleanup/model path with
neutral services. GTK shell/widgets/actions, legacy capture/sound/device-name subprocesses,
old-owner stop and Gio preview bridge are deleted. Startup's read-only bounded NameHasOwner
refusal is not a second instance implementation; race-free ownership and verbs remain Phase 2b.
No maintained fallback, adoption-dependent cleanup or compatibility shell is introduced.

Pure CaptureBuffer, CueQueue and safe notification-text rules sit below Qt device/player
bindings. PCM capacity/overflow alignment, stop/stall discard and worker/owner-thread separation
are explicit; active-dictation reconnect retains the existing five-second stream buffer.
Notifier serializes clear/send, generations, bounded kinds and timeout work once for all OSes;
the extracted `_deliver` keeps the loop readable (both B8). Runtime closes independent resources
and Qt rejects clipboard updates after close. No copied word handler or shared behavior found.

The deferred import placement is visible: runtime still composes Linux adapters from their
current locations; paths, injected cleanup seams and final Linux-only relocation remain in
their planned phases. This increment does not claim all final R1-R7 import constraints passed.

Trin's retirement map distinguishes obsolete GTK rendering assertions from retained core/native
privacy/choice/state/replacement/file contracts. Deleted GTK tests do not mean settings,
comparison/diff/recovery controls, full meter/theme/accessibility are done. Three precise V105
method annotations are temporary Phase 4 wiring debt, now recorded in the architecture:
CleanupMode.set_model, CleanupMode.choose, Comparison.set_model_on. No dummy callers or blanket
dead-code exclusion; public file/diff/meter APIs have explicit exports. Remove annotations when
real Qt controls use the methods. Phase 5 still must implement/test full settings transactions.

Evidence inspected without rerun: full 752 passed/1 skipped, 93%, before later small changes;
changed-error regression 15 passed; QA red PCM odd-burst alignment repro then fix/expanded
18 passed; final notifier extraction 7 passed and lint passed. Separate runs, no invented combined
full-suite total. Switch final scan 304 commits/no leaks; existing SEC-007 remains open.

O1/O2 hardware/desktop checks and full UI acceptance remain pending. Earlier Phase 1 possible
IBus helper impact remains unknown; final synthetic boundaries preserve native-process barriers.
No source/device/app/config/install action or test execution occurred during this review.

Next: Neo Phase 2b shared paths, private instance channel and command verbs under H1/H3/H6.
