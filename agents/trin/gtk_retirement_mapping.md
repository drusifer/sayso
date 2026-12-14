# GTK retirement contract map — 2026-12-10

Read-only source audit by Trin before Neo's Qt-only source cutover. Owner explicitly rejects GTK work/fallback. This map preserves behavioral requirements, not GTK implementation or an obligation to keep deleted widgets runnable. No application/test files changed or tests executed by this audit.

**Disposition:** remove obsolete GTK widgets and their widget-specific test machinery now; retain independent core/native tests. Extract cheap mixed-file core assertions to existing core/Qt tests. Missing Qt screens are openly pending Phases 4/5; deleting their GTK tests does not establish replacement coverage or full parity.

## Mixed files: preserve core assertions

| Old tests | Retain / rehome | Qt-only status before Phase 2a |
|---|---|---|
| `test_settings.py::TestRulesFile` (2) | Retain these exact behavior checks, temp-file base and non-GUI imports; delete Gtk/Adw/SettingsWindow imports. Rules overrides preserve immutable guard prompt, mode0600, restoring default removes override, unreadable/oversize rejected. | Pure file/core tests; not obsolete. |
| `test_actions.py::TestNotice::test_messages` | Import `controller.notice` directly; keep initial/no-change suppression, Mic on/off, error visibility and hold-mode suppression checks. | Shared controller owns behavior already; no Gio/GTK needed for this test. |
| `test_actions.py::TestActions` (3) | Remove obsolete Gio action-map class once `actions.py` is gone. Shared controller tests already cover hold cannot start, refresh deltas and stop rule; retain ordinary toggle call and connected-state delta assertions there or bridge/Qt tests. | Remove Gio-specific action enumeration/state checks; controller/bridge are replacement seams. |
| `test_command_italics.py` first 11 tests (trigger parsing + Desk command_heard flow) | Retain all. Remove top-level Gtk/Adw/Gdk/Pango imports and GTK view/app imports; retain fake Desk helpers. These prove trigger match, partial corrections, plain ordinary dictation, no-request/error/next-session/choice behavior. | Core/IBus fake component coverage, not GTK tests. Do not delete this file wholesale. |
| `test_command_italics.py::test_the_view_styles_all_of_it_and_copies_plain_text` | Retire GTK text-tag inspection helper/test. Qt replacement should assert literal plain output, italic font while command flag true and normal after answer; copy remains literal. | Qt plain/read-only/copy test exists; font-transition assertion should be added to thin Qt tests. |
| `test_command_italics.py::test_the_app_passes_the_style_to_the_window` | Retire SaySoApp-specific call. Preserve binding through Qt session `command_heard` -> output font. | Qt Session currently forwards flag; add direct binding assertion if cheap, rather than recreate GTK app. |
| `test_main.py::TestWiring::test_fix_reads_the_memory_the_input_method_feeds` | Keep shared runtime composition assertion: CleanupMode.memory is the same object as IBusTextEntry/SaySoEngine.memory. Patch all native/model/sound factories and config paths. | Rewrite for `create_runtime`/Qt entry; not a GTK-only assertion. No actual close/restore helper. |
| `test_main.py::TestCommand` (3) | Preserve migration-copy ordering before reading config; `setup` only installs desktop parts and starts nothing; default invocation launches the Qt app and does not setup. | Rewrite entry expectation for main->Qt; never run actual startup or owner setup in test. |

## App lifecycle file: distinguish rules from toolkit plumbing

`test_app_lifecycle.py::TestCleanupNotices` contains six behavior checks on mocked app objects. Removing its GTK imports is easy, but it cannot continue invoking deleted `SaySoApp` methods. Rehome each contract below at the eventual shared controller/Qt session rather than keeping a GTK stub.

