# Test pyramid audit — 2026-12-10

**Verdict: no evidence of an inverted test pyramid.** The ordinary suite has a broad base of isolated logic and component tests, a purposeful native/process integration layer, and a small real-widget layer. Its main weakness is collection and environment coupling, rather than excessive end-to-end coverage.

## Method and limits

Read-only source inventory of all 49 `tests/test_*.py` modules, with closer inspection of mixed GUI, native-entry, async stream and subprocess fixtures. AST inventory found 559 source test functions; parameterization expands them, so this is not the collected 769-case count and is not a runtime measurement. No suite rerun, live model, mic, desktop preview or native Windows operation was used. Classification below follows executed boundaries, not filenames or imports alone.

## Layers observed

| Layer | Actual dependency/behavior | Evidence and assessment |
|---|---|---|
| Isolated logic / small components | Pure transforms, matching, configuration in temporary files, fake models, explicit fake clock/job execution | `test_fix_match`, `test_box_memory`, `test_voice_command`, `test_text_diff`, `test_cleanup_mode`, `test_dictation`, model-choice and configuration tests. They cover stale/late results, privacy, state transitions and invalid input without real desktop/network/model use. Strong base; temp-file tests are small filesystem components rather than strictly pure functions. |
| Native adapter components | Real IBus/Gio/GLib types and production entry methods, with fake bus, field, stream/model and hand-driven timers | `test_ibus_engine`, `test_box_feed`, `test_field_replace`, `test_fix_uat`, `test_fix_bare_uat`, `test_actions`, `test_talk_mode`. The files called UAT are component integration, not full desktop E2E: they never type into an actual application. Valuable privacy/replacement contracts, but native imports make these less portable than core tests. |
| Process / transport integration | Real local sockets, threads and synthetic child processes; remote speech/model services remain fake | `test_stt_stream` has four helper tests and nine real local-stream tests using loopback WebSocket server plus paced fake-mic subprocess; cleanup/ACP/model adapter tests use synthetic children to verify limits, termination and protocol. These are justified external-boundary contracts, not an inverted E2E layer. Retain the real process checks for descendants, backpressure and cancellation. |
| Real widgets / app lifecycle | Toolkit rendering, window/layout, signal loops, action/clipboard bindings, private application IDs; dictation/services still fake | 33 source tests: `test_cleanup_window` 17, `TestAppLifecycle` 6, `TestSettingsWindow` 8, one styling test in `test_command_italics`, and one Qt smoke test. Roughly 6% of source definitions; other tests in those mixed modules are smaller components. These establish toolkit wiring, not actual microphone-to-editor E2E. |
| External / full desktop acceptance | Actual provider, real input method/target app, global key and real hardware | One default-skipped real-model probe (`SAYSO_LIVE_AGY=1`); owner checks O1–O6 remain separate. No default full hardware/desktop E2E automation found. The risk is missing real-platform acceptance, especially Windows, rather than too many such tests. |

The UI proportion supports the verdict, but the stronger evidence is that most behavioral scenarios use injected model/stream/field state and execute without a real desktop or service. Conversely, `test_fix_bare_uat` calls its fake field a “real box”; inspection shows it is a Python string plus simulated BackSpace, so it cannot be counted as real application evidence.

## Runtime and flakiness evidence

- Recent historical full runs recorded in CHAT: 700 passed/1 skipped in 16.39 s; later 763 passed/1 skipped in 17.68 s. These are prior runs, not timings from this audit; there is no preserved per-test duration profile to assign cost by layer.
- GTK scroll/layout tests depend on frame clocks/display availability; `docs/LESSONS.md` records locked-screen stalls and a private-display workaround. Current CHAT separately reports a cleanup-window scroll flake whose cause remains unknown, and Morpheus's 0/16 targeted failures do not prove it fixed.
- Qt smoke used to fail in 2/3 trials and was corrected to pump until a bounded deadline. Tests share process-wide GLib/application state; one cleanup-action test explicitly runs in a separate subprocess to escape that state.
- Process timeout tests deliberately sleep and exercise actual child lifetimes. Windows trial tests' apparent long `wait(30)` calls mostly advance a fake clock and do not imply 30-second runtime each. Counting sleeps or native imports alone would misclassify cost.

## Recommended changes during the already planned migration

1. **Keep state rules in controller tests.** Phase 1 should put missing-config, status/notification decisions, hold/release, shutdown and private/late-result behavior under toolkit-free controller tests. Keep only thin Qt binding/layout/focus/clipboard contracts at the widget layer. Existing UAT mappings must preserve the behavior before GTK tests are removed; do not copy every GTK scenario wholesale into Qt.
2. **Separate collection boundaries.** Several mixed test files import Gtk/Adw/app modules at module load, including files with otherwise display-free checks (`test_settings`, `test_app_lifecycle`, `test_command_italics`, `test_actions`). A global `-k` still collects those modules. Split core from toolkit tests or defer GUI imports to adapter/UI fixtures; file/directory selection can then provide a truly independent core loop. Merely adding unit markers will not prevent collection-time imports.
3. **Keep the valuable integration middle.** Retain synthetic process/WebSocket/native adapter contracts once per shared seam; use fake clocks for business timers, not for the OS timeout/kill behavior those integration tests exist to verify. Do not flatten meaningful privacy/replacement coverage just to reach an arbitrary unit ratio.
4. **Measure before optimizing.** At the next justified full regression, retain `--durations` output and a displayless/GUI breakdown through the existing test target; do not rerun now solely for counts. Use that evidence to isolate toolkit flakes and choose a minimal stable UI suite. Any new make target belongs to Tank's delegated review.
5. **Keep real-platform checks explicit.** Owner O1–O6 and future Windows trials remain required for focus, portal release, native typing, clipboard and device changes. Fast green component tests cannot substitute for them.

No test, dependency or runtime change made by this audit. Recommendations are implementation guidance and future measurement, not extra gates before Neo starts Phase 1.
