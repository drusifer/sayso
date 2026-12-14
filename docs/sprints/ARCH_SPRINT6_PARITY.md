# Sprint 6 (re-scoped): one SaySo app, Linux at full parity

*   **Status**: Current production is the single Qt Quick Material Dense app. Earlier Qt-only Phases 0–7 source/package approvals (2026-12-11), combined897pass1skip and77module wheel evidence describe the pre-Quick increment and remain historical evidence. Current Quick checks and requested launch are recorded in CHAT; full native-desktop parity/installed acceptance remains pending. No GTK/fallback or parallel Widgets frontend.
*   **Author**: Morpheus, 2026-12-10. Fast-track (sprint Tier 2): stories and design in one document.
*   **Supersedes**: the scope and component plan of `ARCH_SPRINT6.md`. The Windows stories
    (`USER_STORIES_SPRINT6.md`, STORY-SAYSO-19..26) are parked, not cancelled.

## 1. Story

**STORY-SAYSO-27.** As the owner, I want SaySo on Linux to do everything it does today, built the
way it will also run on Windows, so I can use it again now and take the same app to my Windows PC.

Owner's words: "just focus on feature parity on linux so I can use it again", "I want to do it
with the cross-platform modules - work toward the end state", "ideally we should look for
platform neutral packages that support what we need", and "remember to keep it DRY".

**Done** means every row of section 2 holds and the duplicates ledger (section 4) is empty.
Owner correction: "please no work on GTK i don't want or need a fall back I already told you
this" and "keep it DRY". Qt is the only repository application target. Extract behavior once
for Qt, remove GTK code instead of adapting it, and replace meaningful behavior coverage below
thin Qt bindings. There is no adoption gate for deleting source. An already installed old binary
is outside repository support; agents still do not install, launch it or shut it down unasked.

Not in this sprint: anything on Windows or macOS, new features, a tray icon, a look redesign
beyond Smith's findings on the prototype.

## 2. Parity inventory (acceptance criteria)

`H` = testable here with fakes or an offscreen window. `U` = only the owner can verify, on the
real desktop. `H U` = both. "As today" means the behaviour in `docs/USER_GUIDE.md` and the
current code, with the same wording unless this document changes it.

### Dictation and state

| ID | Criterion | Check | Phase |
|---|---|---|---|
| P1 | Words are entered through IBus in the focused field as they arrive. The SaySo input method is on only while needed; the previous one is restored, also after Quit. | H U | 1 |
| P2 | One speech connection at a time; a restart waits; releasing while it waits cancels it. | H | 1 |
| P3 | The window never says "Mic on" unless the server is receiving. It shows "Connecting…", then "Not connected" in red with a banner naming server and reason; the banner stays after stop; retries continue and send the last 5 s. | H U | 1 |
| P4 | No usable server or key: the mic stays off, window and notification say which is missing. | H | 1 |
| P5 | Output text: read-only, cleared each dictation, Copy button, new words scroll to the end, a replacement opens at line 1, a command being heard is italic. | H | 1, 4 |
| P6 | Password or private field (IBus content type): words are typed and never kept; Cleanup, `prompt` and `fix` are skipped. In any field, no words, key presses or API key reach the log. | H U | 1, 4 |
| P7 | A microphone that stops sending audio is reported. | H U | 2 |

### Key, instance, lifecycle

| ID | Criterion | Check | Phase |
|---|---|---|---|
| P8 | Super+Z toggles the mic. If SaySo is not running, the first press starts it without a window and turns the mic on. | H U | 1, 6 |
| P9 | Hold to talk: remembered switch; Super or Z may come up first; the input method reports the release GNOME misses; key repeat is one press. | H U | 1 |
| P10 | In hold mode Super+Z is taken from the toggle shortcut and given back on quit or mode change; the toggle command can only stop; the button is hidden while the mic is off. | H U | 1 |
| P11 | Portal refused or closed: mic off, toggle for this run, notification, saved choice kept. | H | 1 |
| P12 | Hold mode starts SaySo at login without a window; leaving hold mode removes that. | H U | 6 |
| P13 | One running copy. A second start shows the first one's window. | H U | 2, 6 |
| P14 | Closing the window or Quit stops everything: mic, key, input method, model processes. SIGHUP, SIGINT and SIGTERM do the same. | H U | 1 |