| Test | Required contract | Current Qt coverage / disposition |
|---|---|---|
| `test_background_cleanup_failure_notifies_once_and_can_repeat_next_passage` | Deduplicate cleanup error within passage; reset permits a new notification. P18/H3. | Shared neutral notifier work now; cleanup error lifecycle UI forwarding pending Phase 4. Preserve as explicit contract, not a passing Qt claim. |
| `test_a_settings_error_reaches_the_status_line_and_notifies_once` | Show settings error and notify once, P18/P28. | Settings UI absent: Phase 5 pending; don't delete the requirement with the old test. |
| `test_refresh_forwards_mode_and_what_was_said_to_window` | Correct cleanup/prompt/fix mode and spoken text reach view, P21/P24/P25. | Full cleanup view pending Phase 4. |
| `test_refresh_forwards_the_recovery_texts` | Old/unsent text remains available, P21/P25. | Phase 4 pending. |
| `test_a_removal_cut_off_by_quit_is_still_notified` | Existing `cleanup.quit_warning` is emitted on quit, P18/H6. | Core warning production retained; Qt quit-notification integration pending. H6 review must keep visibility of this gap. |
| `test_a_correction_is_written_to_the_clipboard` | Automatic paste-it-yourself correction preserves text and ignores late write after close, P26. | Qt correction callback integration pending Phase 4; copy-button-only test does not replace it. |

`TestAppLifecycle` six real-GTK tests retire with their `Gtk.init_check`, UUID app IDs, GLib polling, recursive button search and session-bus window checks:

| Old test | Replacement / pending |
|---|---|
| `test_quit_button_releases_window_bus_and_poll_callbacks` | Qt idempotent shutdown/timer-stop tests exist; bridge release tested. Need direct Qt window-close/last-window application lifecycle integration if not covered by source test. No GTK app needed. |
| `test_window_is_already_wide_when_it_opens_with_compare_on` | Compare initial sizing pending Phase 4/5, P27/P30. |
| `test_startup_gives_cleanup_the_clipboard` | Qt cleanup.on_correction callback setup pending Phase 4/P26. |
| `test_title_bar_close_quits_like_the_quit_button` | Thin Qt close signal -> same cleanup path. Existing signal teardown tests provide most resource evidence; assert actual window.close callback path once. |
| `test_shortcut_shutdown_failure_still_releases_dictation` | Shared `release_resources` and Qt finally teardown tests preserve independent release; keep test of each failure direction with fake resources. |
| `test_dictation_shutdown_failure_still_closes_window_and_shortcut` | Shared release independent of failure + `test_controller_flow` late model result and Qt cleanup tests retain most; avoid retaining GTK. Core CleanupMode.shutdown result discard remains protected. |

## `test_cleanup_window.py`: retire all GTK rendering; preserve these requirements

All 17 tests instantiate GTK widgets or inspect GTK action/CSS/layout internals. Safe to remove the file and its subprocess/Broadway/frame-clock mechanics when those widgets are removed. The “pending” rows below are acceptance gaps, not reasons to retain GTK.

