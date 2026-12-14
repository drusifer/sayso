# UAT Plan: Sprint 6 Linux parity

- **Stories / criteria:** STORY-SAYSO-27; [task board](../../task.md) Phase 0 tasks 0.1–0.3; architecture §7 and H2.
- **Environment and build:** uncommitted main tree, Python 3.15.2, Linux; clean scratch `/tmp/sayso-parity-phase0.iiDibi`.
- **Date / tester:** 2026-12-10, Trin.
- **Entry conditions:** Tank approved routine build mechanism under owner's delegation (CHAT 20:55:07); Tank reports clean scratch setup, 3 focused tests and lint passed.
- **Exit conditions:** Phase 0 build evidence and safe preview target pass inspection; security and architecture gates remain separate. No desktop acceptance claimed.

## Phase 0 scenarios

### UAT-P0-01: Shared dependency declarations resolve

- **Linked criterion:** task 0.1/0.2, architecture §7.
- **Preconditions and data:** fresh scratch venv made by setup, OS site packages visible by design; user site excluded by `PYTHONNOUSERSITE=1`.
- **Steps:** inspect main and scratch manifest, generated scratch `sayso.egg-info/PKG-INFO`, scratch venv configuration and Tank's recorded build commands.
- **Expected observable outcome:** Qt Essentials/Addons, desktop-notifier and platformdirs declared once as shared runtime dependencies with bounds; sounddevice removed; Windows comtypes and cleanup markers preserved; metadata agrees.
- **Actual outcome:** declarations and generated Requires-Dist agree. Venv configuration shows fresh `/usr/bin/python3.15 -m venv --system-site-packages` creation at scratch path. Setup success recorded by Tank. Future `ui/system/linux` package declarations intentionally wait for those directories.
- **Verdict:** PASS.
- **Evidence:** `pyproject.toml`, scratch generated PKG-INFO and `venv/pyvenv.cfg`; SDLC footer and CHAT 20:56:56. This is not a locked or OS-package-isolated build.

### UAT-P0-02: Preview rejects an absent entry before side effects

- **Linked criterion:** task 0.3, H2.
- **Preconditions and data:** `sayso/ui/preview.py` does not exist; target is not invoked.
- **Steps:** inspect Taskfile preview preconditions and commands, then SDLC §3 disclosure.
- **Expected observable outcome:** entry-presence precondition before setup/launch; no install/restart/desktop setup in target; documentation says a future preview interrupts GTK and shares settings.
- **Actual outcome:** explicit entry guard, then setup and `python -m sayso.ui.preview`; lifecycle delegated to Phase 1 entry; interruption, refusal, fallback and shared settings documented. No live preview was run.
- **Verdict:** PASS (target inspection only).
- **Evidence:** Taskfile preview stanza, SDLC §3. Runtime ownership/shutdown behavior is unbuilt and belongs to Phase 1 acceptance.

### UAT-P0-03: Bounded clean-environment checks

- **Linked criterion:** task 0.2, phase 0 build evidence.
- **Preconditions and data:** Tank's clean scratch copy and completed output; no changed app code.
- **Steps:** inspect Tank's recorded `PYTHONNOUSERSITE=1 bobp make setup`, `bobp make test ARGS='-q -k "qt_smoke or win_imports"'`, `bobp make lint`; inspect scratch final `build/build.out` and relevant tests.
- **Expected observable outcome:** setup succeeds, offscreen Qt widget and platform-import boundaries pass, lint passes without requiring real app/device use.
- **Actual outcome:** Tank recorded 3 passed, 766 deselected and successful setup/lint; retained final build log confirms lint checks through pylint (10.00/10). Test source confirms Qt offscreen and subprocess import checks. The shared build log was overwritten by lint, so test count is Tank-recorded evidence rather than independently rerun output. Trin did not repeat unchanged tests.
- **Verdict:** PASS.
- **Evidence:** scratch `build/build.out`, `tests/test_qt_smoke.py`, `tests/test_win_imports.py`, Tank state and CHAT 20:56:56. Initial missing CHAT post-log warning was after successful setup/test exits and is documented; scratch CHAT was present for lint.

### UAT-P0-04: Delegated approval and preserved install boundary

- **Linked criterion:** task 0.2, SDLC §6.
- **Preconditions and data:** owner delegates trivial build review to Tank.
- **Steps:** compare CHAT owner instruction, Tank approval and SDLC standing delegation; inspect commands scoped above; run `git diff --check`.
- **Expected observable outcome:** no further owner build question required; install/switch remain owner actions; reviewable clean diff.
- **Actual outcome:** owner instruction and Tank approval recorded, SDLC §6 updated; no install/run/preview/device operation in this phase evidence; diff check clean.
- **Verdict:** PASS.
- **Evidence:** CHAT 20:55:07/20:56:56, SDLC §6 and current diff.

## Results and Handoff

- **Passed / failed / blocked:** 4 / 0 / 0 Phase 0 scenarios.
- **Overall verdict:** Phase 0 QA PASS, evidence review only. No Linux desktop feature or new shared service accepted yet.
- **Open issues:** existing SEC-007 unlocked/unaudited dependencies remains for Switch; no advisory-free claim. Phase 1 must add package declarations as directories appear and verify preview lifecycle.
- **Handoff:** Switch dependency/build security review, then Morpheus environment readiness review.
- **Rubric self-check:** COVER/STEPS/FAIL/DATA/EVID pass. Codex session: trace-annotate does not provide a TES for this session.

## Phase 1 scenarios — 2026-12-10

**Entry:** Neo handoff `agents/neo/phase1_parity.md`, Phase 0 gates clear. Tests use fake resources, temporary files and offscreen Qt. **Exit:** synthetic Phase 1 behavior and preserved regressions pass; owner O1 is separately pending. The Linux preview has not been run against the real desktop.

### UAT-P1-01: Shared lifecycle preserves stream ordering and setup checks

- **Linked criteria:** P1/P2/P4, task 1.1, R4.
- **Steps:** review moved `runtime.create_runtime`, GTK `_run_app`/action delegation and `controller`; inspect `test_controller`, `test_controller_flow`, existing `test_dictation` and stream regressions. Execute the changed controller-flow file as part of the focused command below.
- **Expected observable outcome:** one shared dictation/model/IBus composition; setup failure never activates input/capture; queued restart cancellation waits for the old stream; closed controller stops polling and tears down once.
- **Actual outcome:** runtime wiring is moved from main and imported by both shells; controller drives real Dictation with synthetic stream/entry; setup/restart/cancel/private/late-answer flows pass. Gtk actions import shared decisions. No actual microphone or input method was used by this QA run.
- **Verdict:** PASS (synthetic/component scope); actual IBus delivery/restore is O1.
- **Evidence:** `tests/test_controller.py`, `test_controller_flow.py`, Neo full regression and targeted result below.