### Level, microphone, sounds, notifications

| ID | Criterion | Check | Phase |
|---|---|---|---|
| P15 | 20-segment meter with today's thresholds, colours, fall rate and words ("Too quiet", "A bit quiet", "Good level", "Mic level" when off); moves while the server is unreachable. | H U | 2, 5 |
| P16 | The system default microphone is recorded from, its name shown above the meter and updated within 2 s of a change. | H U | 2 |
| P17 | Four desktop sounds (ready, closed, cleanup applied, failed), as today: asynchronous, no duplicates queued, at most 4 pending, silent if a file or the player is missing, stopped on Quit. | H U | 2 |
| P18 | Notifications: each new error; "Mic on"/"Mic off" in toggle mode only; a problem is high priority and withdrawn when it clears; cleanup errors; a settings warning once; a replacement cut off by Quit. A newer one of the same kind replaces the older. | H U | 2 |

### Cleanup, `prompt`, `fix`, comparison

| ID | Criterion | Check | Phase |
|---|---|---|---|
| P19 | Cleanup switch: off by default, remembered, applies from the next dictation; an unavailable model says "Cleanup model not set up". | H | 4 |
| P20 | Live inline preview while speaking, replaced once after cleanup; document text is never deleted to make room; apps without preview get raw words and copy recovery. | H U | 4 |
| P21 | Today's status lines and recovery cases: no edits, moved on, stream failed, too long (32,000), private, model error. | H | 4 |
| P22 | Change view (removed struck on red, added on green, first change in view, click to use); "Copy cleaned text". | H U | 4 |
| P23 | Model list (Codex, Claude, Gemini, Inkling, Best (Jev), First), remembered; verdict line; field context up to 8,000 characters. | H U | 4 |
| P24 | `prompt`: same trigger rules; no field context or cleanup rules; plain answer; "Copy answer". | H U | 4 |
| P25 | `fix`: same matching and outcomes, no model; replacement by BackSpace within 30 s of holding the input method; "Copy old text", "Copy correction", "Copy what I said". | H U | 4 |
| P26 | A paste-it-yourself correction is put on the clipboard without a click, at least where today's app manages it. | U | 4 |
| P27 | Compare models: two boxes per row beside the controls, window widens; a checkbox per model (chosen one locked); copy per box; Jev score, star on the pick, outlines for pick and choice; click chooses, drag selects; a late answer never replaces a choice; nothing rewrites a field. | H U | 4 |

### Settings, look, install

| ID | Criterion | Check | Phase |
|---|---|---|---|
| P28 | Settings: address, hidden key with reveal, models, cleanup instructions with restore, names. Nothing written until Save; all checked before any is written; an unreadable file is locked and says why; closing discards; applies next dictation. | H | 5 |
| P29 | Same files in `~/.config/sayso` with the same formats and modes; nothing to re-enter. | H U | 2, 6 |
| P30 | Light and dark follow the system; narrow 420x840, wide 1180x840; no horizontal scrolling; the hint and button strings of today. | H U | 4, 5 |
| P31 | Every control reachable by keyboard and named for a screen reader; labels focus their fields. | H U | 5 |
| P32 | `sayso setup`: desktop entry, icon, Super+Z (other bindings on it removed and printed), old Nerd-Dock leftovers removed, safe to repeat. Old Nerd-Dock settings still copied once. | H U | 6 |
| P33 | An owner-requested upgrade from 0.7.0 removes the old D-Bus service file and rewrites shortcut, desktop entry and autostart; settings and hold choice carry over. A running conflicting instance is reported or gracefully stopped only as part of the explicitly requested upgrade. No old-shell compatibility or rollback support is maintained. | H U | 6 |
| P34 | Install stays `pipx install --system-site-packages` plus `sayso setup`; no new OS package. | H U | 6 |

**Visible changes** (everything else is parity): the window is Qt; `gapplication action
io.github.drusifer.SaySo toggle` / `hold-to-talk` become `sayso toggle` / `sayso hold-to-talk`
(scripts using the old form stop working); new `sayso quit` and `sayso --background`; the
install is about 400 MB larger (Qt).

## 3. DRY (design rule and acceptance criteria)