| Old test suffix (`test_…`) | Shared requirement and existing replacement | Pending Qt coverage |
|---|---|---|
| `settings_and_quit_fit_default_window_without_scrolling` | P30; minimal Qt size exists. | Full controls fit/narrow window Phase 5. |
| `hold_mode_offers_only_a_relevant_mic_action` | P9/P10 shared `state_view`; controller/Qt hold test exists. | Real key interaction O1. |
| `mic_without_a_server_never_reads_mic_on` | P3/P4 controller setup/state tests; Qt show_state binds them. | Minimal Qt status/banner binding assertion if not yet explicit; desktop no-server O1. |
| `transcript_box_is_read_only_and_keeps_a_selection` | P5 Qt plain/read-only/copy test exists. | Preserve selection while unchanged; full replacement/append scroll assertions Phase 4. |
| `clicking_a_preview_chooses_its_text_but_selecting_does_not` | P22/P27; core choice/late-result rules retained by CleanupMode/Comparison tests. | Qt diff click vs drag Phase 4. |
| `cleanup_status_and_explicit_recovery` | P19/P21; core status/recovery tests retained. | Recovery controls/string binding Phase 4. |
| `prompt_mode_status_copy_answer_button_and_subtitle` | P24 core prompt mode tests retained. | Qt Copy answer/status/subtitle Phase 4. |
| `fix_offers_copy_correction_and_copy_what_i_said` | P25 core fix result tests retained. | Qt copy controls Phase 4. |
| `marked_changes_scroll_into_view_in_a_long_box` | P22 diff algorithm core tests retained. | Qt first-change viewport Phase 4. |
| `a_removal_offers_the_old_text_and_keeps_an_unsent_correction` | P25 core old/unsent result/uncertainty assertions retained. | Qt recovery display/copy Phase 4. |
| `transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append` | P5 Qt source has cursor-start/end rule. | Thin Qt cursor/scroll contract Phase 4; discard GTK animation wait. |
| `compare_prompt_boxes_render_plain_text_and_choose_without_dragging` | P24/P27 Comparison prompt mode/core selection retained. | Qt plain comparison cell + choose/selection behavior Phase 4. |
| `level_meter_colors_by_loudness_and_clears_when_off` | P15; `test_audio_level` retains RMS transform only. | Preserve/move SEGMENTS20/QUIET.28/GOOD.52/FALL.04 and labels; Qt rendering Phase 5. RMS test alone does not cover threshold/decay. |
| `model_dropdown_reports_only_the_users_choice` | P23 model-choice persistence tests retained. | Qt rendering must not emit selection changes Phase 4. |
| `each_model_comparison_is_shown_and_cleared` | P27 comparison run/clear/core tests retained. | Qt cell replacement/clear wiring Phase 4. |
| `picked_box_is_outlined_and_checkboxes_switch_models` | P27 chosen/picked/model-switch rules retained in core tests. | Qt star/outline/checkbox locked-choice binding Phase 4. |
| `real_cleanup_action_persists_and_is_independent` | P19 `test_cleanup_mode::test_preference_persists_independently_and_snapshots_session` retains actual preference contract. | Qt cleanup switch binding Phase 4; no GTK native action subprocess needed. |

## `test_settings.py::TestSettingsWindow`: eight contracts pending Qt settings

Remove GTK widget fixtures/class with SettingsWindow. Keep requirements below visible for Phase 5/P28; no Qt settings screen exists yet, so these are not covered merely because validation helpers have tests.

| Old test | Required Qt/core outcome |
|---|---|
| `save_writes_both_files` | Save writes names+rules only on explicit action, respects guard text and names format. |
| `a_file_that_cannot_be_read_is_never_replaced` | Invalid UTF-8 locks affected field and prevents overwrite. |
| `shows_the_server_and_models_in_use_and_saves_only_edits` | Correct legacy/default display, hidden password field; unchanged files not created; only edits saved. |
| `a_refused_value_is_reported_without_repeating_it` | Bad key error names field without echoing key; no writes. |
| `a_refused_save_writes_nothing_at_all` | Validate every field before writing any file, including model names. |
| `too_long_names_leave_every_other_file_unwritten` | Oversize names blocks rules/key writes too. |
| `an_unusable_address_in_the_file_is_not_silently_hidden` | Preserve/display existing invalid server value or explain; Save doesn't silently rewrite it. |
| `unreadable_server_and_model_files_are_locked` | Preserve invalid-byte files; UI edits cannot overwrite locked files. |

Retain `test_server_config`, `test_model_names`, `test_names`, `test_env_file` and the two rules-file tests. These validate underlying bounded I/O but not the future Save transaction across all fields. Extracting a shared validate-then-save operation in Phase 5 is preferable to reproducing rules inside widgets.

## Other boundaries to keep/change at cutover

