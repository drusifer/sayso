# Tank State

## Context
- 2026-12-10 `*devops bootstrap` (Sprint 6 Phase 0), uncommitted on 47ff811: Windows deps with
  markers/bounds, PySide6 in `dev`, `sayso.win` packaged, `tests/test_qt_smoke.py`, conftest
  forces `QT_QPA_PLATFORM=offscreen`, `docs/SDLC.md` edited (needs user approval).
- Evidence: distclean, then `PYTHONNOUSERSITE=1` setup/test/lint pass; 700 passed, 1 skipped,
  93%; displayless run 668 passed, 33 skipped. PySide6 6.12.1 (abi3) on Python 3.15.2. Linux
  resolve unchanged (20 packages). Qt needs no new OS package.
- Real-GTK tests without windows on the desktop: `gtk4-broadwayd` on 127.0.0.1 with a private
  `XDG_RUNTIME_DIR`, Playwright `chrome-headless-shell --window-size=1920,1080` as its client
  (else 4 frame-clock/size tests fail), and a session bus address (no `dbus-daemon` here;
  without a bus 5 lifecycle tests fail).
- `bobp make distclean` raises FileNotFoundError after succeeding (known); it also deletes
  `build/ux-default.png` (backed up and restored this time).
- Old, not fixed: SDLC still says `nerd_dock` / `~/.config/nerd-dock` / `pi-patch` in places
  (e.g. `run` row: `python -m nerd_dock.main`), and has a "Nerd-Dock" title.
- 2026-12-09 Sprint 5 re-close sdlc-check: CONFORMS (589 passed, 1 skipped).

## Current Task
**FINAL hardened wheel refresh (2026-12-12 00:52):** Root's one Main.qml microphone-name
Text.PlainText hardening required updated artifact. Existing package target in fresh
scratch `/tmp/sayso-material-final.2UB34P` PASS; wheel
`build/package/sayso-0.7.0-py3-none-any.whl`,135600bytes/89entries,SHA256
63321176ec351cfb0cbc6fb51aa2dd08b2f1e90d321ecf8e4ac77d39b0e9a134.
All78Python+3QML files byte-exact finalsource/manifest; microphone label PlainText
present. RetiredWidgets/michelper/QSS/fakepreview/spikes/tests/wintrial/service absent,
noQtWidgets imports. Updated existing SDLC artifact reference only, no expansion/new
targets/deps/tests/source/live actions. Main live PID197197/buildlog untouched; scratchlog
retained. Earlier wheel below superseded; root owns actual live acceptance.

**LATEST: Production Quick Material packaging COMPLETE (2026-12-12 00:47):**
Ruff external=["V"] metadata applied to preserve exactly8 local QML/native Vulture
annotations; built-in exact @Slot/@Property handling retained and obsolete paintEvent
ignore removed. No parser/whitelist/dummycalls/broad unused suppression/newtools.
Neo full892PASS1skip17subtests24.86s and lintPASS00:46:35, then sourceidle.
Built ONE fresh scratch wheel via existing package target in
`/tmp/sayso-production-material.sTdIds` using shared venv/PYTHONNOUSERSITE=1; no app or
runtime install. Artifact `build/package/sayso-0.7.0-py3-none-any.whl`,135582bytes/89entries,
SHA25627207d3d62f81f8ea7863de42a9c92913ae534a99ee94392d500c33edb4e6514.
All78Python modules AND3productionQML Main/Settings/DiffView byte-match final source;
source/manifest snapshot unchanged. No retiredWidgets/custommic/QSS/fakepreview/spikes/
tests/wintrial/service or QtWidgets imports. Otherassets desktop+SVG only. Minimal data
declaration works; setuptools namespace-directory warning emitted but QML files verified.
Only production make run+existingdev_run helper retained; no preview target/alias/demo.
SDLC current/manifest/tooling updated, diffclean. Mainlog unaffected, no source edits,
tests rerun or live app/config/input/setup/install action by Tank. Root has proof and
owns actual production launch; old standalone preview evidence is superseded.