**Rule.** One implementation of each shared behaviour, screen and string. Per-OS code exists only
where no cross-platform module can do the job, and holds only the OS calls: no rules, text or
screens. Code that moves is moved and imported, never copied.

| ID | Acceptance criterion | Check |
|---|---|---|
| R1 | Per-OS code only in `sayso/linux/` and `sayso/win/`, behind the three ports of section 5. | import guard tests |
| R2 | `gi` is imported only by `sayso/linux/`; `PySide6` only by `sayso/ui/` and `sayso/system/`; `ctypes` only by `sayso/win/`; nothing imports Gtk, Gdk or Adw. | guard test (full after Phase 7) |
| R3 | `sys.platform` is read in one composition module and `system/` only. | guard test |
| R4 | Each user-facing string and each state-to-screen decision is defined once, in toolkit-free modules. | tests of the controller; review |
| R5 | `pylint` duplicate-code (already in `make lint`) passes over all of `sayso`. | lint |
| R6 | One process-group kill, one bounded pipe reader/writer, one instance/command channel. | review |
| R7 | The app migration ledger in section 4 is empty at sprint close; any parked probe is outside the shipped package and unreachable from production code. | source and built-wheel review |

## 4. Duplicates ledger

Every app implementation duplicate that exists now or is created temporarily, and when it goes.
Disposable probes may remain outside the shipped package while their platform investigation is
parked; they must not be imported by the app or become a second production implementation.

**Active ledger: empty.** Morpheus source/package review accepted R1–R7 after final QA and
security gates (2026-12-11). This says nothing about unrun O1–O6 native-desktop checks.

### Retirement history and parked follow-up

The unrun Windows probe moved with its35 tests and guide to nonpackaged `spikes/windows_trial/`.
Entry: `python -m spikes.windows_trial.trial`; guide: `spikes/windows_trial/README.md`. AST guards
and final wheel prove no production import/package inclusion. Delete the external probe after
the Windows result and before production Windows talk-mode work; it is not an active app duplicate.
The earlier proposed Windows delivery/capture/sounds/talk/app/window/settings/theme duplicates
were never built; shared modules cover that behavior.

Cleared in Phase 2a/Q: GTK shell/widgets/actions and their toolkit-specific tests, legacy
Pulse capture/device-name/sounds, Gio preview bridge and old D-Bus restart helper. Retained core
behavior and remaining Qt gaps are mapped in `agents/trin/gtk_retirement_mapping.md`.
Cleared in Phase 3: duplicated process-group signal/select loops; ACP/Agy/Claude/Codex use
`system.procio`. Cleanup replacement outcomes are pure, Linux replacer injected once, and fix
preparation lives once in `fix_delivery.prepare`.
Cleared in Phase 4: standalone Qt smoke absorbed into actual-screen tests; no duplicate smoke.

### Wiring ledger

Phase 4 now wires `CleanupMode.set_model` to the Qt model chooser, `CleanupMode.choose`
to the change/comparison views, and `Comparison.set_model_on` to the comparison checkboxes.
Their three temporary `V105` annotations and Ruff preservation setting are removed; no dummy
callers or broad dead-code ignores were added. Trin/Switch/Morpheus Phase 4 source gates passed.
Phase 5 settings/meter/theme bindings passed Trin/Switch/Morpheus source gates. O5 actual
desktop theme/scaling/keyboard/screen-reader acceptance remains open; no synthetic parity overclaim.

Historical Phase 5 extracted prototype styling into `ui/theme.py` and removed `spikes/qt_look/`
and its screenshots. The subsequent direct Quick replacement removed that Widgets theme and
uses `Material.System` with the Dense variant in production QML. Shared meter constants and
settings behavior remain single core authorities; no spike assets or duplicate settings/diff
implementation are imported. Native theme/accessibility acceptance is separate from source tests.

Preserve meaningful core/user behavior with replacement mappings; remove GTK-only construction,
rendering and compatibility tests with their deleted implementation. Do not run or repair GTK
tests. Trin maps retained behavior to core/Qt checks without requiring old widget tests to live on.

## 5. Architecture

The current production frontend is Qt Quick Material Dense, loaded by `QQmlApplicationEngine`
from `ui/qml/Main.qml`, `Settings.qml` and `DiffView.qml`. `ui/presentation.py` and
`ui/settings_editor.py` expose the existing core to those views. The earlier Qt Widgets
frontend and preview entry/targets are removed; `make run` launches this one production app.
Earlier phase evidence records the implementation that existed at that point.

