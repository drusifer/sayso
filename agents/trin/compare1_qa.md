# COMPARE-1 QA preparation

## Final gate — 2026-12-19 11:19

**QA PASS for COMPARE-1 source acceptance.** Owner approved the held retry; Neo ran only `tests/test_cleanup_mode.py::test_prompt_mode_passes_identical_input_text_and_mode_to_comparison_and_choose` through `bobp make test-q`:1passed0.13s at11:18:48. Report and CHAT evidence checked; no source changes or QA rerun. This clears the sole outstanding verification hold. Final primary completion-timestamp correction also has its focused regression1pass0.09s and lintPASS23:31:03 recorded in Neo report. Prior targeted evidence below remains applicable; overlapping counts are not summed. No native model execution or full-suite-all-green claim is made. Historical blocked notes below are superseded by this gate.

## Independent correction review — 23:29

All previously raised source/coverage findings are resolved by inspection. First deadline test now drives actual Comparison plus CleanupMode.sync; private/shutdown test drives actual shared lifecycle and caught/fixed privacy invalidation before an empty result queue. Sink-failure test preserves visible comparison results. Ordinary worker timestamps now precede exception formatting. Persisted records include UTC started_at while monotonic timing remains ranking authority; exact schema/alias/enum/finite-value validation rejects content-shaped additions.

Reused Neo evidence: metadata15passed1POSIXskip plus2subtests, affected103passed with the held fixture explicitly deselected, lintPASS23:28:32. Counts overlap; no QA reruns or native actions. No new blocking source defect identified.

**Final QA remains approval-blocked solely on the previously held fixture verification.** Root/Oracle correction is recorded, but it has not been verified under the required anti-loop permission. This is an outstanding test authorization/evidence gap, not a newly discovered product defect. Do not claim final all-tests pass or run it without owner approval.

2026-12-18. Read task/design, evolving source and tests. **No final gate and no tests run:** one repeated fixture check awaits explicit owner anti-loop approval per conductor.

Existing evidence covers exact full-precision ranking, earliest singleton producer including deduplicated answers, content exclusion, generation supersession/late freeze, history append preservation and safe-file failures. Reuse these lower-layer checks.

Sent Neo continuation bounded gaps: First early selection followed by slow-candidate settlement/deadline; private/shutdown lifecycle wiring through real CleanupMode; failing injected sink leaves comparison result/choice functional. Existing Run/History unit tests cover pieces but not those seams. Ordinary Comparison worker captures completion after exception formatting; Race captures immediately. Verify precise contract or align capture placement. These are review preparation findings, not a final failure verdict.

Final verification awaits stable source/evidence and release of held check. No duplicated task scope, full suite, providers or native actions.