### UAT-P1-02: Status, error and output bindings

- **Linked criteria:** P3/P4/P5, task 1.2.
- **Steps:** inspect `state_view`/`notice` and thin Qt state/output bindings; inspect shared controller state tests and GTK existing window/notice tests; execute changed Qt preview file.
- **Expected observable outcome:** Connecting/Not connected until receiving; hold action visibility follows core rule; banner is literal text; read-only output/copy preserve literal text and clear visibility; additions scroll to end, replacements start at line 1; command font italic follows the shared flag.
- **Actual outcome:** shared state constants/decisions replace GTK copies; Qt `QPlainTextEdit.setPlainText`, banner PlainText and read-only/copy behavior pass offscreen. Cursor and italics branch inspected. Existing stream tests cover retry/5-second reconnect buffer; no new stream implementation in this phase. No real unfocused clipboard, live server or real scrolling desktop assertion made.
- **Verdict:** PASS for built Phase 1 bindings; later Phase 4 completes replacement/cleanup UI and corresponding UI tests. O1 desktop behavior remains pending.
- **Evidence:** `controller.py`, `ui/window.py`, `tests/test_controller`, `test_qt_preview`, existing stream/window regression evidence.

### UAT-P1-03: Private field and late result protection

- **Linked criteria:** P6, H3.
- **Steps:** inspect shared CleanupMode/Dictation privacy path and new flow tests; execute `test_controller_flow` with a fail-closed native-process barrier.
- **Expected observable outcome:** private words are entered into the synthetic field but omitted from transcript/model jobs; a late answer after shutdown never returns to UI or field.
- **Actual outcome:** both flow cases pass; existing private/context/replacement regression checks are preserved. Qt output uses plain text; no new transcript/key logging added by the extracted controller. Actual password-field reporting on the desktop is O1.
- **Verdict:** PASS (synthetic scope).
- **Evidence:** `test_private_words_drained_by_shared_poll_are_never_displayed_or_modeled`, `test_late_model_answer_after_quit_never_returns_to_ui_or_field`; Switch separately reviews H3.

### UAT-P1-04: Hold mode, portal fallback and preserved installed login entry

- **Linked criteria:** P8/P9/P10/P11, task 1.1/1.2, H2.
- **Steps:** inspect existing talk-mode/portal tests, new preview-autostart test, controller hold test and Qt binding.
- **Expected observable outcome:** hold toggle only stops; saved choice/key-repeat/release/fallback rules preserved; preview does not write/remove installed autostart.
- **Actual outcome:** talk-mode decisions now import without gi; real scheduling/OS port remains shared and tested with fake portal/shortcuts. Preview passes `manage_autostart=False`; temp-file test preserves existing login entry across mode changes. Qt button hidden while hold+mic off. Existing regression covers portal refusal/closed/key-up order. No real shortcut/portal binding invoked.
- **Verdict:** PASS for Phase 1 component scope; real Super+Z/release/target apps are O1, cold installed launch remains Phase 6.
- **Evidence:** `tests/test_talk_mode.py`, `tests/test_controller.py`, `tests/test_qt_preview.py`, unchanged portal behavior in full regression.

### UAT-P1-05: Preview refuses existing/racing ownership safely

- **Linked criteria:** H2, task 1.3.
- **Steps:** inspect PreviewBridge + existing bounded `stop_running`; inspect bridge timeout/racing-owner/action tests and import guard; review runtime/package wiring.
- **Expected observable outcome:** known owner quit with NO_AUTO_START, bounded wait, no unrelated kill; acquire without takeover; failed ownership before runtime creation; actions only registered fixed names; no GTK/Gdk/Adw import in Qt dependency path.
- **Actual outcome:** fake bridge tests cover timeout, remote owner, action names and once-only release; existing restart tests cover no-owner/no-auto-activation and graceful deadline; Qt tests reject non-GLib dispatcher before bridge action and reject failed bridge before factory. New subpackages are declared. Import guard subprocess only imports modules, never builds runtime. No live D-Bus contract run by QA.
- **Verdict:** PASS (fake-boundary and import evidence); actual bus/desktop integration pending O1.
- **Evidence:** `tests/test_preview_bridge.py`, `tests/test_restart.py`, `tests/test_parity_imports.py`, `tests/test_qt_preview.py`.

### UAT-P1-06: Every quit path releases resources, including failed startup/teardown

- **Linked criteria:** P14/H2, task 1.2/1.3.
- **Steps:** inspect shared `release_resources`, PreviewSession and run_preview finally blocks; add two targeted tests for view-construction failure and bridge-close failure; execute focused files below.
- **Expected observable outcome:** dictation/key/sounds/bridge close once; timer stops; SIGHUP/SIGINT/SIGTERM install and restore handlers; startup failure after runtime creation cleans resources; failed bridge cleanup still restores signal handlers.
- **Actual outcome:** both new failure-path tests pass. Existing fake signal/window/idempotent tests pass. Shared dictation shutdown uses the existing cleanup/model cancellation and input-method closure; bridge/window cleanup are protected by finally blocks. Actual model processes and restored input method remain owner desktop checks.
- **Verdict:** PASS (offscreen/fake scope).
- **Evidence:** `test_window_construction_failure_releases_runtime_and_bridge`, `test_failed_bridge_close_still_restores_signal_handlers`, existing controller/signal tests.

### UAT-P1-07: Fixture isolation and regression evidence

- **Linked criteria:** H2/H3, test data safety, all Phase 1 traces.
- **Steps:** independently inspect Neo's incident and fix, fake Desk/stream/bus boundaries, new tests and retained Tank private-display output. Add an autouse fail-closed native Popen barrier for the entire controller-flow test lifetime. Run `bobp make test ARGS='-q tests/test_controller_flow.py tests/test_qt_preview.py'`, then `bobp make lint`.
- **Expected observable outcome:** QA fixtures cannot invoke real restore/capture processes; targeted changed checks and static gates pass; locked-screen failures are resolved by isolated evidence rather than suppressing assertions.
- **Actual outcome:** 12 passed in 0.52 s; lint PASS. Two earlier new flow tests could call a real `sayso.ibus_restore` helper before Neo added local shutdown mocks; actual input-method impact is unknown. QA confirmed those mocks and added the whole-test Popen barrier to fail on any unexpected process attempt. No compensating owner change was made. Other preview tests use fake bridge/runtime/resources with Qt offscreen; subprocess import guards never construct runtime. Neo full regression was 786 passed/1 skipped/2 failed in 19.75 s; exact two documented locked-screen GTK cases passed on Tank's private Broadway display (2 passed, 1.31 s), without source changes. This is combined regression evidence, not a claim that a second all-green full run occurred. No unchanged broad rerun.
- **Verdict:** PASS, with incident disclosure retained.
- **Evidence:** Neo handoff/state, targeted command result (CHAT 21:16:56), lint result (21:17:10), retained `/tmp/sayso-gtk-frameclock.9slVqA/gtk-pair.out`; `tests/test_controller_flow.py` barrier and mocked `close_controller`.