### 5.1 Shape

```
sayso/            core: no Qt, no gi, no OS calls
                  stt_stream, dictation, cleanup_mode and the models, fix and diff logic,
                  settings files, controller (new: state to view, notices, commands),
                  talk_mode, texts
sayso/ui/         PySide6 Qt Quick bindings and qml/ production Material Dense views
sayso/system/     one implementation for every OS, on neutral packages:
                  audio, sounds, notify, instance, paths, procio
sayso/linux/      ibus_engine, ibus_restore, field_replace, hotkey (portal + gsettings),
                  desktop (setup, autostart)
sayso/win/        later: text entry (with password probe), hotkey, desktop
sayso/main.py     composition root: picks the OS backend and wires it
```

Move existing Linux-only modules into `sayso/linux/` as their wiring is touched; new Linux
code starts there. Do not retain old import paths for GTK compatibility.

### 5.2 Cross-platform wherever one works

| Need | Choice | Replaces on Linux | Status |
|---|---|---|---|
| Window | PySide6 Qt Quick / Material Dense | GTK 4, libadwaita and superseded Qt Widgets frontend | production QML; offscreen checks and requested source launch are separate evidence |
| Audio capture, mic name | PySide6 `QtMultimedia` (needs `PySide6-Addons`) | `parec`, `arecord`, `pactl` | name and 24 kHz mono 16-bit support verified; **capture not run** (the mic was not opened) |
| Sounds | `QtMultimedia` (`QMediaPlayer`), per-OS file list as data | `paplay` | system `.oga` loads; not played |
| Notifications | `desktop-notifier` 6 (freedesktop and WinRT), on its own asyncio thread | `Gio.Notification` | wheels exist for 3.15; **nothing sent yet** |
| One instance, commands | `QLockFile` + `QLocalServer`, `sayso <verb>` | `Gio.Application`, D-Bus activation | socket round trip 89 ms (`gapplication` 15 ms) |
| Config path | `platformdirs` | literals | `XDG_CONFIG_HOME` unset on this desktop, so `~/.config/sayso` |
| Process control, CLI pipes | `system/procio.py`: bounded reader/writer queues and one owned-process-group teardown | `select` and duplicate kill loops | built; synthetic-child tests cover limits and shutdown |

`sounddevice` is dropped: on Linux its wheel has no PortAudio (`OSError: PortAudio library not
found` in the toolbox; the host happens to have it), device names are ALSA's, and it plays no
`.oga`. `QSystemTrayIcon` messages are rejected: this desktop has no
`org.kde.StatusNotifierWatcher`, so there is no tray. `desktop-notifier` 6 provides clear but
not public atomic replacement: use one shared serialized clear-old then send-new operation per
same-kind identifier. P18 requires at most one visible notice per kind, correct priority and
withdrawal; a brief transition gap/flicker is acceptable. Suppress stale queued sends during
replace/withdraw/shutdown. No Linux D-Bus adapter or atomic-replacement claim is needed.

### 5.3 Per-OS ports (only these three)

| Port | Methods (existing names) | Linux | Windows later |
|---|---|---|---|
| Text entry | `activate`, `restore`, `close`, `begin_passage`, `commit_passage` (returns whether the word may be kept), `release/seal/invalidate/discard/replace_passage`, `private_field`; optional replacer | IBus; replacer by forwarded BackSpace | `SendInput` plus the UI Automation password probe; no preview, no replacer |
| Hotkey | `use_toggle()`, `use_hold(press, release, failed)`, `close()` | GNOME custom shortcut and GlobalShortcuts portal | `RegisterHotKey` |
| Desktop | `setup()`, `set_autostart(on)` | desktop entry, icon, gsettings | Start menu |

`CleanupMode` stays the **one** word handler on every OS: it takes the replacer as an argument
instead of building `FieldReplacer`, and asks `commit_passage` whether to keep a word. This is
why the planned Windows `Delivery` class is not built.

### 5.4 Process and threads