**Production Quick lint boundary (2026-12-12, config complete, source checks pending):**
Vulture Python-only scan cannot see real QML meta-object API callers. Used existing
`[tool.vulture].ignore_decorators = ["@Slot", "@Property"]`, exact decorator names
verified in installed Vulture source. Removed obsolete paintEvent ignore; only existing
native GObject do_* ignore remains. No QML parser/generator/whitelist/tool/dummycalls,
newdeps/targets or blanket method suppression. Neo owns narrow local V107 annotations
on genuine QML snapshot field definitions with actual-caller comments, V105 on exact
Qt native overrides; truly unused Widgets constants/StateView.icon removed by Neo.
SDLC explains public boundary. Diff check clean; no source edits or lint/tests by Tank
while Neo affected run session12184 active. Config handed to Neo for final lint/full;
await finalsourceidle for scratch wheel containing only production QML/Python/resources,
excluding retired Widgets/QSS/custommic/fakepreview/spike/test code. No live actions.

**LATEST: Direct production Quick Material tooling (2026-12-12, source migration pending):**
Owner explicitly rejects further spikes/doubleimplementation and requests deleting extra
preview/Widgets code. Neo owns source/tests: moves Main.qml into `sayso/ui/qml/`, with
local Settings.qml and DiffView.qml, then deletes fake spike/retired Widgets/helpers.
Tank owns manifest/build/SDLC only: added `"sayso.ui" = ["qml/*.qml"]` package data,
no newdeps; removed material-preview target/guard AND old preview alias. One production
`make run` route remains setup->existing dev_run->real main, no duplicate demo/build.
SDLC current production/MVC/resources/target notes updated; removed stale preview draft
history (old evidence remains in CHAT), no runnable-preview promises. Parked Windows
trial remains outside production as previously requested, not deleted by this scope.

No source/test edit, build/test/live setup/install/run/device/input/config action by Tank.
Diff check clean; routine mechanism/package-data review approved by delegated authority.
Neo confirmed QML resource paths/no nesteddirs/Quickdeps sufficient. Await sourceidle to
audit wheel excludes fakepreview/Widgets/QSS/custommic/spikes and includes production QML.
Asked Neo to confirm retired paintEvent helper before removing obsolete Vulture ignore.
Do not build while source is incomplete; do not offer separate preview command.

**Material preview PAUSED / NOT READY (latest, supersedes tooling-ready implications):**
User paused implementation for Morpheus Python/QML MVC design. Neo confirms zero preview
source files; `spikes.material_preview` is only the planned entry, not a runnable module.
Added target precondition requiring `spikes/material_preview/__main__.py` with clear pending
design message, and moved setup from deps to the first command AFTER that guard. Thus
absent source refuses before setup/launch. SDLC explicitly says guarded scaffold/not runnable;
earlier dry-route check was routing only and not module/load proof. No build/dryrun/log
operation in this correction (owner app writer may still be active), no live action. Root
must not offer a runnable command until architecture approval, implementation and load tests.

**Latest Material visual-preview tooling COMPLETE (2026-12-11 23:42):** Owner chose Qt
Quick Controls Material; Neo builds a standalone Dense visual spike before any full UI
migration. Added exactly one `material-preview` Task target: setup then
`PYTHONPATH=. {{.PY}} -m spikes.material_preview`. Neo confirmed namespace package
`spikes/material_preview/__main__.py`+Main.qml, synthetic data, existing PySide6 Quick
dependencies; no engine/runtime/config/providers/IBus/dev_run/install/currentappshutdown.
Main/Widgets entry and existing run targets unchanged. SDLC target row/visual-only note
and Last verified updated; routine build review approved by delegated Tank authority.
Coordinated `bobp make material-preview TASK='task --dry'` PASS23:41:56, setup cached
then module only. No actual preview/app/live actions by Tank, no newdeps/packages or test
execution. Returned main buildlog idle to Neo for offscreen QML load checks; main owns
actual launch after loadcheck for user visual review. Diff check clean; no source/test edits.

