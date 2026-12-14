# Oracle State

## Context
- Sprint6 source is Qt-only, DRY/KISS, no GTK fallback. Phase0-5 source/synthetic gates approved; real desktop O1-O6 remain pending.
- Oracle owns docs only. Neo Phase6.1 source setup/shortcut/autostart; Tank6.2 tooling/SDLC.
- README/USER_GUIDE updated 2026-12-11 for Qt dependencies (GObject/IBus system bindings, no GTK/Pulse commands), fixed CLI verbs/help, receipt vs microphone status, source-only run/preview, explicit install/setup/upgrade, oldservice removal, configformats/modes preserved and ~400MB runtime. Existing feature/privacy limits retained. Published version may differ from unreleased checkout.
- Source facts inspected: cli.py fixed show/toggle/hold-to-talk/quit plus setup, --background; AppSession hold-to-talk toggles choice. Main source invokes Qt and prior config migration.
- Neo confirmed intended setup exact: refuse live oldowner read-only beforewrites, quote installedsayso desktop+toggle shortcut, hold autostart installedsayso --background, no source-run autostart management or formatmigration change.
- Flagged main.setup copy_config-before-guard ordering to Neo for implementation correction; no app edits by Oracle.

## Current Task
**Latest groom (2026-12-14, main a67db2f): COMPLETE.** Updated README, USER_GUIDE, ARCH, DECISIONS (ADR0021/22 status +0023 actual QML consumers), QML_PRESENTATION, TEST_STRATEGY metadata/environment, active sprint parity status. Current native font/accent/regular-text UX acceptance is separated from exhaustive native acceptance; pre-UX wheel proof labeled historical. Archive/releases/old sprint evidence left dated. Sourcechecked CLI/manifest/QML/session/presenter/native Gio-Pango preferences/tests, no app calls. No deleted Widgets or preview launch paths in active module/CLI tables; unsupported old gapplication note intentionally retained.
- Checks:18 active/onboarding local Markdown targets all resolve; consolidated sprint6 security anchors resolve; no live docs/task/README rubric blocks. README→AGENTS→BOB_AGENTS→skills/templates paths resolve. No OBJECTIVES/MINDMAP or bobp/templates source tree here. bobp diff . finds ONLY intentional generated sec skill drift; preserved without regeneration/external repo sync. No source/build/dependency/task changes or tests/commit/push.
- Tank separately edited SDLC only; doc-inspection SDLC rubric PASS TRUE=S WHOLE=A CLEAN=A CLASS=S CHECK=A GAPS=S, not fresh rebuild conformance. Existing decision changes remain supported by source/gates; no new decision invented. Grooming Gate: ACCURACY=S USABILITY=S CONSISTENCY=S SYNC=A (intentional sec-skill drift, no mirror source tree). No documentation blocker. Diff check clean; source idle. Parent handles Bob checkpoint and any commit request.

**Latest production-doc cleanup (2026-12-12):** README/USER_GUIDE now name Qt Quick Material Dense and only make run (removed preview alias). Active ARCH module map uses actual QML/presentation/settings-editor/diff-document source, not deleted Widgets files. Current parity design shape/window/main/build descriptions match Quick and implemented procio; pre-Quick phase counts/theme/gates explicitly historical. No new report/plan, source/build/task edits or tests/live action. Diff check clean.

**Latest (2026-12-12):** recorded one concise durable KISS/DRY lesson in docs/LESSONS.md at owner's explicit learn request: abstraction requires concrete present justification; direct implementation otherwise; deletion/unused-path/prototype cleanup part of done; no speculative frameworks/compatibility layers/parallel UIs, one behavior authority. No policy/skill/template/source/build/task changes. Diff check only; no tests needed for prose. Parent propagates standing lesson to Bob/Neo/Morpheus.

**Phase7 operational reference audit (2026-12-11):** complete. README/guide have no moved Python import references. Updated active docs/ARCH.md module map from deleted GTK/actions/widgets/restart to Qt/session/instance/settings/audio APIs, moved native module references to linux/, main-thread wording to Qt, and labeled historical GTK evidence as historical (not live Qt acceptance). Updated parity architecture's parked Windows probe paths/entry to spikes/windows_trial and its README. Historical Windows sprint plans/UAT evidence left as history. Neo owns the actual parked guide/test move and entry fixes. No source/build/task edits, no tests/live actions. Diff check clean.

**Status:** Phase6.3 complete. Rechecked main/cli/Linux desktop setup/runtime source after Neo's implementation: owner guard precedes migration/writes; installed path commands quote executable, toggle/--background fixed args; no service packaging or D-Bus activation; source runtime has no installed-autostart callback. README/guide match. Own task row marked done.
- README.md and docs/USER_GUIDE.md edited; git diff --check clean; searched obsolete gapplication/paplay/GTK claims and retained only explicit unsupported-command or nofallback/historical removal notes.
- No tests or live/setup/install actions. No build/SDLC/application changes, no commit/push.
- Earlier Oracle rename/groom work preserved; no chat archive/report invoked.

## Next Steps
0. This requested groom is complete. Return to parent; no automatic tests, launch, install, commit or push. Current accepted source a67db2f; docs-only grooming now dirty. Intentional sec skill modification must not be overwritten by a sync command.
1. Parent routes Phase6 independent gates;6.3 is source-verified complete. If runtime contracts change during review, update corresponding guide wording.
2. Parent routes Phase6 QA/security/lead. Do not claim actual installed upgrade/login/runtime tested; O1-O6 remain pending.
3. Sprint close groom/report is separate task; do not archive CHAT now.