One process, one main thread running Qt. On Linux, Qt's dispatcher is `QPAEventDispatcherGlib`,
so GLib sources (IBus, portal, D-Bus) run inside Qt's loop with no second loop and no bridge
thread. At start the Linux wiring checks the dispatcher and fails loudly if it is not GLib's
(`QT_NO_GLIB`). Core and UI use `QTimer` or injected schedulers, never `GLib`.

| Thread | Does | Rule |
|---|---|---|
| Main | QML/Qt bindings, timers, every `Dictation` and text-entry call, GLib callbacks, audio source | never blocks on the network or a model |
| Stream (existing) | connect, send, receive | reads audio from a queue |
| Model workers (existing) | cleanup | results through a queue |
| Notification loop | `desktop-notifier` | fire and forget |

Capture adapter: `StreamingSTT` gets an `open_capture` argument returning `read(n)`, `kill()`,
`wait()`, the three things it uses today. A `QAudioSource` on the main thread feeds a queue;
`read` returns `b""` after 2 s without audio or once closed; `kill` unblocks the reader at once
and stops the source on its own thread. Sounds requested from stream threads are marshalled to
the main thread.

### 5.5 One dictation (unchanged core)

Super+Z (shortcut or portal) reaches the controller, which calls `Dictation.toggle/start/stop`.
IBus activates, the stream opens capture and connects, words queue to `CleanupMode`, the 250 ms
poll drains them into the preview or the field, and on stop the cleanup, `prompt` or `fix`
runs as today. The window only reads state.

### 5.6 Qt source launch and the input method

*   **No GTK in the Qt process.** The core and Linux modules load only `GLib`, `Gio` and `IBus`
    through `gi`; `libgtk` is not mapped (checked). GTK 3 and 4 cannot share a process, and Qt
    may load a GTK 3 theme on GNOME, so importing Gtk 4 is forbidden by guard test (R2).
    No GTK shell is maintained in the repository.
*   **SaySo is the input method, so its own window must not be a direct client of it.** This
    session has `QT_IM_MODULE=ibus`, which makes Qt talk to IBus itself. SaySo removes
    `QT_IM_MODULE` and `QT_IM_MODULES` from its own environment before creating the
    application, so Qt uses the Wayland text input as GTK does. Dictating into SaySo's own
    Settings boxes is **unverified** (the offscreen test could not give a field focus).
*   **One source app.** `make run` starts the production Qt Quick app directly. There is no
    preview alias, prototype entry, legacy Gio bridge or automatic old-app shutdown.
    If another dictation owner conflicts, refuse with a clear message; never stop it unasked.
    The one QLocalServer channel supplies Qt commands. There is no promise
    that an installed old shortcut addresses source code; Phase 6 prepares its replacement.
*   Source launch installs nothing and does not rewrite desktop setup/autostart. Settings keep
    their existing format; deliberate Qt settings changes are shared with the existing files.
    Any real launch, microphone/input-method use, installation or upgrade remains owner-requested.

### 5.7 Instance commands

One socket in a validated absolute user-private `$XDG_RUNTIME_DIR/sayso`; no shared `/tmp`
fallback. `QLockFile` decides ownership, UserAccess socket and private directory restrict access.
One UTF-8 JSON line/version 1 per connection carries only `show`, `toggle`, `hold-to-talk`, `quit`;
reject duplicate/unknown keys, wrong types, extra frames or oversized/partial input. Limits:
2048-byte frame, show-only opaque token at most 1024 UTF-8 bytes/no NUL, eight retained clients,
500 ms server read/reply drain; client one-second total deadline and 16-byte exact reply.
Config lookup uses the one read-only `system.paths` policy, independently of runtime resources.

Help/invalid verbs parse before GUI/config use. No-owner quit succeeds without launch; explicit
show/toggle/hold launches fixed background argv and delivers once. Toggle still passes core
missing-config/talk/private rules; acknowledgment means accepted, not confirmed mic-on. Startup
races forward to the lock winner; never retry after uncertain delivery. Show activation tokens
are scoped opaque Qt activation data, restored afterward and never shell/log/argv data. Actual
window raising and real mic activation are desktop checks, not socket-test claims.

## 6. Failure modes

