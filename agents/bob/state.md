# Bob state

## Context
- **Delivery authorization (2026-12-14):** Owner requested “commit and push please” after UX acceptance and review consolidation. Commit the completed working-tree migration/docs/tests and push main to origin; preserve stash@{0}. No install, release/tag or new platform work requested. The status snapshot below is historical pre-commit evidence; use git status/log for current delivery state.
- **Security review organization (owner request2026-12-14):** One review Markdown per sprint, append dated design/phase/re-check sections. Current single record: agents/switch/reviews/sprint6.md (12 original review bodies preserved plus Material state/chat history). Separate phase files deleted; task.md and sprint architecture/parked-plan links now target section anchors. Other sprints and individual findings unchanged. Rule persisted in agents/switch/state.md and local .agents/skills/sec/SKILL.md output contract; the latter is Git-ignored/generated, so preserve the tracked state rule across regeneration. No new security assessment/scans/risk decisions.
- **Owner principles:** KISS and DRY. “The work isn't done when there is nothing left to add. It's done when there is nothing left to remove.” Abstractions require a present consumer, necessary boundary or demonstrated duplication. Remove superseded code in the same change. Durable lesson: docs/LESSONS.md.
- **UX baseline accepted:** Owner said “great it looks good” after the December 14 bold, vertical-spacing and label-to-box corrections. Preserve this layout. Use the original GTK screenshots as the design authority; no more arbitrary restyling. Owner has a high UX bar and explicitly requires system fonts.
- **Only production frontend:** Qt Quick Controls Material Dense, in sayso/ui/qml/Main.qml, Settings.qml and DiffView.qml. No GTK runtime/fallback, QWidget frontend, custom-painted controls/QSS, prototype, parallel frontend or speculative pywebview/Tauri/TUI implementation. Owner considered pywebview but chose finishing the current approach.
- **Accepted typography:** System font family/size, regular body/control/helper text and no explicit bold QML bindings. Current sayso/ui/app.py _appearance normalizes weight and removes the fixed wght variable axis; preserve this accepted fix. Earlier full-weight700 proofs are historical and must not be restored blindly. sayso/linux/startup.py reads native font and nine GNOME accent values through existing Gio/Pango, without writing settings. Current native accent is yellow/gold; neutral canvas/header, white grouped preferences card, muted instructions.
- **Reference screenshots:** Wide GTK: /var/home/drusifer/.t3/userdata/attachments/06dc4097-ee97-4d5a-a7a1-68c03a750044-2ff126e3-843b-4a95-a3eb-d954979f7777.png. Narrow GTK: /var/home/drusifer/.t3/userdata/attachments/1a98cbb0-e827-47b7-a816-235bcc6e51cd-9178ee1e-eb48-459e-a500-023b6f30a347.png. Latest owner pre-gap screenshot: /var/home/drusifer/.t3/userdata/attachments/e8a76eaf-d7ae-47ee-9965-9810bdc1327f-8a423e41-8dbe-4047-b384-5ff0e92b9cd9.png. Acceptance came after the gap fix.
- **Composition:** Horizontal stock symbolic mic/status; preference titles/subtitles left and switches right; inline model selector that stacks only when text needs room; two equal comparison columns with compact model/summary/copy headers and expandable framed answers. Waiting and result states retain stable answer bodies. Recovery/status precedes Output. Safe overflow remains for long messages and large text.
- **Shared authority:** sayso/presentation.py has toolkit-neutral immutable projections/explicit commands/CopyIntent. Existing controller/domain/settings remain authoritative. sayso/ui/presentation.py is the thin Qt adapter; stable comparison rows preserve selection; SettingsEditor wraps SettingsDraft; DiffDocument inserts literal text. Copy/choose resolves core payload by ID+revision with stale/private/closed guards. No generic event bus/framework.
- **Removed:** GTK and retired Widgets UI modules, painted mic/QSS helpers, fake Material preview/spike path and obsolete targets/aliases. Parked Windows trial remains outside shipped app. Linux parity was the authorized priority; Windows/macOS work is not the next inferred task.
- **Launch:** One command, bobp make run. Task performs bounded graceful known-owner release via sayso.linux.dev_run, then sayso.main. No installation, forced kill or hidden service activation. Original legacy hidden --gapplication-service was explicitly killed earlier. Missing IPC endpoint lets ordinary owner acquisition repair stale locks.
- **Logging pitfall:** bobp make uses a single build/build.out. NEVER rename it while a wrapper is active: root did so and caused its completion tail to raise FileNotFoundError. Copy snapshots instead and coordinate builds; stale background notifications can refer to previous runs. Do not infer a crash or a running app from wrapper output alone.
- **Rendering pitfall:** Offscreen software lacks desktop icon paths and Material shadow effects, yielding missing mic/card and transparent-looking dialog captures. Native Wayland/OpenGL fixture renders proved the actual appearance; temporary render/export toggles were deleted. Smith compared native captures against GTK references; source-only review is not visual acceptance.
- **Test isolation:** Never trigger real mic/provider/clipboard/input-method changes for fixtures. Earlier tests could spawn IBus restore helpers; historical effect was UNKNOWN and disclosed. Popen barriers now isolate controller/field replacement fixtures. No compensating owner input-method changes.
- **Protocol:** Main is conductor; delegate persona implementation/review work, no nesting. Init done this session; on fresh session follow AGENTS.md, agents/BOB_AGENTS.md and init skill. via unavailable; use rg/read. Routine/trivial build decisions delegated to Tank; no trivial permission questions.
- **Workspace:** main, large uncommitted migration plus pre-existing work. No commit/push/install/release authorized. Preserve every unrelated change and stash@{0}: “On main: Output text shows only the latest dictation (not committed)”. No checkout/reset/stash application inferred. Exact git-status snapshot at checkpoint (169 entries; untracked directories shown as Git reports them):