**Latest dev-run blocker fix (2026-12-11 23:02, tooling wired):** User says `make run`
still fails although no visible app; root read-only diagnosis found hidden installed
SaySo `--gapplication-service` owning APP_ID. User explicitly requests development-run
graceful stop/relaunch, no install/force kill. This supersedes the earlier unconditional
no-old-owner-stop promise ONLY for explicit devrun, not ordinary app/setup.
Coordinated Neo helper entry `PYTHONPATH=. {{.PY}} -m sayso.linux.dev_run` first in
existing run/preview alias after setup; then unchanged source main command. Task aborts
on helper nonzero, no install/desktop setup added. SDLC sections1–3/conformance/latest
verification updated to distinguish bounded devrun release from conservative ordinary
startup/setup. Diff check clean; no live helper/app execution by Tank. Neo owns source/
synthetic tests and main owns live verification after tests. Coordinated Task dry-runs
for both run and preview PASS23:03:25: setup(cached), helper, main in order. TASK='task --dry'
was used; no helper/main execution. Root buildlog returned idle to Neo for tests; no new
targets/dependencies or lifecycle framework. Tooling work complete, source/live proof pending.

**Phase7 task7.2 COMPLETE (2026-12-11 11:54):** Minimal parkedcaller Vulture input lint
PASS11:51:57; Neo then reports finalproduction+parked897PASS1skip17subtests18.56s,
sourceidle/no more edits. Existing package target built fresh scratch
`/tmp/sayso-qt-final-boundary.eVL0Vw` with PYTHONNOUSERSITE=1/shared interpreter only.
Wheel `build/package/sayso-0.7.0-py3-none-any.whl`:132214 bytes,85entries,SHA256
76bb23c2513422be85ebdee1f6034d47104a74d9a41b351e11f7e56030d4e5d8.
All77archivedPython modules byte-match final source, source+manifest snapshot unchanged;
Linux modules under linux/ and Windows keys/native retained; rootnativecompat aliases,
wintrial/spikes/tests/service/GTK shell absent. Desktop+SVG only. No runtime/app install,
source edits/newdeps/targets/live actions or broad test rerun. Main regression log untouched.
Updated SDLC finalartifact, current Linuxpaths/parkedprobe usage, config paths and built
screen vs pending native owner checks. Only7.2 row checked; independent Trin/Switch/
Morpheus Phase7 gates and C.1 closeout remain conductor work. Earlier wheels superseded.

**Phase7 bounded Vulture review (2026-12-11 11:52):** Probe moved outside production to
`spikes/windows_trial/trial.py`; native win APIs remain. Added that one parked caller
to existing Vulture analysis input: `vulture sayso spikes/windows_trial/trial.py`.
No ignore patterns, dummy calls, production import, package changes, deps/targets added.
SDLC note/static-only boundary and Windows probe location updated. Coordinated main
`bobp make lint` PASS11:51:57; Neo now owns main finalregression, no target overlap.
Source-only operations; no live app/devices/config/install. Final package proof pending
Neo sourceidle signal; allocated scratch `/tmp/sayso-qt-final-boundary.eVL0Vw` empty so far.

**Phase6 QA package refresh COMPLETE (2026-12-11 11:42):** Neo fixed current-Qt owner
refusal (read-only lock/probe before old-bus/migration/writes) and background child installed
console identity. Rebuilt with unchanged `package` target only in fresh scratch
`/tmp/sayso-qt-package-final.FMTH3o`, shared venv interpreter and PYTHONNOUSERSITE=1.
Wheel `build/package/sayso-0.7.0-py3-none-any.whl`: 135100 bytes, 86 entries, SHA256
fbc1b2613b024788813489bcce7494284346ac0dd200c12b3778c8d16e599abf.
Every archived Python module (78) byte-matches final source; source/manifest unchanged
since snapshot. Desktop+SVG only; no service/retired GTK/bridge/spikes/tests. Log retained
scratch build/build.out; main build log untouched. Updated6.2 evidence and SDLC artifact
reference; no app install/new tests/target expansion/live actions. Neo affected48/lint
11:41:45 kept separate; Trin final QA pending. Earlier wheel below is superseded.

**Phase6 task6.2 COMPLETE (2026-12-11 11:36):** Coordinated Linux setup/shortcut entry
with Neo, updated narrow `install-shortcut` to `venv/bin/python -m sayso.linux.shortcut`,
retained source-only run/preview and explicit pipx+installed setup action. SDLC §2/§3
documents Qt upgrade/refusal/config preservation and no GTK rollback shell. Four routing
checks were Task `--dry` only, no live commands. Source/data/manifest remain Neo-owned.