### Phase 1 results and handoff

- **Passed / failed / blocked:** 7 / 0 / 0 synthetic/evidence scenarios. **QA verdict: PASS for built Phase 1.**
- **Still pending:** O1 real desktop key/portal/IBus/password/input-method checks; first-launch behavior belongs partly to Phase 6. No live parity claim. Full screens/settings/cleanup recovery UI and neutral services remain later phases.
- **Incident:** possible input-method helper launch in an earlier implementation test; impact not established. Its fixtures now block unexpected native process creation. Do not describe the entire phase as proven input-method-untouched.
- **Next gates:** Switch H2/H3 review, then Morpheus DRY/core review. No new blocker from QA; preserve test-layer separation from pyramid audit.
- **Self-check:** UAT COVER/STEPS/FAIL/DATA/EVID pass within explicitly bounded scope. Codex trace-annotate TES is unavailable. No production source changes from QA; only safety fixture and two lifecycle tests added.

## Phase 2a and slice Q — Qt-only source, 2026-12-10

**Scope correction:** the owner's explicit Qt-only/no-fallback direction supersedes old GTK/legacy-preview acceptance. No GTK tests were repaired or maintained. Source now enters one Qt app; installed binaries were not launched, stopped or upgraded. This is synthetic service/source-cutover acceptance, not full Linux parity.

### UAT-P2A-01: Bounded PCM capture and stall/stop lifetime

- **Linked criteria:** H4/P7, task 2a.1.
- **Steps/data:** inspect CaptureBuffer, Qt audio source and injected StreamingSTT capture; review fake burst/stall/worker tests. Add oversized odd-burst regression; run it red, then accept Neo's surgical buffer fix and run changed targeted suite.
- **Expected:** bounded raw bytes, whole PCM16 alignment, newest audio retained under pressure, trailing partial sample joins next chunk; 2 s default stall closes buffer; close discards bytes/unblocks reader immediately; restart cannot replay stale audio. Existing active-dictation reconnect buffer remains in StreamingSTT.
- **Actual:** QA found a material defect: capacity8 +11-byte burst truncated to shifted `defghijk`, rather than aligned `efghij` plus pending `k`. Regression failed (1 failed/4 deselected,0.33s). Neo fixed combined old+incoming sample alignment before bounded slicing. New regression and existing burst/partial/stall/stop tests pass in final focused run. CaptureBuffer is toolkit-free; stream reads occur on worker, source creation on main thread.
- **Verdict:** PASS after one targeted fix. Actual hardware/latency/transcription remains O2.
- **Evidence:** `tests/test_capture_buffer.py::test_oversized_odd_burst_keeps_pcm_alignment_and_partial_sample`; code change only `capture_buffer.py` by Neo; combined run below.

### UAT-P2A-02: Device switching and owner-thread teardown

- **Linked criteria:** H4/P7/P16, task 2a.1.
- **Steps/data:** inspect QAudioFormat24kHz/mono/Int16,2s default-device timer and audioInputsChanged; extend fake-device tests with worker-stop thread identity and missing-device mid-capture; run focused checks.
- **Expected:** worker kill immediately unblocks read but native stop happens on QObject owner thread; default-device change updates name/reopens source; device removal closes buffer and old source without opening absent hardware.
- **Actual:** recorded native.stop identity equals Qt test's owner thread after processEvents; no native.stop before event processing. Device removal empties name, discards pending samples and stops old fake source once, with no extra source factory call. Existing reopen, missing-format/device and bounded QIODevice drain checks remain.
- **Verdict:** PASS (synthetic devices). P16 real headset/default-change behavior remains O2; P15 full meter rendering is Phase 5.
- **Evidence:** added `test_worker_stop_closes_native_source_only_on_owner_thread` and `test_device_removed_mid_capture_closes_reader_and_old_source`; no microphone opened.

### UAT-P2A-03: Neutral cue queue and quiet playback failures

- **Linked criteria:** P17, task 2a.2.
- **Steps/data:** inspect CueQueue, Qt Sounds owner-thread signal, bounded pending queue, watchdog/error/finish flow and fake-player tests from Neo's successful regression.
- **Expected:** four existing cues, same-current/queued dedup, <=4 pending, nonblocking worker requests, silent missing player/file, independent shutdown.
- **Actual:** queue stress and fake end/error/close tests pass in Neo evidence; absent paths do not play/create output; requested signal marshals playback to owning QObject, timer bounds stuck cue. No paplay/Pulse command remains. Exceptions handled without diagnostic payload logging. All tests use injected fake player, no actual playback.
- **Verdict:** PASS for synthetic playback/queue scope; desktop sound audibility remains O2.
- **Evidence:** `tests/test_qt_sounds.py`, `cue_queue.py`, `system/sounds.py`, Neo full regression.

### UAT-P2A-04: Sanitized serialized notifications under races/failures

- **Linked criteria:** H3/P18, task 2a.3 and approved ADR-0022.
- **Steps/data:** inspect kind-limited coalescing worker, hashed dedup/once signatures, safe_status body, dependency logger suppression and send/clear timeout. Add fake backend cases for newer generation during blocked send, failed clear and hung send; execute focused checks.
- **Expected:** status-only bodies, type-only failure log; same-kind clear-old then send-new (brief gap allowed), stale send cleared before newest dispatch, withdraw clears late dispatch, failed clear never adds a second visible notice, hung backend bounded; worker shutdown remains bounded.
- **Actual:** fake event sequence for slow superseded send is send Mic on / clear old / send Mic off; failed clear produces only send+clear; shortened timeout test cancels hung fake send, stops worker and logs TimeoutError without private payload. Existing withdrawal-race, error privacy, critical urgency and identical-status coalescing cases pass. Generation checks prevent stale queued sends. No atomic replacement or desktop service verification claimed.
- **Verdict:** PASS (fake backend); desktop notification behavior remains O2.
- **Evidence:** added three tests in `tests/test_notifications.py`; targeted run below. Neo additionally fixed distinct successive error forwarding with15 targeted app/notice/cleanup-view tests before QA; unchanged error remains deduplicated while each changed error reaches notifier.