- **Keep native IBus tests** (`test_ibus_engine`, `test_box_feed`, `test_field_replace`, `test_fix_uat`, `test_fix_bare_uat`) plus model/Dictation/CleanupMode tests. `gi`/IBus is required Linux adapter coverage, not GTK UI; fake field “UAT” remains synthetic.
- **Keep `test_audio_level`** (PCM/RMS). Retiring `level_meter.py` loses its pure rating/constants unless extracted or recorded as P15 requirements above.
- **Update `test_win_imports::test_the_linux_entry_point_loads_nothing_of_windows`**: its blanket PySide6 exclusion is obsolete. Keep Windows-backend exclusion; add/preserve Gtk/Gdk/Adw exclusion in Qt runtime boundary. `test_parity_imports` already checks Qt dependencies without GTK.
- **Retain `test_qt_preview`, `test_preview_bridge`, `test_restart`** while shared source startup uses the Gio owner bridge; alter names/imports if the preview entry becomes the sole app entry. Their ownership/refusal/signal contracts remain needed after GTK is gone.
- **Retiring legacy services** (`sounds.py`, `mic_name.py`, `actions.py`) is distinct from GTK rendering. Keep sound queue/dedup/max-pending/shutdown and device-name/default-change contracts in new neutral-service tests. Merely deleting `test_sounds`/`test_mic_name` is not service parity evidence.
- Preserve fake-process barriers from Phase1; composition tests must mock native restore/capture and model calls for the whole test lifetime.

## Summary for Neo and later QA

Immediate safe deletion: GTK-only widget/app classes, their rendering helpers and full `test_cleanup_window.py`; their framework-specific assertions are obsolete. Immediate retention/extraction: two rules-file tests, notice behavior, 11 command/Desk tests, four composition/CLI tests, and shared lifecycle/teardown contracts. Core models/memory/native/privacy tests stay intact. Cleanup/settings/compare/meter/automatic correction and some notification forwarding remain **Qt parity pending**, explicitly mapped above; do not claim full Linux parity from the source cutover or a smaller green suite.

## Observed cutover audit — Phase 2a + slice Q

Trin inspected the completed Qt-only tree after Neo handoff and QA's targeted fix checks:

- `test_settings.py` retains both `TestRulesFile` cases without Gtk imports. The eight SettingsWindow cases are retired; their Phase 5 requirements above remain pending.
- `test_command_italics.py` retains all eleven core/Desk tests. Thin Qt `test_output_is_plain_readonly_copyable_and_italic_flag_tracks_command` replaces the GTK styling/copy check; Qt Session flag forwarding is exercised by its cleanup-notice/command test.
- `test_actions.py` retains the entire notice decision matrix, importing `controller.notice`. Gio action-map construction tests are retired; shared controller and Qt hold/toggle/refresh tests remain.
- `test_main.py` retains all four original behavioral/composition contracts and adds a direct main->single Qt entry assertion. Native services/entry factories and configuration paths are mocked. It does not start the real app.
- `test_app_lifecycle.py` is removed. Its failure-to-release contracts are represented by shared `release_resources`, Runtime.close and thin Qt shutdown/startup-failure tests. Correction clipboard hookup and no late write after close now have direct Qt tests. Cleanup error reset and once-only settings notice are covered in Qt Session + neutral notifier tests; quit warning is passed to `notifications.close(final_warning=...)`. Toolkit-free `test_cleanup_view` preserves mode/said/old/unsent/warning data, while full recovery/control rendering is still Phase 4.
- All 17 GTK rendering tests and their GTK frame-clock/subprocess machinery are removed with the shell. Core CleanupMode/Comparison/model-choice/native privacy tests remain. Minimal Qt state/plain output bindings exist; full diff/model/compare/recovery widgets, settings screen, meter/theme/accessibility remain pending.
- Meter constants/labels moved to toolkit-free `audio_level` as public data: SEGMENTS20/FALL.04/QUIET.28/GOOD.52. The PCM loudness test remains. This preserves the specification data; it does not establish a working Qt meter.
- `test_win_imports` now excludes Windows backend and Gtk/Gdk/Adw without banning PySide6. `test_parity_imports` blocks GTK in Qt dependency imports. The legacy preview bridge/restart modules/tests are removed rather than maintained. `test_startup_guard` replaces their source-launch concern with a read-only NameHasOwner/NO_AUTO_START/1s/refusal check; shared instance/verb behavior remains Phase 2b.
- Old paplay/pactl service tests are removed with their implementations. Replacement buffer/audio/fake-device/queue/Qt-player/notifier tests establish the new neutral boundaries; actual capture, device switching, sound playback and notifications on the desktop remain O2.
- Three temporary `V105` annotations are narrow deferred Qt controls (`CleanupMode.set_model`, `.choose`, `Comparison.set_model_on`, Phase 4). Public file/diff/meter APIs use `__all__` rather than dummy usage. Do not interpret static-analysis cleanliness as completed controls.