```text
 M Makefile
 M README.md
 M Taskfile.yml
 M agents/CHAT.diagram.md
 M agents/CHAT.md
 M agents/bob/state.md
 M agents/cypher/state.md
 M agents/morpheus/state.md
 M agents/mouse/sprint_log.md
 M agents/mouse/state.md
 M agents/neo/state.md
 M agents/oracle/state.md
 M agents/smith/state.md
 M agents/switch/findings/2026-12-05-python-deps-unaudited.md
 M agents/switch/state.md
 M agents/tank/state.md
 M agents/trin/state.md
 M docs/ARCH.md
 M docs/DECISIONS.md
 M docs/LESSONS.md
 M docs/SDLC.md
 M docs/USER_GUIDE.md
 M pyproject.toml
 M sayso/__init__.py
 M sayso/acp_transport.py
 D sayso/actions.py
 D sayso/app.py
 M sayso/audio_level.py
 M sayso/cleanup.py
 M sayso/cleanup_mode.py
 M sayso/codex_server.py
 D sayso/compare_pane.py
 M sayso/comparison.py
 M sayso/data/io.github.drusifer.SaySo.desktop
 D sayso/data/io.github.drusifer.SaySo.service
 D sayso/desktop_setup.py
 D sayso/diff_view.py
 D sayso/field_replace.py
 D sayso/fields.py
 M sayso/fix_delivery.py
 D sayso/former_name.py
 D sayso/ibus_engine.py
 D sayso/ibus_restore.py
 D sayso/level_meter.py
 M sayso/main.py
 D sayso/mic_name.py
 M sayso/model_names.py
 M sayso/names.py
 M sayso/other_models.py
 D sayso/portal_shortcut.py
 D sayso/restart.py
 M sayso/rules_file.py
 M sayso/server_config.py
 D sayso/settings_window.py
 D sayso/shortcut.py
 D sayso/sounds.py
 M sayso/stt_stream.py
 M sayso/talk_mode.py
 D sayso/text_box.py
 M sayso/text_diff.py
 D sayso/transcript_view.py
 D sayso/window.py
 M task.md
 M tests/conftest.py
 M tests/fakes.py
 M tests/test_actions.py
 D tests/test_app_lifecycle.py
 M tests/test_best_cleanup.py
 M tests/test_box_feed.py
 M tests/test_cleanup_mode.py
 D tests/test_cleanup_window.py
 M tests/test_codex_server.py
 M tests/test_command_italics.py
 M tests/test_comparison.py
 M tests/test_desktop_setup.py
 M tests/test_field_replace.py
 M tests/test_fix_bare_uat.py
 M tests/test_fix_session.py
 M tests/test_fix_uat.py
 M tests/test_former_name.py
 M tests/test_ibus_engine.py
 M tests/test_main.py
 D tests/test_mic_name.py
 M tests/test_names.py
 D tests/test_restart.py
 M tests/test_settings.py
 M tests/test_shortcut.py
 D tests/test_sounds.py
 M tests/test_stt_stream.py
 M tests/test_talk_mode.py
?? agents/morpheus/review_sprint6_parity_phase1.md
?? agents/morpheus/review_sprint6_parity_phase2a_q.md
?? agents/morpheus/review_sprint6_parity_phase2b.md
?? agents/neo/phase1_parity.md
?? agents/neo/phase2a_qt_cutover.md
?? agents/neo/phase2b_commands.md
?? agents/neo/phase3_seams.md
?? agents/neo/phase4_main_window.md
?? agents/neo/phase5_settings_meter.md
?? agents/neo/phase6_desktop_source.md
?? agents/neo/phase7_retirement.md
?? agents/smith/review_sprint6_parity.md
?? agents/switch/findings/2026-12-10-win-late-words-follow-focus.md
?? agents/switch/findings/2026-12-10-win-password-probe-silence.md
?? agents/switch/reviews/sprint6.md
?? agents/trin/gtk_retirement_mapping.md
?? agents/trin/test_pyramid_sprint6.md
?? docs/architecture/
?? docs/sprints/ARCH_SPRINT6.md
?? docs/sprints/ARCH_SPRINT6_PARITY.md
?? docs/sprints/TASK_SPRINT5.md
?? docs/sprints/TASK_SPRINT6_WINDOWS_PARKED.md
?? docs/sprints/UAT_PLAN_SPRINT6.md
?? docs/sprints/UAT_PLAN_SPRINT6_PARITY.md
?? docs/sprints/USER_STORIES_SPRINT6.md
?? sayso/capture_buffer.py
?? sayso/cleanup_view.py
?? sayso/cli.py
?? sayso/command_protocol.py
?? sayso/controller.py
?? sayso/cue_queue.py
?? sayso/linux/
?? sayso/notification_text.py
?? sayso/presentation.py
?? sayso/replacement.py
?? sayso/runtime.py
?? sayso/settings.py
?? sayso/sound_cues.py
?? sayso/startup_error.py
?? sayso/system/
?? sayso/ui/
?? sayso/win/
?? spikes/
?? tests/fake_windows.py
?? tests/quick_helpers.py
?? tests/test_activation.py
?? tests/test_capture_buffer.py
?? tests/test_cleanup_ports.py
?? tests/test_cleanup_view.py
?? tests/test_cli.py
?? tests/test_command_protocol.py
?? tests/test_controller.py
?? tests/test_controller_flow.py
?? tests/test_dev_run.py
?? tests/test_import_boundaries.py
?? tests/test_instance.py
?? tests/test_instance_owner.py
?? tests/test_launch.py
?? tests/test_notifications.py
?? tests/test_parity_imports.py
?? tests/test_paths.py
?? tests/test_presentation.py
?? tests/test_procio.py
?? tests/test_qt_app.py
?? tests/test_qt_audio.py
?? tests/test_qt_cleanup.py
?? tests/test_qt_desktop_upgrade.py
?? tests/test_qt_layout.py
?? tests/test_qt_meter_theme.py
?? tests/test_qt_preferences_geometry.py
?? tests/test_qt_presentation.py
?? tests/test_qt_settings.py
?? tests/test_qt_sounds.py
?? tests/test_quick_ui.py
?? tests/test_settings_draft.py
?? tests/test_startup_guard.py
?? tests/test_win_imports.py
?? tests/test_win_keys.py
?? tests/test_win_native.py
```