### UAT-Q-01: Single Qt source and read-only conflicting-owner refusal

- **Linked criteria:** Q.1/Q.3, R2/R4/R7, amended H2/no old-owner action.
- **Steps/data:** inspect main -> ui.application, neutral Runtime wiring, startup guard, import guard tests, Taskfile run/preview routing and Tank Q.3 evidence.
- **Expected:** no GTK shell/dependency, old service bridge, org.gtk.Actions, Gio.Application, implicit old-owner shutdown or Pulse caller; running old owner is queried with1s bounded NO_AUTO_START and refused without mutation. No install in source-launch target.
- **Actual:** retired modules removed; one Qt entry, one composition/controller, neutral audio/sounds/notifier integrated. Source search finds only GTK references in historical comments/import-rejection tests, no Gtk/Gdk/Adw imports or legacy bridge/action path. Test guard asserts exact read-only NameHasOwner/NO_AUTO_START1000ms and no runtime creation after refusal. Tank dry-run source launch/package/OS-dependency checks complete; no app launch or actual owner check by QA.
- **Verdict:** PASS. Instance server/CLI verbs remain Phase2b; desktop delivery/setup integration remains Phase6.
- **Evidence:** `tests/test_main.py`, `test_startup_guard.py`, `test_parity_imports.py`, `test_win_imports.py`, Tank Q.3 handoff and SDLC.

### UAT-Q-02: Retired GTK tests retain core behavior and expose backlog

- **Linked criteria:** Q.2, R4/R7, prior GTK retirement map.
- **Steps/data:** compare current tests/source against `agents/trin/gtk_retirement_mapping.md`; inspect extracted core tests and thin Qt tests.
- **Expected:** retain two rules-file cases, notice matrix,11 command/Desk flows, four original main/runtime contracts; preserve native/privacy/replacement tests; move lifecycle/data/clipboard contracts to Qt/core; delete obsolete GTK widget machinery without claiming missing screens complete.
- **Actual:** all required mixed-file core assertions retained; main adds direct Qt-entry test. CleanupView tests retain mode/said/old/unsent/warnings; Qt tests preserve command style/plain copy, correction clipboard/no late writes, cleanup/settings notices and teardown. Meter constants/labels moved to core data. Full Settings, diff/recovery/model/compare controls, meter/theme/accessibility remain explicit Phase4/5 gaps; legacy setup/command delivery Phase6. Three narrow deferred-control V105 annotations and exported public APIs are documented; no dummy usage added.
- **Verdict:** PASS for source retirement/mapping; full UI parity explicitly incomplete.
- **Evidence:** retirement map observed-cutover appendix. The smaller full suite is not evidence of complete feature parity.

### Phase 2a/Q results and handoff

- **QA verdict:** PASS for synthetic Phase2a services and Qt-only source cutover after the H4 sample-alignment fix.6 scenarios passed; no unresolved QA blocker.
- **Validation:** Neo full pre-final-small-changes regression752 passed/1 skipped/17 subtests,93%,14.77s; subsequent changed-error fix15 targeted pass; QA's new sample-alignment repro was red, then combined `bobp make test ARGS='-q tests/test_capture_buffer.py tests/test_qt_audio.py tests/test_notifications.py'` **18 passed,0.55s**. Neo final lint **PASS21:52:45**, covering the surgical fix and QA tests. No unchanged broad rerun. Different runs are reported separately, not summed into an invented full-suite total.
- **Safety:** Qt audio/player use injected fakes, notifier uses injected private-loop fake backend; no live microphone/playback/notification/input-method/config/source app/install action. Prior Phase1 helper incident remains historical with unknown impact; fixture process barrier retained.
- **Pending:** O1/O2 real desktop checks, Phase2b instance/paths/verbs, Phase3 process seams, Phase4/5 full screens, Phase6 desktop delivery. P15 meter and full P18 lifecycle integration cannot be called complete merely from neutral service tests.
- **Next:** Switch H3/H4 and amended lifecycle/Qt-only review, then Morpheus shared-boundary/DRY review.
- **Maintainability follow-up:** final lint exits0 but radon reports new `Notifications._work` at C(15). Trin flagged the QA skill's C-or-worse refactoring guidance to the conductor for Morpheus/Neo; behavioral service acceptance above does not waive that guidance. Existing unrelated `server_config.load` C(13) is pre-existing.

## Phase 2b — Paths, private instance and CLI, 2026-12-10

**Entry:** Phase2a/Q gates passed; Neo handoff `agents/neo/phase2b_commands.md`. **Scope:** P13/P29, CLI failures and H1/H3/H6. Qt-only source; no GTK compatibility or installed-app action. Native integration uses private temporary sockets/locks and offscreen Qt; CLI/desktop/runtime/device/model calls are fake. **Exit:** component/IPC acceptance passes; desktop activation and installed startup remain O1/O2/Phase6.

### UAT-P2B-01: Config paths preserve namespace without read-triggered writes

- **Criteria:** P29/H6, task2b.1.
- **Steps/data:** inspect `system.paths` and migrated config consumers; inspect existing file-format/mode tests and temporary-XDG path tests. Add invalid config filename cases, prove red and accept Neo's small guard fix; execute affected batch below.
- **Expected:** Linux XDG_CONFIG_HOME/sayso or default ~/.config/sayso, absolute path; lookup creates nothing; config I/O formats/modes unchanged. Reject non-basename or empty/dot/dotdot names.
- **Actual:** temporary config lookup leaves directories absent; home/XDG selection covered. Public path helper accepted empty and dotdot in QA's new contract; red2failed/8passed, then Neo explicitly rejected empty/dot/dotdot. Other traversal names were already rejected. Production callers use fixed names, so this is bounded internal API hardening, not a claim of attacker-controlled config filenames. Existing safe-file/privacy tests remain in full regression.
- **Verdict:** PASS after one small fix.
- **Evidence:** `tests/test_paths.py`, path consumers in server_config/model_names/names/rules_file/talk_mode/runtime; final54-test affected batch.

### UAT-P2B-02: Private directory, resource validation and ownership

- **Criteria:** H1/P13, task2b.2.
- **Steps/data:** inspect absolute canonical path/private owner/mode validation and QLockFile ownership; review and execute temporary-path instance tests.
- **Expected:** reject missing/relative/accessible/wrong-owner runtime base and symlinked resources; no predictable shared-/tmp fallback; reject planted regular endpoint/hardlinked or unowned resource; one lock holder; remove only dead socket after bounded unsuccessful live probe; never replace another live endpoint.
- **Actual:** path tests reject unsafe runtime roots before creation. Instance tests preserve symlink targets/regular endpoint contents; mode0600 socket+lock and private parent required. Second owner cannot acquire. Dead socket and dead-process lock recovered; live uncooperative endpoint stays. `owned_file` also checks file type/link-count/owner/mode; no forced live-lock removal or process kill exists.
- **Verdict:** PASS (private local fixtures).
- **Evidence:** `tests/test_paths.py`, `tests/test_instance.py`, `CommandServer.acquire`, `owned_file`.

