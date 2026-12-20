# WIN-7 independent QA — 2026-12-18

## WIN-FIX-2 initial QA — 22:55

**Final correction review PASS22:57.** Inspected all three assertion corrections: expired words retained but neither typed nor landed; explicit known-password state clears transcript/session and forbids model work; refused insertion retains ordinary Output. Neo's affected8pass0.46s22:56:25 and lintPASS22:56:32 resolve the findings with production unchanged. Prior87pass1skip evidence remains applicable; no rerun by QA. Source acceptance only; owner desktop retry and security/architecture reviews remain separate.

BLOCKED pending affected-test reconciliation. Independent retention/shared password feedback matches updated task acceptance by inspection; old unknown-withholding policy is superseded. Neo87pass1skip/lint evidence omitted two affected modules. Justified narrow run `bobp make test-q ARGS="tests/test_win_flows.py tests/test_cleanup_ports.py"`:3failed5passed0.55s. Expired-word flow still expects empty Output, conflicting with independent retention; two cleanup_ports tests still encode privacy through deliveryFalse rather than explicit password state. Neo notified to update existing contracts, preserving password no-retention/no-model assertions. No runtime defect inferred merely from these outdated assertions. No duplicate policy suites or full rerun requested.

## WIN-FIX-1 bounded recheck — 22:45

**PASS for source correction, native self-focus acceptance pending.** Reviewed task acceptance, Neo diagnosis/implementation report, Morpheus edge design, `system/qt_focus.py`, Windows metadata/delivery and focused tests. Reused Neo's85 affected tests, final27 adapter/Qt metadata tests and lint PASS22:44:27; no unchanged rerun.

One real offscreen Qt fixture proves Output/Main public classification, stable identity, external-window distinction, Settings unknown, and serverKey private even revealed. Narrow adapter contracts prove local public metadata bypasses UIA, transcript permission without SendInput or landed text, noneditable/failed-input fallback, changed-target rejection, and explained private/unknown withholding. Existing shared transcript/privacy tests provide core policy coverage. No new shared platform branches or duplicate user flow introduced. Source evidence does not establish the suspected COM timeout's measured root cause or substitute for owner self-focus retry. Switch/Morpheus final review remains separate.

## Verdict

**Correction recheck: PASS for automated Windows source acceptance (2026-12-18 22:27).** Original failure evidence below is preserved. Independent diff inspection confirms all eight findings addressed without broad skips or weakened fit assertions. Neo's targeted correction evidence: the 11 previously failing modules plus Windows adapter checks **109 passed, 12 skipped, 7 subtests in 3.84s**; full geometry module **9 passed in 13.75s**; subsequent changed adapter/flow/named-pipe checks **26 passed, 1 skipped in 1.25s**; final TalkMode/adapter subset **17 passed, 1 skipped in 0.98s**. Lint passed22:26:13 before the final two neutral TalkMode error strings. These counts overlap and must not be summed. Individual correction logs were overwritten by the normal wrapper; evidence is Neo's recorded tool results/state/chat, not an independently rerun suite. No redundant test execution at recheck.

The shared IPC tests now use Qt named channels on both platforms; only Unix inode contracts skip. Server fixture cleanup protects failing assertions. Windows owner-probe and isolated paths contracts cover native edges. POSIX mode assertions are conditional while shared file behavior remains tested. Parser stress retains its cases behind a portable subprocess deadline. Geometry uses measured title width to reduce excess header spacing, preserving the strict fit assertion and accepted controls. Shared privacy tests are reused; added Windows tests cover live metadata and queue timestamp preservation. This follows the requested Test Pyramid rather than duplicating shared policy in new UI suites.

**Limits:** No final all-green full-suite run claimed; the one full run plus corrected affected modules is the evidence. Native mic/STT/model/target-app usability, Linux execution, and Windows ACL security are not certified by this QA result. Switch's SEC-016 final disposition and Morpheus's architecture gate remain theirs; QA inspected the new private-buffer clearing/bound and arrival-timestamp regression but does not replace those reviews.

BLOCKED. One justified full Windows integration run: `bobp make test`, **633 passed, 27 failed, 21 skipped, 2 teardown errors in 44.00s**. Evidence preserved in `build/win7-full-suite.out`. No repeated baseline. Neo's prior targeted results and lint pass are separate evidence. No real provider/microphone/input/network actions performed.

## Findings requiring resolution

1. `tests/test_cleanup_ports.py`: two old expectations conflict with new uniform lifecycle/privacy clearing. Negative keep now clears earlier public text immediately; disabled cleanup now also obtains a passage token. Update assertions to approved semantics, preserving no-retention/model assertions.
2. `test_import_boundaries` reads Python with Windows default encoding; UnicodeDecodeError before boundary audit. Specify UTF-8 and then evaluate actual import violations (not a skip).
3. `test_instance.py`: real roundtrip reached expected response, then filesystem `endpoint.stat()` fails because Windows uses named pipes. Failure bypasses server close and causes two locked-tempfile teardown errors. Always close in finally; condition Unix-only file assertions. Several shared Qt tests connect to filesystem endpoint rather than production channel name; fix fixtures to use platform channel and keep protocol assertions active on Windows. Tests directly requiring `socket.AF_UNIX` must be explicitly POSIX-only or supplemented by narrow named-pipe contracts, never skip whole module. `test_instance_owner` likewise directly requires AF_UNIX.
4. `test_model_names`, `test_settings`, `test_settings_draft`: mode0600 assertions fail on Windows (reported0666). Condition POSIX mode assertions only, retain shared content/edit/privacy behavior. Windows file protection remains security-review concern, not proven by chmod.
5. `test_parity_imports` explicitly imports Linux startup/gi on Windows. Make only Linux startup assertion platform-specific, retain shared Qt/import boundary proof.
6. `test_paths`: Linux XDG/home/runtime/getuid expectations run on Windows. Scope these individual Linux contracts explicitly; retain/add narrow Windows paths contract using isolated LOCALAPPDATA/temp environment. Do not change production to imitate Linux paths.
7. **Potential real UI defect:** `test_qt_preferences_geometry::test_preferences_text_and_dropdown_fit[1000-18-740]` fails `metrics.horizontalAdvance(name) <= label.width()` in subprocess. Diagnose and fix actual Windows font/geometry behavior; do not skip or weaken fit assertion.
8. `test_voice_command::test_parse_command_linear_time_on_50k_char_non_triggers` uses unavailable SIGALRM. Keep shared parser stress requirement with portable subprocess deadline rather than skipping Windows.

## Coverage and isolation

Shared privacy policy already exercised in cleanup_mode/presentation/Qt suites. Narrow Windows metadata-refresh regression was added, avoiding policy duplication. Windows native-job structure/order/failure checks plus harmless Python parent/descendant containment provide appropriate edge/integration layers. Full run passed Windows adapter/flows/process groups. New conftest provider barrier rejects actual executable launches except Python or synthetic tmp scripts, preserving native containment path for real synthetic children. Tests use offscreen Qt and isolated server/model/rule configuration.

## Next gate

Route fixes under WIN-7/WIN-5/6. Run only changed/failing modules after corrections; another full sweep needs integration changes or unresolved concern. Final source/QA/security/native acceptance remain separate. STT network-exposure defects must route to pi-patch; none tested here.
