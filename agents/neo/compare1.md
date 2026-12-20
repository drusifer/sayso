# COMPARE-1 implementation checkpoint

Owner-approved held fixture rerun2026-12-19 11:18:48: exact node
`tests/test_cleanup_mode.py::test_prompt_mode_passes_identical_input_text_and_mode_to_comparison_and_choose`
passed1test0.13s via `bobp make test-q`. No source changes or unrelated suites repeated.
The previous anti-loop verification hold is cleared; final board/QA closure follows.

Final timing correction23:31: CleanupMode primary captures completed before any
exception formatting on every branch; logging uses that same duration. Synthetic
slow-error formatter regression failed8s vs expected1s, then passed after correction.
Focused1pass0.09s; lintPASS23:31:03. Comparison deadline now uses existing LIMIT.
Held fixture remains unrun; source stable for final architecture recheck.

Final independent verification23:28: real CleanupMode pending private/shutdown checks
now pass. RED caught missing privacy invalidation before an empty result queue;
sync now closes active comparison as private before processing/deadlines. First's
pending slow result deadline now tested through actual Comparison and CleanupMode.sync.
History15pass1POSIXskip2subtests; affected Best/First/Comparison/CleanupMode103pass,
held fixture explicitly deselected by full node ID. LintPASS23:28:32. All independent
requested corrections complete; only held fixture and independent persona gates remain.
An earlier shell selector quoting attempt ran no tests; corrected with --deselect.

Review correction23:27: strict persistence schema/value allowlist now rejects unknown
content fields, nonregistered model aliases, invalid enums, nonfinite numbers and
inconsistent singleton selection. UTC started_at added independently of monotonic
timing. Ordinary worker completion captured before exception formatting.
First pending/deadline and sink-failure visible-result integration added: history14pass,
1POSIXskip23:27:29; production lintPASS23:27:13. Real CleanupMode private/shutdown
metadata integration remains a narrow verification gap; held fixture not rerun.

Initial implementation connects one `comparison_history.Run` per enabled start to
ordinary workers and primary orchestration. `ModelChoice` forwards measurement only
to `ModelGroup`; provider adapters retain their existing signature. Race reports
metadata captured before logging; Best resolves scores from local invocation entries,
without consulting its text-keyed display cache. First keeps collecting worker metadata.
CleanupMode sync closes deadlines before its empty-queue return. Clear paths distinguish
superseded/private/shutdown; cancellation and terminal freeze reject late callbacks.

Best selects exactly one producer by score then completion then configured position;
duplicate answers retain shared scores. Unjudged single answers pick the earliest
producer and retain null scores. Invalid distributions fail without fabricated scores.

History appends bounded JSONL records at the platform log location; no rotation/deletion.
The filesystem edge rejects unsafe directories, nonregular/multiply-linked files,
reparse attributes, POSIX non0600 files, and mismatched checked/opened identities.
Exclusive creation and append/nonblocking/nofollow flags are used where available.
Windows ACL assurance remains host-managed. Failures disable recording with a bounded
message, without logging record or exception text.

Evidence: Best tests31pass; subsequent Best+history40pass1POSIXskip; final history
suite11pass1POSIXskip23:24:59; lintPASS23:25:15. Later invalid-distribution container
guard and lifecycle terminal refinements await final targeted validation.

The integration run had108pass1skip and one fixture failure. Oracle found that the
fixture configured measure=None then replaced the mock, losing it. Root corrected
the fixture to MagicMock(measure=None). Per root's anti-loop instruction, its third
run is held pending user permission. No native provider/mic/app actions occurred.

Not gate-ready until the held affected validation is authorized and completes.
Independent reviewers should inspect metadata outcome classification, callback failure
containment, schema/model inventory bounds, safe-file races and First deadline behavior.