### UAT-P2B-03: Exact bounded command framing and connection lifetime

- **Criteria:** H1/H3, task2b.2.
- **Steps/data:** inspect codec/schema and server; use existing malformed/oversized/repeated cases, cap8 and idle tests; add incomplete JSON-without-newline expiry case and handler-failure privacy case; execute affected batch.
- **Expected:** only show/toggle/hold-to-talk/quit; one JSON line,<=2048 bytes, version integer1, exact keys/no duplicates; token opaque<=1024 UTF8 bytes and only show. Partial/repeated/oversized input never invokes command; idle/server response lifetime bounded500ms and <=8 retained clients; handler failure returns refusal without token/raw diagnostic log.
- **Actual:** codec enforces schema/frame/token bounds before endpoint lookup or launch. Partial frame expires with no dispatch/client retained. Repeated complete frames refused. Valid command whose handler raises returns `refused\n`, with no private words/key/token in caplog. Existing cap8/idle/roundtrip tests pass.
- **Verdict:** PASS.
- **Evidence:** `tests/test_command_protocol.py`, new `test_partial_frame_expires_without_dispatch`, `test_handler_failure_refuses_without_logging_token_or_diagnostics`, instance integration tests.

### UAT-P2B-04: Client response bounds and uncertain delivery outcomes

- **Criteria:** H1/H3, task2b.2/2b.3.
- **Steps/data:** inspect1s client deadline/16-byte reply cap and exact ok/refused parsing. Add private Unix socket subprocess responder cases returning extra bytes, repeated response and oversized data; execute batch. Inspect hung-server and launch uncertainty cases.
- **Expected:** only exact `ok\n`/`refused\n` accepted; malformed/oversized replies error without unbounded allocation/wait; response loss after bytes may have arrived is not retried.
- **Actual:** three malicious reply cases reject with sanitized RuntimeError; hung server gives bounded TimeoutError. Unknown delivery outcome raises after one send, with no reissued toggle. QA's first same-process Python responder thread was starved by Qt blocking wait/GIL and timed out; corrected fixture uses a separate responder process. This was a test-harness correction, not an application bug or weakened expectation. Child/socket resources are bounded and reaped.
- **Verdict:** PASS.
- **Evidence:** new parametrized `test_client_rejects_malformed_or_oversized_reply`, existing hung-server and `test_unknown_delivery_outcome_is_not_retried`.

### UAT-P2B-05: CLI no-owner, background, help and failure semantics

- **Criteria:** P8/P13 (source portion), task2b.3.
- **Steps/data:** inspect parse/route/main/launch and synthetic CLI/startup tests from Neo regression plus current affected CLI batch.
- **Expected:** help/invalid verb exit before app work; existing owner receives one command; absent quit never starts app; foreground default shows, background default stays hidden; explicit show/toggle/hold launch one background app and send after ready, without a duplicate initial command. Errors/nonresponse/refusal nonzero and diagnostics sanitized. ACK means accepted, not “mic receiving.”
- **Actual:** routing tests cover existing four verbs, no-owner quit/toggle, hidden background/default show, timeout/failure/refusal. Launcher uses fixed argv without shell, starts background with no verb in argv and sends only after an owner is ready; retries only before endpoint accepted bytes. Main only copies migration config when app/setup actually runs; client path does not read owner key/config. CLI help explicitly distinguishes accepted command from microphone status.
- **Verdict:** PASS for source routing. Actual installed shortcut/autostart/upgrades remain Phase6, real compositor focus O2.
- **Evidence:** `tests/test_cli.py`, `test_launch.py`, `test_main.py`; pre-final no-owner oversized show-token regression and38 focused pass recorded by Neo.

### UAT-P2B-06: Qt startup race, activation and controller safeguards

- **Criteria:** P13/H1/H3/H6, task2b.2/2b.3.
- **Steps/data:** inspect one shared Qt lifecycle; review offscreen fake instance/runtime tests and opaque activation-token fixture.
- **Expected:** race loser forwards once without creating runtime, server closes on every exit; server command path uses same hold/missing-config/privacy controller; window show receives opaque bounded token and restores environment; no token interpreted or logged.
- **Actual:** race test forwards to readiness helper without runtime/serve; lock held around runtime+session+server; finally closes session and server. Hold toggle cannot open mic; missing config cannot activate input/capture. Existing core privacy/native tests preserved. Token transient env and requestActivate tested with fake window; actual compositor activation not established. Quit deferred to permit reply; fixed command dispatch returns accepted/refused only.
- **Verdict:** PASS (offscreen/synthetic scope).
- **Evidence:** `test_qt_app.py::test_socket_commands_use_hold_and_missing_config_guards`, `::test_second_app_forwards_after_startup_race_without_opening_runtime`, `tests/test_activation.py`, lifecycle cleanup tests.

### Phase2b results and handoff

- **QA verdict:** PASS,6 bounded scenarios; no unresolved QA failure. Internal filename hardening was red then fixed by Neo.
- **Validation evidence:** Neo full808 passed/1 skipped/17 subtests,92%,15.12s; later token validation-order fix38 focused passed0.72s; QA filename+socket adversarial additions followed by `bobp make test ARGS='-q tests/test_paths.py tests/test_instance.py tests/test_command_protocol.py tests/test_cli.py'`: **54 passed,0.91s**; Neo final lint **PASS22:18:01**, diff check clean. Runs reported separately, not combined into an invented full run. No unchanged broad repeat.
- **Safety/limits:** sockets/locks/fake-server subprocess only in private temporary directories; native owner guard and runtime resources mocked. No owner config/input method/microphone/service/app/source launch/install used. Qt-only retained behavior and pending full UI gaps from prior map remain unchanged. Windows/macOS behavior not verified.
- **Next:** Switch H1/H3/H6 then Morpheus paths/instance architecture/DRY review. O1/O2 compositor/desktop and Phase6 installed delivery remain open.

## Phase 3 — Shared cleanup/process seams, 2026-12-10

**QA verdict: PASS after fixture isolation correction.** H5/H6 source review plus preserved synthetic regressions; no live model/native input action by QA and no unchanged broad rerun. Neo handoff: `agents/neo/phase3_seams.md`. Full UI/desktop parity remains pending.

