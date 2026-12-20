# COMPARE-1 architecture review — 2026-12-18

**Source architecture verdict: APPROVE after timing correction (23:31). Final verification
gate remains HELD.** Trin identifies one approval-held fixture verification;
Switch clears changed-code security with that limitation. This review neither authorizes
nor reruns the fixture. No builds or native/provider actions performed.

## Current source finding

**Resolved:** primary completion now captured immediately after return and at entry to both
exception arms, before formatting; logger uses captured elapsed. Inspected the new regression
that advances a fake clock during error formatting and expects one-second duration/timestamp2,
not the later nine-second clock. Neo records RED8-vs1 then GREEN1pass0.09s and lint23:31:03.
Comparison now reuses model_race.LIMIT. No remaining source architecture findings.

**LOOP_IMPL source assessment:** TFIRST=S, MODUL=S, BUDGET=S; verification/regression remain
provisional solely for the named approval-paused fixture. This source approval does not
authorize rerunning it, imply final QA clearance, or claim all tests pass. No builds repeated.

Historical finding:

`CleanupMode._launch.work` captures primary completion after its exception handler formats
CleanupError with str(exc). That can inflate failed-primary timings. Capture immediately
after return and in each exception arm before formatting, matching Race/Comparison workers
and the approved measurement baseline. Neo/conductor notified. This is distinct from the
previously held fixture and must not be used to bypass its authorization gate.

## Architecture assessment

One explicit per-invocation Run flows through Comparison's report to ModelChoice/groups/Race;
leaf provider contracts remain unchanged. No context-local or model-global observer was added.
Late metadata belongs to its closed run and cannot affect a newer generation. Existing sync
handles First deadlines and private invalidation before the empty-result early return.
Ranking uses raw probability and worker completion; duplicate output is judged once while
one producer wins. Local append-only metadata is content-free by explicit schema, with bounded
records and owner-managed history. Filesystem checks remain in system.paths. No new UI,
platform feature branch, model request or general analytics framework was introduced.

Test Pyramid evidence reuses existing Best/shared lifecycle tests plus targeted Run/History
and filesystem seam checks. Neo records15pass1skip2subtests and103affectedpass excluding the
held fixture; overlapping counts are not summed. Lint23:28:32 recorded. No final all-tests-pass
claim or unconditional release/acceptance verdict is appropriate while verification is held.

Earlier maintainability observation is resolved: Comparison now reuses model_race.LIMIT.
No broader refactor needed. Conductor may report source completion separately from the
outstanding owner-authorized fixture verification.