| Failure | Behaviour |
|---|---|
| IBus absent or refuses | as today: mic stays off, says why |
| Portal refused or closed | P11 |
| Dispatcher is not GLib | start fails with a message and a log line |
| `QtMultimedia` finds no input, or the device goes away | existing "No capture" and "stopped sending audio" messages |
| Notification service missing or slow | logged by type; dictation unaffected |
| Sound cannot play | silent |
| Stale socket or lock after a crash | lock's stale handling; socket removed only by the lock holder |
| Another dictation instance owns conflicting resources | refuses with a clear message; no implicit shutdown or compatibility bridge |
| `setup` cannot bind Super+Z | says so, non-zero exit, as today |
| Model CLI hangs or floods | existing time and size limits, kept by `procio` |

**For Switch:** new local socket accepting commands; two new dependencies that see notification
text (`desktop-notifier`, `dbus-fast`) and one that handles audio (`PySide6-Addons`, bundled
FFmpeg also opens system sound files only); the process and pipe rewrite around model CLIs;
unchanged rules for password fields, keys, logs and SEC-001 and SEC-011.

## 7. Build environment (Tank)

*   `pyproject.toml`: `PySide6-Essentials` and `PySide6-Addons` (`>=6.8,<7`), `desktop-notifier`
    (`>=6,<7`), `platformdirs` (`>=4,<5`) become runtime dependencies on every OS; `sounddevice`
    is removed; `comtypes` stays `win32`; the SEC-007 bounds stay. Packages: add `sayso.ui`,
    `sayso.system`, `sayso.linux`.
*   `Taskfile.yml`: one `run` source-launch target (section 5.6); no preview target or alias.
*   `docs/SDLC.md`: one Qt target now; Tank removes legacy shell/run/test expectations and
    documents the production source-launch target. Routine build changes are delegated to Tank.
*   Drop `gtk4 libadwaita` requirements/checks with shell removal; drop `pulseaudio-utils`
    when Phase 2a replaces its last capture/sound call. Keep `python3-gobject ibus-libs`.
    Update classifiers/description. Do not diagnose or repair deleted GTK widget tests.

No new language, package manager or runtime version.

## 8. Phases (riskiest first; each leaves the repository working)

Qt becomes the sole source entry now, with neutral-service integration (slice Q in task.md). Historical Phase 1 bridge and
GTK-adapter work is superseded, not a reason to keep two shells. Each phase ends with Trin,
Switch and Morpheus gates; screen phases also with Smith. No gate requires running old GTK.

| Phase | Build | Rows | Owner can check only after it |
|---|---|---|---|
| 0 (Tank) | dependencies, source-launch tooling, SDLC | - | nothing |
| 1 Input method and key under Qt (historical) | shared controller/talk logic, minimal Qt; old bridge and GTK adaptations are superseded and removed at next integration | P1-P6, P8-P11, P14 | real target-app IBus/hotkey behavior, not maintaining a GTK SaySo shell |
| 2 Neutral services | `system/audio`, `sounds`, `notify`, `paths`, `instance` and verbs | P7, P13, P15-P18, P29 | transcription quality, headset switching, sounds, notifications |
| 3 Shared seams, no new screens | replacer and keep-result injected into `CleanupMode` (extract the fix flow); `system/procio` | R6 | cleanup with real models works in Qt |
| 4 Main window complete | Cleanup, preview, `prompt`, `fix`, change view, copy buttons, models, comparison | P19-P27, P30 | preview and `fix` replacement in real apps; clipboard |
| 5 Settings, look, access | settings dialog, theme from the prototype and Smith's findings, meter; delete `spikes/qt_look/` | P15, P28, P30, P31 | light and dark, scaling, screen reader |
| 6 Desktop delivery | `setup`, owner-requested upgrade, autostart, shortcut and guide for Qt | P8, P12, P13, P32-P34 | actual upgrade/login start when requested; no source-deletion gate |
| 7 Final residue audit | confirm incremental GTK removal, import/package/test cleanup; move unrun Windows probe out of shipped app | R1-R7 | nothing new; no owner adoption prerequisite |

Dependencies: 0 before all; 1 before 4 and 6; 2 before 6; 3 before 4. Remove superseded GTK code
incrementally, not at a delayed Phase 7 adoption gate. Phases 4/5 and source deletion can proceed
while owner desktop checks are pending; unresolved checks limit parity claims, not source cleanup.

## 9. The Windows plan and its code