## Current Task
- **Status:** Complete; UX accepted and Sprint6 security reviews consolidated. Checkpoint saved for context clear.
- **Assigned to:** Bob (conductor); Neo and Switch completed their tasks and are idle.
- **Started:** 2026-12-10; final accepted UI corrections 2026-12-14.
- **Description:** Linux Qt parity/accepted GTK-reference UX, followed by owner-requested review consolidation and context-clear checkpoint.
- **Progress:**
  - [x] Production Material frontend and shared presentation/core boundary.
  - [x] Remove superseded UI/prototype code.
  - [x] Match original screenshot composition and native accent/font family/size.
  - [x] Remove all nine remaining explicit bold overrides in Main/Settings.
  - [x] Reduce controls gaps18→8, top/bottom padding→8, preference gaps→4/vertical padding→8.
  - [x] Prove normal hold/four-model UI with Output and two-line status fits 1180×840 and 1000×740 at12pt regular, without hiding overflow.
  - [x] Fix actual label-to-border gap29.5→6px: compact stock headers grow with font; tight Output header/body grouping; topInset0 on externally labelled read-only TextAreas. Preserve waiting/result/copy shown/hidden geometry.
  - [x] Owner acceptance: “great it looks good.”
  - [x] Consolidate12 Sprint6 reviews into one chronological Markdown; verify preserved bodies/verdicts/anchors, remove oldfiles and update active references. No application tests needed for this documentation move.
  - [x] Persist append-per-sprint rule and refresh exact dirty-worktree checkpoint.