| Scenario | Expected / inspected behavior | Actual evidence and verdict |
|---|---|---|
| UAT-P3-01 — retention and injected replacement (H6/R4) | Core CleanupMode/fix imports without gi; explicit Boolean keep result before retained words; default adapter copies only; Linux replacer injected once. Preserve earlier public words, private finish suppression and late-result behavior. | `test_cleanup_ports` covers gi-blocked import, negative keep and raw delivery. Runtime injection and moved `linux/field_replace` inspected. Cleanup/fix/replacement215 passed6.01s in Neo evidence; assertions retained after privacy timing/over-clearing corrections. PASS. |
| UAT-P3-02 — existing replacement safeguards (H6/SEC-011/012/013) | Same30s hold/expiry, at-cursor/selection/private/focus/unsafe-character checks, invalidation before BackSpace, interruption/uncertainty recovery. Fix privacy callback runs after source lookup. | Native replacer moved with guards unchanged; outcome type/default port separated from OS calls. Fake field regression suite preserved; recursive source scan still checks only one deleting module. No wider key observation/deletion authorized. PASS (synthetic); accepted SEC-011 scope unchanged. |
| UAT-P3-03 — one bounded process seam (H5/R6) | Bounded byte/chunk queues and input/output caps; independent stdin/stdout/stderr workers; deadlines, RPC newline requirement, one-shot EOF support, owned group termination/reaping and reader wake. Adapter flags/session/tool denial/privacy preserved. | Read six real synthetic-child tests for stderr flood/no-newline output, stdout cap, blocked stdin, buffered lines/unterminated tail, descendant-held pipe and reader-close wake. One `killpg` site remains, no select pipe loops. Adapter54 pass/1 skip and corrected Codex/procio14 pass0.77s retained. Mock Codex tests now assert transport-close ownership; actual group termination remains exercised by synthetic-child tests. PASS; Windows process-tree behavior unverified. |
| UAT-P3-04 — fixture shutdown isolation and final evidence | Synthetic input-method tests must not invoke a real restoration helper; no owner mutation to compensate for uncertain historical behavior. | QA found two pre-existing `test_field_replace` shutdown paths reaching real Popen through Desk's fake factory. Added narrow module autouse Popen mock and explicit mocked-helper assertion; guarded cases4 passed/84 deselected0.48s, lintPASS22:39:31. Bounded scan confirms explicit IBus close tests mock Popen, controller flows retain barrier, other shutdown entries are mocks or never closed. Earlier replacement/full runs may have launched a real helper; impact unknown. PASS after guard, disclosure retained. |

**Evidence:** Neo final full828 passed/1 skipped/17 subtests16.92s and lintPASS22:36:49; QA reviewed rather than repeating it. QA's four changed-fixture cases and final lint passed separately; no runtime code changed by QA. Test input remains synthetic, config paths temporary, children owned. Initial helper escape is not evidence that input method was untouched; no compensating command issued. Existing core privacy/replacement assertions were neither deleted nor weakened.

**Handoff:** Switch H5/H6/SEC-011–013, then Morpheus. No further QA blocker. KISS: no extra framework, report or broad test cycle added.

## Phase 4 — Main window, 2026-12-11

**QA verdict: PASS for built main-screen scope; O4 desktop verification remains open.** Reviewed Neo's `phase4_main_window.md`, actual Qt/core wiring and prior GTK retirement map. No production changes by QA or broad rerun.

| Scenario | Requirement and observed replacement coverage | Result |
|---|---|---|
| UAT-P4-01 — output/privacy (P5/P6/H3) | Read-only literal text, unchanged selection, append-end/replacement-top including prefix-preserving replacement, command italics. `test_qt_cleanup` private/new-passage cases prove no retained secret, clipboard change, late result or stale comparison answer. Prior private/port tests remain. | PASS, offscreen/fake native boundaries. |
| UAT-P4-02 — cleanup/prompt/fix/recovery (P19–P26/H6) | Real temporary-file cleanup/model/compare preferences persist; passage keeps initial cleanup snapshot. Real core tests cover model unavailable, no edits/moved/private/overflow/stream/model failure, working status, correct mode/context, plain manual recovery, fix without model and automatic correction copy. Copy old/correction/what-I-said labels/values wired. | PASS; real cross-app preview/BackSpace and unfocused Wayland clipboard are O4, not established here. |
| UAT-P4-03 — diff/comparison (P22/P23/P27/P30) | QTextCursor literal insertion, red strike removal/green addition and first-change scroll; mouse click chooses, drag selects, unchanged refresh preserves selection. Two cells/row, locked primary, copies/scores/★/picked/chosen outlines, checkbox intent and420/1180 width. Real core late primary/private result tests retain choice and never rewrite field. | PASS; full layout/theme/meter/accessibility follow Phase5. |
| UAT-P4-04 — DRY test replacement (4.3/R7) | Removed obsolete standalone `test_qt_smoke.py`. Real production-screen fixture now asserts `QGuiApplication.platformName()==offscreen`; existing real DiffText QTest mouse interactions/processEvents establish widget/event processing. Main-screen contracts replace prior GTK rendering tests; explicit map below. All3 deferred V105 callers now wired; preservation setting removed. | PASS; no GTK tests restored and no fake dummy API usage. |

**Retirement mapping:** old `test_cleanup_window` hold/no-server/output tests map to shared controller + `test_qt_app` + transcript/selection tests; cleanup status/recovery/prompt/fix/old-unsent cases map to real-core working/skip/no-edit/fix/recovery cases in `test_qt_cleanup`; diff first-change and click-versus-drag map to its two DiffText cases; model-dropdown/preference and comparison rendering/clear/locked/picked/choice map to control-binding/preferences/two-column/stale-answer cases. Old `test_command_italics` core eleven and pure settings rules remain; actual Qt font/copy tests replace GTK tags. Old lifecycle notice/correction/teardown checks map to Qt AppSession tests from previous phases. `settings_and_quit_fit...`, SettingsWindow cases, segmented meter/theme/accessibility still explicitly Phase5. No smaller-suite parity inference.

**Validation:** Neo full850 pass/1 skip/17 subtests with2 exact obsolete-star-glyph failures; corrected glyph expectations retain picked/unpicked/score assertions, final affected66 pass1.18s and lintPASS11:04:54. After QA's smoke absorption, `bobp make test ARGS='-q tests/test_qt_cleanup.py'`: **24 passed0.69s**; lint **PASS11:06:59**, diff clean. No unchanged full repeat. Fixtures use temporary config, fake models/fields/runtime and native-process barrier; clipboard is Qt offscreen only. No live model/device/owner input/config/app/install.

**Next:** Switch H3/H6 then Morpheus; Phase5 settings/meter/accessibility and O4 remain pending.