**Conclusion:** source is Qt-only and no compatibility shell is needed. Retained core behavior is represented at the appropriate layer. Reduced full-suite count (752 passing before subsequent targeted additions) reflects intentional GTK retirement, not completed Linux parity. Phase 4/5/6 and owner checks remain explicit. No requirement to restore GTK tests.

## Phase 4 follow-through — 2026-12-11

Main-window gaps above now map to actual production Qt tests in `test_qt_cleanup.py`: controls/preference persistence + current-session snapshot; literal diff formats/first-change scroll; click-versus-drag/selection retention; mode recovery/copy labels; real cleanup/prompt context/manual recovery; real fix without model and automatic clipboard; no-edit/moved/private/overflow/stream/model outcomes; two-column locked model/pick/choice/check/copy/clear; stale primary and private late comparison rejection. Existing native replacement/privacy core cases remain.

Transcript prefix-preserving replacement has a dedicated top-scroll regression. The obsolete standalone Qt smoke is deleted; actual screen fixture asserts offscreen and DiffText QTest gestures/processEvents exercise live Qt event processing. Three V105 control wiring exceptions are retired by real callers. Final QA affected24 pass0.69s and lintPASS; no production source edit by QA.

Remaining gaps: SettingsWindow's eight Save/validation/locking cases and overall fit/layout/theme/meter/accessibility belong to Phase5. Real external target replacement and unfocused clipboard O4 are unverified. Phase4 main-window synthetic acceptance does not close those requirements.

## Phase 5 follow-through — 2026-12-11

Old SettingsWindow eight contracts now map to draft temp-file validation/only-edits/legacy-key/non-echo/invalid-saved-server/preflight and all-four-locked-edit tests plus actual Qt reveal/keyboard/restore/buddy/locked-editor/reopen checks. Pure rules-file cases retained. Atomic multi-file writes on filesystem errors are not promised.

Old meter threshold/colour/fall/off binding now maps to pure meter_state and real Qt20-segment/offline-level/default-name cases. QA caught the250ms cadence mismatch and supplied red; Neo restored separate80ms meter-only timer, retained250ms controller poll and stopped both onclose. Theme/focus/tab/narrow-no-horizontal-scroll and existing comparison width cover synthetic layout bindings. Prototype/18PNGs removed after shared theme extraction.

QA gate evidence: settings/meter21 pass0.70s after cadence fix; added four locked-edit cases pass and error-match recheck4 pass0.43s; final lintPASS11:23:50. Actual GNOME scheme/scaling/screen-reader/keyboard and O4 external focus/clipboard remain owner checks. GTK retirement contract mapping is synthetically complete for built screens; installed delivery is Phase6 and live parity remains unverified.

## Phase 7 final boundary — 2026-12-11

Mapped core/Qt/native tests are retained after final Linux package moves; native helper argv and both restoration barriers use `sayso.linux` paths. Probe/trial/test/guide moved outside the app with35 synthetic cases still explicitly run; default discovery intentionally excludes the parked probe. Final combined897 pass/1 skip/17 subtests and lint retained as evidence, not rerun by QA. Final wheel contains all77 current modules byte-for-byte and excludes root compatibility modules/GTK shell/legacy service/spikes/tests/trial. No GTK test maintenance/fallback. Owner O1–O6 remain unverified; mapping completion is not native-desktop parity acceptance.