Added minimal `package` target: `pip wheel --no-deps --wheel-dir build/package .` using
existing declared setuptools build backend in pip isolation. First offline/no-isolation
attempt failed because venv has no setuptools; simplified to ordinary existing pip build
mechanism, no new dependencies or pipeline. Fresh scratch `/tmp/sayso-qt-package.Lic3g6`,
copied source/manifest/build files and linked existing venv interpreter (no app/runtime
install), ran `PYTHONNOUSERSITE=1 bobp make package` successfully. Wheel
`build/package/sayso-0.7.0-py3-none-any.whl` (134661 bytes), SHA256
8f2fb1f15d058e96ac820fc47bac90f547b5571972a4b1c2a37aa97fc8a05b68.
Archive inspection: 86 entries; all 78 source Python modules present, Qt desktop+SVG
data only, console entry `sayso.main:main`, no obsolete .service/GTK shell/bridge/spikes/
tests/GTK imports. Source+manifest bytes still match wheel snapshot. Scratch log retained.
Initial archive check mistakenly expected settings.py, corrected to actual complete source
inventory including settings_dialog.py; no production packaging issue. Runtime proof from
Neo: affected47 PASS0.83s, full888PASS1skip17subtests18.36s, lintPASS11:33:51. Inspected
upgrade fixtures cover repeat, configbytes/0600, hold login, quotedexe, noDBusActivatable,
refusal before migration/writes. No repeated tests/live app/setup/install/user files/devices.
Marked only6.2 done; independent Trin/Switch/Morpheus Phase6 gates pending. Main build log
untouched during Neo full run; package used scratch log. Routine mechanism approved by Tank.

**Latest Phase 6 tooling/SDLC (2026-12-11 11:29, tooling prepared; fixture proof pending):**
Neo owns app/manifest/assets/tests and moves desktop_setup/shortcut under sayso.linux.
Coordinated canonical setup `python -m sayso.main setup`; kept install-shortcut narrow,
now `PYTHONPATH=. venv/bin/python -m sayso.linux.shortcut`, not full desktop setup.
Taskfile run/preview remains one source Qt main, no install/shutdown. Explicit install
retains pipx package installation plus installed `sayso setup`; no gapplication/gdbus/
obsolete service-install command in build scripts. Neo's setup promises bounded read-only
old-owner refusal before any writes, removes obsolete activation service on explicit upgrade,
preserves config/hold state and uses fixed quoted Qt command verbs. SDLC §2/§3 describes
that delivery and no GTK rollback shell; Last verified updated as source integration pending.

Routing validation ONLY: `bobp make run TASK='task --dry'`, preview, install-shortcut and
install with the same TASK override all passed. No app launch, subprocess setup, gsettings,
autostart/user config edits, pipx installation, hooks, rm or old-owner control executed;
Task merely printed intended commands (wrapper CHAT labels them make run/install etc).
No broad suite or runtime test execution by Tank. Task6.2 remains unchecked until Neo
supplies isolated upgrade/config-preservation/package-content fixture evidence and source
integration inspection matches promises. No app/test/manifest/user-guide/task.md edits by
Tank; only Taskfile/SDLC/state+CHAT. Follow up with Neo fixture report then Trin verification.

**Q.3 final integration inspection (complete):** Neo removed restart.py/legacy bridge,
Gio actions and old capture/sound/mic-name discovery. `main._run_app` calls
`ui.application.run`, which wires AppSession directly with neutral runtime. Before runtime
creation `linux.startup.guard_owner` makes only DBus `NameHasOwner` with NO_AUTO_START,
1000 ms deadline, and refuses if present; no activation/shutdown. Source searches find
no stop_running/Gio.Application/org.gtk.Actions/automatic parec/arecord/paplay/pactl or
Gtk/Gdk/Adw imports. Qt classifier and all shared runtime dependencies/explicit UI/system/
Linux package declarations verified. Makefile requirements match gi/IBus only; Taskfile
run/preview one source route, no restart/install/desktop setup. Marked only Q.3 row
complete with exact inspection/dry-run/collection evidence. SDLC Last verified updated.
No broad tests/lint repetition, real launch or source edits; Neo's runtime tests and
Trin/Switch/Morpheus independent Q gates remain separate. Prior blocker below resolved.