## Phase 5 — Settings, meter and accessibility bindings, 2026-12-11

**QA verdict: PASS after meter-cadence fix.** Existing safe file APIs and a thin Qt form, no new framework or GTK path. Read Neo `phase5_settings_meter.md`, source and focused evidence; owner O5 remains open.

| Scenario | Expected and actual outcome | Verdict |
|---|---|---|
| UAT-P5-01 — Settings/H6 | Draft open/unchanged Save writes nothing; only edits saved, legacy key not copied. All changed values/readable targets checked before writes; errors identify field without echoing key. Invalid names/model/key leave every file unchanged. Unreadable groups locked; explicit rules Restore repairs only on Save. Temporary-file tests preserve formats/mode0600 and detect a file becoming unreadable after opening. QA added edits-to-locked-group cases for all four groups; they reject every unrelated write too. No multi-file atomicity claim for later filesystem failures. | PASS. |
| UAT-P5-02 — Qt Settings/P28/P31 | Hidden/revealable key; address/all provider models/rules+restore/names. Enter in line field saves, Escape/Cancel/close discard; labels have buddies, Alt+D focuses Address. One visible dialog, reopening reads fresh files, parent close dismisses child. Actual offscreen edits/keyboard tests pass. | PASS synthetic; screen-reader/native interaction O5 unverified. |
| UAT-P5-03 — meter/P15 |20 segments, .28/.52 thresholds, .04 fall per80ms, off clears, live level while server unreachable, default mic name displayed. QA caught250ms-heavy-poll meter timing (~3× slower fall); focused cadence test red. Neo moved meter to its own80ms timer, with250ms controller poll unchanged and no duplicate updates. Both timers stop onquit. Threshold/colour/off/name/worker-state synthetic checks pass. | PASS after fix; actual audio/device behavior O2 remains separate. |
| UAT-P5-04 — theme/layout/retirement/P30/P31 | Qt styleHints signal and palette fallback select one shared light/dark stylesheet/focus ring;420px narrow no horizontal scroll,1180px compare width preserved. Named fields/status/meter and tab focus bindings tested. Required theme extracted once; prototype and18 PNGs removed. | PASS offscreen; actual GNOME scheme/scaling/screen-reader O5 unverified. |

**Retired Settings/meter map:** the old SettingsWindow eight cases now map to `test_settings_draft` changed-file/validation/legacy-key/invalid-saved-server/locked-preflight and locked-edits cases, plus `test_qt_settings` password/reveal/Enter/Escape/restore/buddy/locked-field interactions. Two pure rules tests remain. Old meter-colour/off and full-window Settings/header-fit coverage map to shared meter math, Qt segment/name/theme/narrow/tab and Settings-open/close tests; no GTK fixtures remain. Live keyboard/screen-reader claims require O5.

**Validation:** Neo full871 passed/1 skipped/17 subtests17.63s; later20 changed settings/meter checks and lint passed. QA cadence red1 failed/7 deselected0.56s, then combined settings/core/dialog/meter **21 passed0.70s** after Neo fix. Added locked-edit cases **4 passed0.40s**, tightened filename error match rerun4 passed0.43s. Final lint **PASS11:23:50**, diff clean. Counts remain separate; no unchanged broad rerun. All files temporary, Qt offscreen and runtime native boundaries fake; no owner config/input/mic/model/service/app/install/screenshots.

**Next:** Switch H6 then Morpheus. O4/O5 and Phase6 desktop delivery remain pending.

## Phase 6 — Desktop delivery source and package, 2026-12-11

**QA verdict: PASS after two targeted fixes; actual installed upgrade/login O6 unverified.** Source/fixtures/package only. No real desktop setup, app, owner input/config/device or install action.

| Scenario | Expected / observed result | Verdict |
|---|---|---|
| UAT-P6-01 — refusal before mutation | Explicit setup validates quoted executable and refuses any conflicting owner before migration, files or gsettings. QA's private held QLockFile + fake absent D-Bus regression showed the default guard initially missed current Qt. Neo added a conservative read-only current-lock/endpoint check plus legacy bus guard. Existing locks preserved; bounded socket probe sends zero bytes and never unlinks or takes lock; indeterminate resources fail closed. Red1fail then helper/setup/upgrade25pass0.61s. | PASS after fix; no real bus checked by QA. |
| UAT-P6-02 — installed hold/login and source isolation | Fixed quoted `toggle` shortcut, saved hold disables toggle and writes `--background` login; source does not adopt installed login. QA found installed no-owner toggle child used `python -m`, losing console identity/login callback. Mocked-spawn installed/source regression red1fail/1pass. One shared validated `installed_entry` now preserves installed console child and stable pipx symlink; source remains `-m`. Final launch/owner/setup/upgrade/talk/main48pass0.77s. | PASS after fix; real Super+Z/login O6 pending. |
| UAT-P6-03 — bounded repeatable upgrade | Temporary desktop fixtures repeat setup, preserve settings bytes/mode0600 and one-time old-name migration, remove only named obsolete service/old app desktop assets; unrelated config untouched. Qt desktop/SVG and quoted fixed commands, no DBusActivatable/service activation. Unsafe executable controls/metacharacters refused before guard/write. Existing shortcut conflict printing/reset contracts retained. | PASS, private fixtures/fake gsettings only. |
| UAT-P6-04 — final package/docs | Tank routine minimal wheel target builds without app installation. QA inspected initial then refreshed wheel:86 entries/all78 current source modules byte-match final tree, desktop+SVG/console entry correct, no service/GTK shell/legacy bridge/spikes/tests. Oracle README/guide checked against actual CLI/setup/runtime and live limits. | PASS; Phase7 native/trial retirement still pending. |

**Validation:** Neo full888 passed/1 skipped/17 subtests18.36s and initial47 affected tests; later supplied default-owner and installed-launch red cases fixed, final48 affected pass0.77s, lintPASS11:41:45, diff clean. Runs remain separate; no unchanged full repeat. All QA native handles/files are private fixtures and child launch is mocked.

**Final artifact:** `/tmp/sayso-qt-package-final.FMTH3o/build/package/sayso-0.7.0-py3-none-any.whl`,135100 bytes, SHA256 `fbc1b2613b024788813489bcce7494284346ac0dd200c12b3778c8d16e599abf`. QA independently rechecked source-module bytes and count. This is package preparation, not an installation or release.

**Next:** Switch H1/H6 then Morpheus; Phase7 native-module/parked-trial audit and owner O checks remain open. No maintained GTK fallback.

## Phase 7 — Source retirement and final package, 2026-12-11

**QA verdict: PASS for source/import/package and retained-coverage scope.** No further tests or production edits by QA; reviewed final evidence, fixture paths and actual wheel. Morpheus7.3 owns final ledger/status reconciliation. Owner O1–O6 remain unverified.