| Item | Verdict |
|---|---|
| STORY-SAYSO-19..26, SEC-014, SEC-015, C1-C3, ADR-0020, Switch's review | stay, parked until the owner's PC |
| `sayso/win/keys.py`, `native.py`, `tests/fake_windows.py`, win tests | stay; the character filter moves to the core only if a second user appears |
| `spikes/windows_trial/trial.py`, `test_trial.py`, `README.md` | parked outside the shipped app in Phase 7; run `python -m spikes.windows_trial.trial` from the checkout. Windows live execution is not a Linux completion dependency |
| `pyproject.toml` markers, SDLC Windows section | stay, amended by section 7 |
| `ARCH_SPRINT6.md` sections 3 (components), 5 (window) and 8 phases; ADR-0018 | superseded here and by ADR-0021 |
| `capture`, `sounds`, `app`, `window`, `settings`, `theme`, `talk`, `delivery` for Windows | not built: shared code covers them. Windows adds a text-entry adapter (probe, SEC-015, C1-C3), a hotkey adapter and a Start menu entry |
| `task.md` phases 2a onward | to be replaced by Mouse from section 8 |

### `pynput` on Windows: still a departure

The owner has asked more than once for neutral packages, so this was checked again against
`pynput` 1.8.2's source (not run):

*   **Typing:** its controller sends any character the layout can type unshifted as a **virtual
    key press** (`VkKeyScan`), not as Unicode. With a key physically held (hold to talk) those
    become shortcuts, and Caps Lock can change case. Our `SendInput` sends Unicode only.
*   **Key:** its listener is a low-level hook that sees every keystroke and cannot say a key is
    already taken, against STORY-SAYSO-19 and 21.
*   It would not help Linux: it does not work on Wayland.

So Windows keeps `RegisterHotKey` and `SendInput` through `ctypes` (ADR-0019, amended). Revisit
if the trial fails, or for macOS.

## 10. What was verified, and how

Run on this machine in scratch environments, offscreen, with throwaway scripts. The owner's
settings, running app and input method were not touched.

| Claim | Result |
|---|---|
| Qt dispatcher is GLib; `GLib.idle_add`, `timeout_add`, async D-Bus calls fire | verified (toolbox and host) |
| `Gio.Application` registered inside Qt receives `gapplication action ... toggle` and `launch` | verified with a throwaway app ID. D-Bus **activation** of a Qt process: not tested |
| Portal `Response` signal arrives under Qt (`CreateSession`, then closed) | verified. Binding a key was not tried (it shows a dialog) |
| SaySo's IBus engine under Qt: activate, preview, replace, forwarded key, key-up report, restore | verified against a **private** `ibus-daemon`, with a test client, not a real app |
| Super+Z portal press and release, real apps | **not verified** |
| `QtMultimedia`: PySide6-Addons only; default mic name; 24 kHz mono 16-bit; loads `.oga` | verified. Recording and playback **not run** |
| `sounddevice` needs system PortAudio on Linux | verified (import fails in the toolbox) |
| No tray on this desktop | verified (`StatusNotifierWatcher` has no owner) |
| `desktop-notifier` sending, replacing, withdrawing | **not verified** |
| No GTK loaded by core and Linux modules | verified (`/proc/self/maps`, offscreen). On a live Wayland session: not verified |
| `pynput` behaviour | read from source, not run |
| Clipboard write while unfocused, window raise on second start, theme following | **not verified** |

## 11. Needs the owner

Routine build approval is delegated to Tank. No new planning question is required.
Real desktop checks in section 8 establish runtime parity when the owner requests them.
Live launch/install/upgrade, commits and pushes remain explicit owner actions; none is a
prerequisite for deleting superseded GTK source or tests.

## 12. Open risks

1.  Super+Z hold and the portal release behaviour with a Qt process (same app ID, so no new
    approval is expected: unverified).
2.  `QtMultimedia` capture: dropouts, latency, or not following a default-device change
    mid-dictation as `parec` does.
3.  Wayland: clipboard without focus (P26) and raising the window (P13) may be weaker than
    in GTK.
4.  Qt screen reader support and system theme following on GNOME.
5.  `desktop-notifier` may not group or withdraw as GNOME did for `Gio.Notification`.
6.  Parity is large; rows not checked by the owner are reported as "built, not tried".