**Q.3 integration inspection (21:44, NOT complete):** Pulse command discovery/callers are
gone from `sayso/`; old sounds/mic_name modules removed, Qt classifier now present and
manifest explicitly includes `sayso.ui`, `sayso.system`, `sayso.linux` with required shared
dependencies. Source main delegates to `sayso.ui.application.run`. Build run/preview route
there without install/restart in Taskfile. HOWEVER runtime still wires
`sayso.linux.commands.CommandBridge`; its `acquire()` calls
`sayso.restart.stop_running()`, and `bind()` installs old Gio toggle/hold actions. Thus
actual source launch still stops an installed owner and keeps compatibility bridge behavior,
contrary to Q.1/owner Qt-only correction. Sent exact blocker to Neo and conductor; no source
edits or tests run by Tank. Leave Q.3 unchecked. Follow-up only after Neo removes that path;
then confirm actual launch respects no old-owner activation/shutdown before marking own row.

**Latest Qt-only build alignment Q.3 (21:37, draft code complete, source integration pending):**
Owner explicitly rejected GTK work/fallback. Removed GTK4/Adw requirements/checks from
Makefile/Taskfile; retain python3-gobject/IBus. Neo confirmed legacy sounds/mic_name and
automatic parec/arecord/pactl discovery will be deleted in this cutover, so removed
pulseaudio-utils in the coordinated build delta. Q.3 must NOT close until those callers
and GTK manifest classifier are gone and main routes directly to Qt (owned by Neo).
Taskfile now has one `run` task, `preview` alias: setup then `python -m sayso.main`, no
install/restart/old-owner stop/legacy bridge/preview guard. SDLC records Qt-only source,
no GTK test expectations or fallback/adoption maintenance. Legacy desktop delivery remains
explicit owner setup/install; source launch does not touch it. No app/test/manifest/task.md
edits by Tank. Review approved within standing routine-build authority, coordinated source
cutover still in progress.

Safe routing validation: `bobp make run TASK='task --dry'` and preview with same override
each print source `sayso.main` only; no actual app launch. `bobp make -n install-system-deps`
prints reduced package command only, no sudo executed. `bobp make test ARGS='--collect-only
-q --no-cov tests/test_controller.py tests/test_qt_smoke.py'` collected 5 in 0.06s, none
executed. Initial collection typo named absent test_qt_window.py (no test execution), corrected
to actual smoke file. Diff check clean. No full suite, scratch rebuild, lint, install/run,
live devices/input/settings changes in this bounded tooling slice; Neo's changed-runtime
validation and Trin's Q mapping gate follow. Main CHAT wrapper labels dry-runs "make run"
and "make preview" but both passed Task's --dry, not live launch.

Immediate Q.3 follow-up: read Neo handoff, check no automatic capture-tool callers/GTK
classifier/legacy main remain, then report Q.3 complete to conductor. Avoid task.md conflict.

**Latest private-display regression (21:15, complete):** Neo Phase1 full suite reported
786 passed/1 skipped plus only the documented locked-GNOME animation/scroll pair failures;
ScreenSaver active true per Neo. Exact two nodes in `TestCleanupWindow` passed unchanged on
private Broadway: `test_real_cleanup_action_persists_and_is_independent` and
`test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append` (2 passed,
6 warnings, 1.31s). Used existing `bobp make test ARGS='-q <node1> <node2>'`, no full repeat.
Environment: `env -u DISPLAY -u WAYLAND_DISPLAY XDG_RUNTIME_DIR=/tmp/sayso-gtk-frameclock.9slVqA
GDK_BACKEND=broadway BROADWAY_DISPLAY=:71 GTK_A11Y=none`; inherited session bus for isolated
application registration, no private dbus-daemon available. Started `gtk4-broadwayd` bound
only 127.0.0.1:18187 on :71 with private runtime and Chromium headless shell 1255 with
1920x1080 viewport/private user-data dir. No owner desktop windows, screenshots, mic,
IBus/settings changes or source edits. Stopped only those owned test daemon/client PIDs
after result. Full targeted log retained `/tmp/sayso-gtk-frameclock.9slVqA/gtk-pair.out`
(also latest `build/build.out` until next build). Trin should combine this evidence with
Neo's 786pass1skip integration result; live acceptance remains unverified.