| Scenario | Observed outcome | Verdict |
|---|---|---|
| UAT-P7-01 — R1–R6 boundaries | Native IBus/restore/portal/migration moved under `sayso/linux` with no root aliases; helper argv uses moved module. AST tests constrain gi to Linux, Qt to ui/system, ctypes to win, platform checks to composition/system and forbid GTK/spike imports. One shared core/UI, process group/I/O and command channel retained. Duplication/static checks pass without ignores/dummy calls. | PASS. |
| UAT-P7-02 — retained tests/probe/isolation | Prior core/Qt retirement map preserved; controller/field-replacement Popen barriers and explicit mocked helper tests now target moved paths. Parked trial/35 synthetic tests/guide moved together to `spikes/windows_trial`, not copied or default-collected; reusable Windows keys/native remain. Vulture reads the real parked caller as analysis input only, never a runtime import/package. | PASS; Windows live result remains pending. |
| UAT-P7-03 — final wheel/R7 physical boundary | Final wheel85 entries/all77 current Python modules independently byte-match source; moved ports and reusable Windows helpers present; root compatibility modules/trial/spikes/tests/service/GTK shell absent. Active operational docs use current paths and mark historical GTK evidence. No migration duplicate remains in production; final informational ledger cleanup is7.3. | PASS; no full live parity claim. |

**Evidence:** Neo affected238 pass, import/parked41 pass and final explicit combined production+parked run **897 passed/1 skipped/17 subtests18.56s**;35 parked tests are intentionally outside default discovery and preserved in that explicit run. Final lintPASS11:51:57; no unchanged suite repeated by QA. Final scratch wheel `/tmp/sayso-qt-final-boundary.eVL0Vw/build/package/sayso-0.7.0-py3-none-any.whl`,132214 bytes, SHA256 `76bb23c2513422be85ebdee1f6034d47104a74d9a41b351e11f7e56030d4e5d8`; QA independently rechecked bytes/count/exclusions. No native owner resource, real app/model/device/config, installation or release action.

**Handoff:** Switch final import/fixture/package review then Morpheus7.3 ledger/review. Source construction is automated-verified; actual desktop/model/platform checks remain explicitly “built, not tried.”

## Neutral presentation refinement — 2026-12-12

**QA verdict: PASS for the accepted state/action boundary.** One plain presenter and thin QObject adapter; existing Widgets are the actual consumer. SettingsDraft unchanged; Material preview, new frontend, list model and transport work remain deferred. No production changes by QA or unchanged full rerun.

| Check | Evidence / result |
|---|---|
| Toolkit-neutral state/actions | Fresh interpreter imports presentation with Qt/gi forbidden. Frozen state nests frozen core Result/view values; projection contains only current state, not history/session/jobs. Core owns passage key/private/can_choose decisions. Explicit commands forward to existing core; copy/choose accept current ID+revision, never frontend answer text. Plain tests cover stale passage, unknown result, private/closed actions and immediate host CopyIntent. PASS. |
| Thin Qt binding and current UI | Read-only QVariantMap copy of plain state plus level; NOTIFY only for changed state, separate80ms meter tick/250ms core timer, explicit Slots and host clipboard. Real QQml binding/slot test sees changed title and stable signal count on unchanged refresh. Existing production Widgets consume this same adapter; prior real-core UI/selection/geometry/privacy tests retained. PASS. |
| Private transition/quit/late effects | QA extended the existing real QML test: private transition clears bound transcript/recovery text and refuses stale copy/choice; later public passage binds again; close clears text/stops timers, all late copy/choose/recovery/toggle/automatic-correction paths preserve sentinel clipboard and do not call core choice. Native-process barriers remain on core/UI fixtures. PASS. |

**Validation:** Neo full production894 passed/1 skipped/17 subtests17.81s; focused UI67 pass and final presenter/QML/core-privacy54 pass retained separately. After QA's strengthened adapter assertions, `bobp make test ARGS='-q tests/test_qt_presentation.py'`: **2 passed0.59s**; lint **PASS00:06:55**, diff clean. Test data/core/runtime fake, QQml engine only a synthetic binding consumer and clipboard offscreen. No real provider/config/IBus/audio/live app action. Running PID178096 and preserved `build/live-run-21251.out` were not touched.

**Next:** Switch privacy/late-intent boundary review, then Morpheus KISS/DRY review. Reusable presentation does not claim the Qt-backed runtime is headless; no Material preview runnable claim.

## Direct production Material replacement — 2026-12-12

**QA verdict: PASS for production source, retained automated coverage and package.** This supersedes the earlier Widgets/paused-preview state: one real QGuiApplication/QQmlApplicationEngine loads Main/Settings/DiffView from the package, using the existing runtime and plain presenter. Eight Widgets modules and the fake preview/targets are deleted. SettingsEditor delegates to the existing SettingsDraft; ComparisonModel and DiffDocument serve actual QML consumers. No parallel frontend or fake production runtime remains.

Reviewed migrated real-core cleanup, prompt/fix/recovery, private/stale/late choice/copy, stable comparison/selection/drag, Settings Save/Cancel/Enter/Escape/reveal/restore and DPR2 coverage. QA restored the existing control-binding test to emit actual Main.qml switch/combo signals rather than call presenter methods directly: **1 passed,19 deselected,0.64s**; lint **PASS00:47:46**. No production changes or broad repeat by QA. Earlier Widget-specific buddy/QSS assertions are historical; native keyboard/accessibility and visual acceptance remain owner checks, not inferred from suite counts.

Neo final full **892 passed/1 skipped/17 subtests24.86s** and lintPASS00:46:35 remain separate evidence. The initial deferred-socket ownership crash was fixed by disconnecting capturing callbacks before deleteLater, with19 affected checks and the final full run green; fixture deferred-delete flushing is retained. No unresolved automated coverage blocker found.

QA independently checked Tank's final wheel `/tmp/sayso-production-material.sTdIds/build/package/sayso-0.7.0-py3-none-any.whl`: **135582bytes,89 entries,all78 Python modules +3 QML files exactly match source**; console entry correct, retired Widgets/preview/spikes/tests/service absent. SHA256 `27207d3d62f81f8ea7863de42a9c92913ae534a99ee94392d500c33edb4e6514`. Parent reports actual Material launch PID197197 with no QML errors; QA did not manipulate that app or preserved `build/live-run-24211.out`, owner config, devices, input or providers. No installation/release claim.

**Next:** Switch boundary review then Morpheus KISS/DRY. Actual dictation/target-app, native accessibility and installed desktop acceptance remain separate.