- **Latest validation:** 18 affected geometry/Quick UI tests passed in10.95s; lint passed2026-12-14 14:30:08; diff check clean. Existing tests/test_qt_preferences_geometry.py checks actual background-border gaps, regular normal-state fit, DPR2/fonts12/18/narrow/wide/short windows and long recovery reachability. tests/test_quick_ui.py protects native font/diff/Settings/control interactions.
- **Earlier evidence (historical):** Full migration regression892 passed/1 skipped/17 subtests in24.86s; later72 affected checks passed before final focused changes. IPC deferred-delete crash fixed by disconnecting callbacks before deleteLater. QA/security/architecture reviews passed at migration stage. Do not present old full-suite/package results as exact latest UI validation.
- **Package:** /tmp/sayso-material-final.2UB34P/build/package/sayso-0.7.0-py3-none-any.whl predates subsequent UI/font/spacing changes and is stale. No package rebuild/install requested.
- **Last actual launch:** bobp make run2026-12-14 14:30:39, PID53269/session85350; portal bound14:30:40, no QML startup errors. Owner then dictated; logs show model completion, Jev selection and cleanup applied successfully. Command later exited0. Checkpoint process check found no sayso.main process, and no root command session remains active. Do not automatically restart.
- **Acceptance limits:** Owner has visually accepted and personally exercised dictation/comparison. Full native focus/typing/clipboard/accessibility/upgrade acceptance O1–O6 is not exhaustively certified.
- **Blockers:** None.
- **Consultations:** Neo implementation complete; Smith native-render visual review clear at GTK-reference stage, followed by owner acceptance of final refinements. Switch verified all original bodies/verdicts and active references during consolidation. No pending review or Oracle consultation.

## Next Steps
1. On cold start, read AGENTS.md, .agents/skills/init/SKILL.md, agents/BOB_AGENTS.md, this file and the last10–20 messages of agents/CHAT.md. Complete init once; do not run tests merely to resume.
2. **Immediate next action:** None; wait for the owner's next request. Preserve the accepted UX baseline. Do not reopen styling/toolkit investigations, start Windows work, rebuild packages or relaunch automatically.
3. For a reported UI issue, inspect the owner's screenshot and relevant Main.qml/Settings.qml/DiffView.qml first; make the smallest production fix with Neo. Inspect actual rendered appearance when meaningful. No broad redesign, custom controls or extra abstraction.
4. Validate only changed behavior. Relevant command when changes justify it: bobp make test ARGS="-q tests/test_qt_preferences_geometry.py tests/test_quick_ui.py". Run bobp make lint when appropriate. Do not repeat the historical full suite without integration changes or unresolved concern.
5. If live launch is requested/appropriate to a new UI task, use bobp make run, inspect build/build.out and actual process/portal startup. Do not rename an active wrapper log. Do not trigger mic/provider calls or alter native settings yourself.
6. Inspect git status and stash before any source operation; the169-entry snapshot above is intentionally uncommitted. No commit/push/install/release until requested.
7. For future Switch sprint work, append to agents/switch/reviews/sprint<N>.md using dated sections; do not create separate phase documents. Current Sprint6 anchors are linked from task.md.
- **Waiting on:** Owner's next task.
- **Planned work:** None.

---
*Last updated: 2026-12-14, prep-clear after owner acceptance and Sprint6 review consolidation.*