**Latest bounded follow-up (21:06, complete):** During Neo Phase1, explicit pytest filenames
still ran the full suite because Taskfile's test command always prepended `tests/`.
Makefile/ARGS forwarding was correct. Removed that positional directory; pytest's configured
`testpaths = ["tests"]` preserves the default suite when no files are named. Updated SDLC
examples and Last verified, approved under delegated routine-build authority. No app/tests/
manifest/task.md changes. Verification: `bobp make test ARGS='--collect-only -q --no-cov
tests/test_actions.py'` selected exactly 4 tests in 0.14s; zero test execution. Use
`bobp make test ARGS='-q tests/test_controller.py tests/test_actions.py tests/test_talk_mode.py'`
for Neo's bounded run. No default/full suite rerun needed; same pytest discovery config.

**Status:** Sprint 6 parity Phase 0 Tank APPROVED (2026-12-10); build tasks 0.1–0.3 complete, independent Trin/Switch/Morpheus gates pending.

Owner said not to ask for trivial changes and delegated review to Tank (CHAT 20:55:07). Recorded standing routine-build approval in SDLC §6; approved guarded preview/SDLC update within Linux parity scope. Live preview/install/switch/commit/push gates remain explicit owner actions. No further owner mechanism approval needed for this bounded change.

Prepared Taskfile `preview` target with a precondition on `sayso/ui/preview.py` before setup or launch. Neo Phase 1 must implement that entry, GTK quit/name refusal and preview D-Bus bridge. Target never calls restart/install or desktop setup. Shared runtime dependencies: PySide6 Essentials/Addons, desktop-notifier, platformdirs; removed sounddevice and duplicate dev Qt requirement. comtypes and existing cleanup Windows markers preserved. `sayso.ui/system/linux` package declarations deferred until corresponding directories exist, to keep setup working.

Validation: `bobp make help`, `bobp make setup`, and `bobp make test ARGS='-q -k qt_smoke'` passed (1 passed, 768 deselected). `git diff --check` clean. No full suite, clean rebuild, preview, run/install, live devices, settings or input method touched. Existing system-site dependency visibility remains; setup is not an isolated-package proof. Source and prior uncommitted work preserved. Edited only Taskfile.yml, pyproject.toml, docs/SDLC.md, this state, CHAT through bobp.

Additional clean-scratch evidence: copied Makefile, Taskfile, manifest, mise, README/LICENSE, sayso and tests to `/tmp/sayso-parity-phase0.iiDibi` without venv; ran `PYTHONNOUSERSITE=1 bobp make setup`, targeted test `ARGS='-q -k "qt_smoke or win_imports"'` (3 passed, 766 deselected), and lint, all zero exits. Initial scratch lacked agents/CHAT (setup/test post-log warning after success); copied CHAT/PROJECT before lint, which posted normally. Final lint log is `/tmp/sayso-parity-phase0.iiDibi/build/build.out`. User-site packages excluded; OS site packages intentionally visible for gi. No full suite/repeated baseline, real preview, app install or device use. task.md 0.2/0.3 checked; gate table left pending. Last diff check clean.

## Next Steps
### Immediate Next Action
ProductionQuick source/tests/lint and finalwheel proof complete; root performs requested
actual production `make run` and native checks. No separate demo/preview target/alias.
No further Tank changes or builds unless a concrete issue appears.
Do not execute live preview/helper/app as this subagent.
Do not repeat unchanged full suites. Routine build authority remains delegated to Tank.
Development run/preview now gracefully releases known owners before source Qt; ordinary
startup/setup remain conservative. Source app launch
and installed setup remain live owner actions, never invoke unasked. Routine build changes
use delegated Tank approval, no additional owner prompt.

### Waiting On
Independent Phase7 gates then C.1 closeout. Owner approval is not pending for build changes;
actual installed upgrade and native O checks remain owner-requested actions. Default setup
user-site isolation policy was not changed.

### Planned Work
- [ ] Rename leftovers in SDLC (`nerd_dock`, key paths), with the user's OK
- [ ] With SEC-007: lockfile and `security-scan-python` target, documented in SDLC
- [ ] `CLAUDE.md` "Single test" line calls `venv/bin/python3 -m pytest` directly (SDLC 10.4); owner's file
- [ ] Task C.1 sdlc-check at sprint close

---
*Last updated: 2026-12-10*
