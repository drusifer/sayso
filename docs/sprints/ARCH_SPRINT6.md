# Architecture Document: Sprint 6, SaySo on Windows

> **Parked, 2026-12-10.** The owner re-scoped the sprint to Linux parity first. See
> `ARCH_SPRINT6_PARITY.md`; its section 9 says what here still holds (SEC-014, SEC-015, C1-C3 and
> the Win32 design) and what is superseded (the component plan, window and phases).

*   **Status**: Smith Gate 2 approved; Switch design gate: no blocking findings. Amended 2026-12-10 for SEC-014, SEC-015, C1-C3, H1-H8 and SEC-007 (`agents/switch/reviews/sprint6.md#windows-design`)
*   **Author**: Morpheus
*   **Last Updated**: 2026-12-10
*   **Scope**: Sprint 6 Architecture (`USER_STORIES_SPRINT6.md`, STORY-SAYSO-19..26)

---

## 1. Executive Summary & System Overview

Windows support is a new package, `sayso/win/`, that plugs into the existing speech core through
hooks the core already has. The core is not copied and not wrapped in a platform layer. Linux
keeps its GTK window, IBus input method and behaviour.

Goals: dictate into the focused Windows app, toggle or hold a key, keep no copy of password
words, a Qt window, install without administrator rights.

Non-goals: Cleanup, `prompt`, `fix`, models, preview or replacement in the target field, tray,
macOS, a standalone `.exe`, Qt on Linux.

**Nothing in this design has run on Windows.** Every statement about Windows behaviour is a
design expectation until the owner reports it.

## 2. System Context & Boundaries

| Actor / system | Crosses the boundary by | Trust |
|---|---|---|
| Owner | key, window | trusted |
| Speech server | existing Kyutai WebSocket protocol; microphone audio out, words in | semi-trusted: its words are typed into other apps, so they are filtered (section 5) |
| Focused Windows app | `SendInput` Unicode keystrokes; UI Automation `IsPassword` query | untrusted; may be elevated or hung |
| Windows | global hot key, session lock messages, capture device, microphone consent, Start menu | platform |

The platform boundary is the set of things the core already takes as arguments:

| Core hook | Linux supplies | Windows supplies |
|---|---|---|
| `Dictation(new_stream, ...)` | `StreamingSTT` with `parec` | `StreamingSTT` with `sounddevice` capture |
| `Dictation(text_entry=...)` | `IBusTextEntry` | `win.delivery.Delivery` |
| `Dictation(cleanup=...)`, the per-dictation word handler | `CleanupMode` | the same `Delivery` object |
| `Dictation(setup_problem=...)` | server settings | server settings and microphone consent |
| `MicName(lookup=...)` | `pactl` | `sounddevice` device name |
| `server_config.load/save(config_file)` | default path | per-user Windows path |

### `gi` leakage (checked by importing with `gi` blocked)

| Module | Imports without `gi` | Windows use |
|---|---|---|
| `stt_stream`, `audio_level` | yes | reused |
| `dictation` | yes | reused, unchanged |
| `server_config`, `env_file`, `text_file` | yes | reused |
| `transcript`, `mic_name`, `former_name`, `__init__` | yes | reused (`former_name` is not called) |
| `sounds` | yes | cue names only; `paplay` player not used |
| `main` | yes (guarded import) | gets one `win32` dispatch |
| `talk_mode` | **no** (GLib at import; also writes GNOME autostart and speaks of Super+Z) | not used |
| `cleanup_mode` | **no** (through `field_replace`) | not used this sprint. Bringing Cleanup to Windows later needs `FieldReplacer` injected |
| `app`, `actions`, `window`, `settings_window` and other widgets | no | not used |

PyGObject is not a declared dependency, so Windows never installs it. A test imports every
`sayso.win` module with `gi` blocked to keep it that way.

## 3. Component & Container Architecture

One process. Only four shared files change:

1. `stt_stream.py`: an optional `open_capture` argument returning an object with the three things
   already used from the capture process (`stdout.read(n)`, `kill()`, `wait()`). Default unchanged.
2. `main.py`: first line of `main()` hands over to `sayso.win.app` when `sys.platform == "win32"`.
3. `pyproject.toml`: dependencies and package list (section 7).
4. `server_config.load`: an empty `legacy_file` means none (today `""` and `None` both fall back
   to the Linux legacy key file). Windows passes `""`; Linux behaviour is unchanged.

### Component Inventory (`sayso/win/`)

| Component | Responsibility | Inputs | Outputs |
|---|---|---|---|
| `native.py` | The only `ctypes` code: type text, claim and read the key, identify the foreground window and its elevation, session lock and suspend notices | calls | Win32 effects and results. Standard library only |
| `keys.py` | Candidate keys, their names; filter a word and turn it into UTF-16 units | text | units. Pure |
| `trial.py` | STORY-SAYSO-19 console program | key presses | sample text, console report |
| `delivery.py` | Type each word or refuse it as stale, decide whether to keep it, fill `Transcript` | words, probes, clock | keystrokes, `Transcript`, reasons for "not kept" and "not typed" |
| `password.py` | Is the focused element a password box: `PASSWORD`, `NOT_PASSWORD` or `UNKNOWN` | UI Automation (`comtypes`) | one of three values |
| `capture.py` | Microphone as 24 kHz mono PCM16 | `sounddevice` | bytes |
| `talk.py` | Key press and release to `Dictation.start/stop/toggle`; saved hold choice; fallback | key events | mic calls |
| `sounds.py` | Play ready, closed, failed with `winsound` and Windows' own `.wav` files | cue | sound or silence |
| `app.py` | Wiring, timers, one instance, lock handling, startup errors, log file | | |
| `window.py`, `settings.py`, `theme.py` | Qt window, Settings dialog, colours and style from the prototype | `Dictation` state | user actions |
| `start_menu.py` | `sayso setup` on Windows: the Start menu entry | | `.lnk` |

`trial.py`, `native.py`, `keys.py` and both `__init__.py` files use the standard library only, so
the trial runs from a copied folder with nothing installed but Python, and it tries the same
typing and key code the app will ship.

## 4. Runtime Interaction & Critical Flows

### Threads

| Thread | Does | Rule |
|---|---|---|
| Qt GUI | window, timers, hot key and session messages, every `Dictation` call | no other thread calls `Dictation` or touches a widget |
| Existing stream threads | microphone read, connection, receive | unchanged. `receive(word)` only puts into a queue |
| PortAudio callback | puts audio bytes into the capture queue | never blocks |
| Delivery worker (one) | for each word: probe, type, report | owns COM; a hung target app stalls typing, not the window |

There is no hook thread and no `pynput` listener: `RegisterHotKey` posts a message to the GUI
thread. Results go back to the GUI thread through a queue that `Dictation.sync()` empties every
250 ms.

### One dictation

1. Key message or Start button reaches `talk.py`, which calls `Dictation.start()` or `toggle()`.
2. `Delivery.activate()` succeeds at once; `begin()` clears `Transcript` and the flags and asks
   the worker for one password probe of the app in front (not of SaySo's window), so a browser
   wakes its accessibility before the first word. Only a `PASSWORD` answer is remembered.
3. The stream opens the microphone and connects, as on Linux.
4. Each word is queued with its dictation and arrival time (queue limit 500 words; more are
   dropped and the window says so). The worker filters it (section 5), cuts it at 256 characters
   and sends it with one `SendInput` call.
5. **Never type late (SEC-015).** The worker does not type a word when any of these is true.
   They are checked before the password probe and again immediately before `SendInput`:
   * (a) the mic has stopped (stop, release, or the stream ending by itself) and the foreground
     window is not the one that received this dictation's previous word, or, if none was typed,
     the one in front at stop. `release()` records that window; `finish()` records it when
     `release()` was never called (a stream that ends by itself).
   * (b) the session was locked or disconnected, or the machine suspended, since the dictation
     began. Before it calls `Dictation.stop()`, the app marks every dictation that can still
     deliver a word, including stopped ones whose words are still queued.
   * (c) more than 5 s have passed since the word arrived (a slow probe or a backlog).

   While the mic is on, words follow focus, as on Linux (20.2). Words of an earlier dictation
   still queued keep that dictation's state and are not added to the new Output text.
6. What is typed and kept:

| Case | Password check | Typed | Kept in Output text |
|---|---|---|---|
| SaySo's own window, or no foreground window | not asked | no | yes (C2) |
| stale by step 5 | not asked, or asked before it went stale | no, window says why | yes (C2) |
| elevated, or its level cannot be read | `PASSWORD` | no | no |
| elevated, or its level cannot be read | other | no, window says why | yes (C2) |
| normal | `NOT_PASSWORD` before and after typing | yes | yes |
| normal | `PASSWORD` or `UNKNOWN`, before or after | yes | no |

   "yes (C2)" means yes unless C2 below applies.
7. Retention rules (Switch's conditions):
   * **C1:** "kept unless known to be a password box" covers only words for which no keystroke
     was sent. A partly sent word counts as typed.
   * **C2:** once any probe in a dictation answered `PASSWORD` (the warm-up probe included), no
     word of that dictation that is not typed from then on is kept, **including the word that
     probe was asked for** (for example one that goes stale at the second check).
   * **C3:** "known" means a probe answered `PASSWORD`. An administrator window or the UAC prompt
     usually cannot be queried, so words spoken at a password box there stay readable in Output
     text until the next dictation or Quit. The guide says so.
8. Whenever a word is not kept or not typed, the window says why, telling "password box" apart
   from "could not tell". The first word not typed in a dictation also plays the failure sound
   once, except when SaySo's own window is in front. The decision is per word and never
   revisited, so a later focus change cannot bring a password word back (22.2).

### What counts as `NOT_PASSWORD` (SEC-014)

A UI Automation default is not an answer. `password.py` returns:

* `PASSWORD`: `IsPassword` was supplied and is true.
* `NOT_PASSWORD`: only if the focused element was obtained, **and** `IsPassword` read with
  `GetCurrentPropertyValueEx(..., ignoreDefaultValue=True)` is a real false, **and** the element
  is not a bare window or pane (its control type is neither Window nor Pane).
* `UNKNOWN`: everything else (not supplied, error, timeout, no element).

"A real false" means the returned value is the boolean `False`: the "not supported" value is an
object, so a plain truth test is not enough.

The probes before and after typing must also see the same focused element and the same
foreground window, otherwise the word is not kept (elements are compared with
`CompareElements`; if that fails they count as different). Each probe is fresh: no cached or late result
makes a word kept. `UIA` is created as `CUIAutomation8` with connection and transaction timeouts,
in the multithreaded apartment of the worker (`comtypes` is first imported on that thread).

### Key, hold and lock

* `RegisterHotKey` with `MOD_NOREPEAT` takes the key and **reports when it cannot** (19.5, 21.5).
* Release: while a held press is active, a 30 ms Qt timer reads `GetAsyncKeyState` for the key
  and its modifiers; any one coming up is a release. Only SaySo's own keys are read.
* Release while still connecting leaves the mic off (existing `stop()` behaviour).
* Session lock, console or remote disconnect (`WTSRegisterSessionNotification`) and suspend
  (`WM_POWERBROADCAST`) mark open dictations (step 5b) and call `Dictation.stop()` **in toggle
  and hold mode** (21.4 and Smith's note). If the registration fails, the window says that
  locking will not turn the mic off. `capture.kill()` closes the stream before it returns.
* If the key cannot be taken: a banner names it, hold is switched off for this run (saved choice
  kept), Start works, and the hint names no key.
* The key is taken from every other app while SaySo runs. The trial and the guide say so.
* A press while the mic is already on in hold mode does nothing; its release stops (21.4).

### Start and quit

* One instance: `QLockFile` in the settings folder decides; the second start allows the first to
  take the foreground, sends "show" over `QLocalServer`, and exits. (`QLocalServer` alone does
  not give exclusivity on Windows.) Windows may only flash the taskbar button: unverified. The
  server uses `UserAccessOption` and a per-user name, reads a bounded amount and ignores
  anything but "show".
* Quit or window close: unregister the key, `Dictation.shutdown()` (closes the capture), stop the
  worker and discard queued words.

### Trial (STORY-SAYSO-19, first deliverable)

On the Windows machine: `winget install -e --id Python.Python.3.13 --scope user`, copy the
checkout folder over, then in it `py -m sayso.win.trial`.

* Claims three candidates and says which it could not: `F9`, `Pause`, `Ctrl+Alt+Space` (one plain
  key, one rarely used key, one chord that tests typing with modifiers down).
* A press released within 0.5 s latches typing until the next press; a longer hold types until
  release. This covers 19.2 in one run; it is trial behaviour only.
* The sample is typed at most once per activation, so a missed second press cannot type for
  ever. It passes the same filter as dictated words.
* Types a fixed sample (capitals, punctuation, accented letters, a curly quote, one character
  outside the basic plane) one word at a time.
* Prints for each run: key, press, release noticed and after how long, modifiers still down
  afterwards, and whether the foreground window was elevated. It reads no other key, writes no
  file and uses no network.
* Closing it or Ctrl+C unregisters the keys. Each keystroke is sent down and up in one call, so
  none is left held.

The result picks the default key and settles 19.6. If release is not noticed, or the key repeats
into the app, the fallback is a low-level keyboard hook (`pynput`) and ADR-0019 is revisited. If
typing under a held key is unsafe, the owner is asked about typing on release (a buffer in
`delivery.py`; not built unless asked).

## 5. Interface & Contract Specifications

* **Commands (Windows):** `py -m sayso.win.trial`; `sayso` (start); `sayso setup` (add the Start
  menu entry, targeting the environment's `pythonw.exe -P -m sayso.win`, so no console and the
  working folder is not on the import path). `sayso/win/__main__.py` imports the app inside a
  `try` and reports a failure with a Win32 message box (25.5; `main.py`'s own imports would fail
  silently under `pythonw`). SaySo never requests elevation or `uiAccess`.
* **Files (`QStandardPaths.writableLocation`, expected `%LOCALAPPDATA%\sayso\`; an empty or
  relative result is an error, never ProgramData):** `stt.env` (same format and `check`/`save`
  rules as Linux), `talk-mode` (`hold` or `toggle`), `sayso.log` (size-capped, one old copy), the
  lock file.
* **Logging:** the file handler is never DEBUG and `websockets` stays at WARNING or above (its
  DEBUG output includes the key header). Delivery and probe errors are logged by type only. Tests
  show that neither the key nor words reach `sayso.log` or the start-up message box.
* **Capture contract:** `read(n)` returns audio, or `b""` when closed or after 2 s with no audio,
  which the core already reports as a lost microphone. Open failures are raised as `OSError`
  whose text says what to do in Windows.
* **Word handler contract (what `Dictation` already calls):** `activate`, `restore` (no-op),
  `close`, `begin -> passage.receive`, `drain`, `release`, `finish`, `sync`, `shutdown`,
  `processing = False`, `holding_engine = False`. `release` must be safe after `shutdown`.
* **Typed text:** `KEYEVENTF_UNICODE` only. Characters in Unicode categories Cc, Cf (except
  U+200C and U+200D, so every bidirectional control goes), Cs, Co, Cn, Zl and Zp are removed
  before both typing and Output text, so no server reply can press Enter or Tab (20.3) and
  copy and paste cannot carry a newline.
* **Window:** only the controls Windows has: state card, level, microphone name, Start or Stop,
  Hold to talk, Output text with Copy, Settings (address, key hidden unless revealed). A pure
  function turns `Dictation` state into title, hint and button (mic on, mic off, connecting, not
  connected), so it is tested without a window.
* **Accessibility and look:** accessible names on every control; visible focus; colours from one
  table whose contrast a test computes in light and dark; native title bar; fixed maximum content
  width; scroll area. Settings: Enter saves or shows why not; Esc with edits asks first.
* **Icons:** the few SVGs needed are shipped in the package (Adwaita symbolic or own drawings;
  attribution recorded). Fonts fall back to Segoe UI. No system path is read.

## 6. Cross-Cutting Concepts & Resilience

### Failure Modes & Error Handling

| Failure Mode | Trigger / Condition | System Behavior | User Impact | Blast Radius |
|---|---|---|---|---|
| No server set up, bad address | settings | mic not opened (existing message) | message, failure sound | one start |
| Rejected key, unreachable server | server | existing stream behaviour | "Not connected", never "Mic on"; sound | one dictation |
| No microphone, stream will not open | device | `OSError`, existing path | message, sound | one start |
| Microphone stops | unplugged | 2 s without audio ends the stream | message, sound | one dictation |
| Microphone access off | `CapabilityAccessManager` consent reads `Deny` | reported by `setup_problem` | message says which Windows setting | one start |
| Admin window in front | elevation check (`SendInput` itself does not report this block) | not typed | window message, sound once; kept (C2) | those words |
| Focus moved after stop, or word older than 5 s | step 5 | not typed | window message, sound once; kept (C2) | those words |
| Lock, disconnect or suspend | session or power message | mic off, queued words not typed | message on return; kept (C2) | that dictation |
| Lock notice cannot be registered | `WTSRegisterSessionNotification` fails | stated in the window | mic may stay on across a lock | session |
| Word queue full (500) | flood or stuck worker | extra words dropped | window says words were not typed | those words |
| Password check silent, slow or failing | UI Automation | bounded timeout, `UNKNOWN` | typed, not kept, window says so | those words |
| Release missed | admin window, lost message | next press and release, Stop, or lock closes it | mic on until then | one dictation |
| Key taken by another program | registration fails | fallback to toggle button | banner | hold and key |
| Sound file missing or fails | machine | ignored | silent | none |
| Start-up failure | any exception | message box (Qt, or Win32 if Qt will not import) | told why | app |
| Unreadable settings | file | existing fail-loud rules | message; file not replaced | settings |

### Security & Privacy (for Switch)

* **No keyboard monitoring.** No hook; Windows delivers only the registered key, and only SaySo's
  keys are polled (19.4).
* **Injected input** is server-controlled printable text in whatever has focus, including a
  terminal. Without Enter it cannot run a command by itself.
* **Focus race:** checking and typing are not atomic. The checks of step 5 and the two probes
  limit it; they cannot recall keystrokes already sent. Residual, stated in the guide: while the
  mic is on, a window that takes focus receives the words. The step 5 check compares windows, so
  after stop a different field or browser tab in the same window is not noticed.
* **Detection limit:** an app that reports a password box as an ordinary one is not detected; the
  guide says so. `UNKNOWN` is never kept.
* **Key at rest:** plain text in the user's profile, protected by its access list, as on Linux by
  file mode. Windows Credential Manager is not used (it would add a path Linux does not share).
* **Logs:** phases, error types, lengths. Never words or the key (section 5).
* **Pipe:** accepts only "show", current user only (section 4).
* **No elevation:** SaySo adds no privilege; a failed elevation check counts as elevated.

## 7. Technical Stack & SDLC / Build Impact

* **Languages & Runtime:** Python as declared (`>=3.11`); 3.13 recommended on Windows.
* **Declarations:**

| Package | Where | Why |
|---|---|---|
| `PySide6-Essentials>=6.8,<7` | dependencies, `sys_platform == 'win32'`; also `dev`, no marker (offscreen tests here) | window, timers, paths, single instance |
| `sounddevice>=0.5,<0.6` | dependencies, `sys_platform == 'win32'` | capture; Windows wheel carries a PortAudio binary; no numpy |
| `comtypes>=1.4,<2` | dependencies, `sys_platform == 'win32'` | UI Automation password check, Start menu `.lnk` |
| `openai>=1.0` | existing; add `sys_platform != 'win32'` | Cleanup only, not on Windows |
| `typesafe-sdk>=0.7,<0.8` | existing; add the bound and `sys_platform != 'win32'` | Jev only, not on Windows; pre-1.0 and receives a key and text |

  **SEC-007 decision:** the bounds and markers above. `!= 'win32'` leaves every non-Windows
  install as it is. `websockets` and `msgpack` stay shared and unchanged. The lockfile and
  `security-scan-python` target remain SEC-007's open follow-up (Switch, Tank), not this sprint;
  when added, the lock is scanned for Windows too.
  Add `sayso.win` (and its data) to `[tool.setuptools].packages`; the list is explicit, so
  without this `pipx install` leaves the package out.
* **Not used from the candidate list:** `pynput` (ADR-0019), `platformdirs` (Qt gives the same
  path), `psutil` (single instance and elevation do not need it).

### How it is tested on Linux

* Everything above `native.py`, `password.py` and `capture.py` takes them as arguments; tests
  give fakes. The existing fake server drives a whole dictation through `Delivery`.
* `native.py` and friends load Windows libraries inside functions, so they import here. Tests
  check structure sizes (fixed-width types; `INPUT` must be 40 bytes on 64-bit), UTF-16 units and
  filtering, and call order against a fake library object.
* Qt window and Settings run with `QT_QPA_PLATFORM=offscreen` (set in the test): names, focus
  order, contrast, hidden controls, Enter and Esc, narrow and wide.
* Guard tests: `sayso.win` imports with `gi` blocked; importing the Linux entry point loads no
  `sayso.win` and no `PySide6` (26.2).
* None of this shows that a Win32 call works. That is the owner's try.

### How the owner installs and runs it

```
winget install -e --id Python.Python.3.13 --scope user
py -m pip install --user pipx
py -m pipx ensurepath          (then open a new terminal)
py -m pipx install C:\path\to\sayso
sayso setup                    (adds SaySo to the Start menu)
```

Remove: delete the Start menu entry, `pipx uninstall sayso`, delete `%LOCALAPPDATA%\sayso`.
The checkout reaches the machine by copy, or by a push the owner asks for. Steps are unverified.

### Build-Environment Check (CRITICAL)

New language, package manager or runtime version: **No.** New make or Task target: **No.**
PEP 723 or `uv` scripts: **No** (the spike keeps its header). CI Windows runner: **not in this
sprint**; it needs a push, which is the owner's decision, and it could not test typing, the
microphone or password boxes anyway.

**Tank is needed, for a small Phase 0**, because the project gains a second platform and an
install path without `make`:

1. `docs/SDLC.md`: Windows toolchain and install, the dev-only Qt dependency, known deviation
   "Windows behaviour is not verified by any gate".
2. Prove `make distclean setup test lint` with PySide6 on this Python 3.15, and that offscreen
   Qt tests and the real-GTK tests can share one pytest process. If they cannot, Tank adds a
   second invocation inside `test`.
3. Check the built package contains `sayso.win` (empty in Phase 0) and that a Linux `pipx install`
   pulls nothing new.

### Phases (riskiest first; numbering as in `task.md`)

| Phase | Delivers | Stories | Owner tries |
|---|---|---|---|
| 0 (Tank) | SDLC, dependency declarations, empty `sayso.win` package, test run proven | 25.7, 26 | none |
| 1 | `native`, `keys`, `trial` (H1 filter, H6 elevation, H7), trial steps | 19 | key and typing |
| 2a | `Delivery` with SEC-015 (a) and (c), `password.py` (SEC-014, H5), C1-C3; fakes only | 20, 22 | none |
| 2b | capture hook, `talk` (toggle), `app` (H2-H4 capture, `legacy_file`), minimal window | 20 | first real dictation, password boxes |
| 3 | hold to talk, key fallback, lock and suspend (SEC-015 b, H4) | 21 | hold, lock |
| 4 | Settings, look, accessibility | 23, 24 | look, Narrator, scaling |
| 5 | `sayso setup`, one instance (H8), startup errors, guide | 25 | install from nothing |

STORY-SAYSO-26 is checked in every phase. Phase 2a may start before the owner reports on Phase 1
(with `F9` as a provisional key); Phase 3 is built either way and stays unverified without it.
Until Phase 3, locking the screen does not turn the mic off; the owner is told.

---

## 8. Architectural Decisions (ADRs) & Technical Debt

### Proposed ADR text (recorded in `docs/DECISIONS.md` as Proposed)

**ADR-0018: Windows is a package on the shared core, not a platform layer.** *Proposed.*
Context: SaySo is GTK and IBus end to end at the edges, while the stream and mic switch are
already free of both. Decision: Windows lives in `sayso/win/` and supplies the arguments
`Dictation` and `StreamingSTT` accept; the only core changes are an optional capture opener and
a way to load settings without the Linux legacy key file. Linux keeps its own window and input
method. Alternatives: abstract interfaces with Linux and Windows
implementations (rewrites working Linux code for no user gain); Qt on both (changes Linux,
and Qt gives no input method); a separate project (duplicates the stream protocol).
Consequences: some window strings and the hold-choice handling exist twice. macOS can supply the
same arguments later. Verification: guard tests on imports; existing tests unchanged.

**ADR-0019: Windows key and typing use Win32 through `ctypes`, not `pynput`.** *Proposed.*
Context: the owner prefers platform-neutral packages where they do the job. Here the job includes
saying when a key is taken (19.5, 21.5), not listening to other keys (19.4), never turning a
newline into Enter (20.3) and noticing administrator windows (20.9). `pynput` uses a low-level
keyboard hook, which sees every keystroke, cannot report a taken key, can be removed by Windows
if slow, and types control characters as keys; the administrator and password checks would need
Win32 code anyway. Decision: `RegisterHotKey`, `GetAsyncKeyState`, `SendInput`. Neutral packages
are used for the window (`PySide6`) and capture (`sounddevice`). Consequences: about one small
module of Win32 code that cannot be run here; macOS will need its own. Revisit if the trial
shows release is not noticed or the key leaks into apps.

**ADR-0020: On Windows, type even what cannot be kept, never type late, and keep only on a
positive answer.** *Proposed.* Context: there is no input method to ask about the field or to
bind text to it. Password detection is a UI Automation query that can fail or return a default,
and words can arrive seconds after the person has stopped and moved on. Decision: a typed word is
kept only on `NOT_PASSWORD` before and after typing, where `NOT_PASSWORD` needs a supplied (not
default) false from a focused element that is not a bare window or pane; every other answer is
`UNKNOWN`. A word never typed is kept unless a probe answered `PASSWORD`. A word is not typed
after stop into a different window, after a lock or suspend, more than 5 s after arriving, or into
an elevated window. Alternatives: type nothing when unsure (dictation silently stops in apps with
weak accessibility); bind a dictation to one window (breaks following focus and the Start
button); keep no Output text on Windows (loses 20.8). Consequences: more apps show "not kept",
a switch right after release leaves the last words only in Output text, and while the mic is on
words still follow focus. Verification: fake automation, foreground and clock tests for each
case; Switch Gate 5a; the owner's try.

### Acknowledged Technical Debt & Trade-offs

* Window strings ("Mic on", "Not connected") are written in both windows. Share them if a third
  user appears or they drift; moving them now edits the Linux window for nothing.
* A change of default microphone while SaySo runs may not be seen (PortAudio caches devices).
  Fix if the owner reports it.
* No Windows CI. Revisit after the first successful try, when the owner decides about pushing.

### Open risks

1. Release detection and key repeat with `RegisterHotKey`. The trial answers it.
2. Typing while a modifier is held (chord key). The trial answers it.
3. How many ordinary apps (terminals, editors, browsers just opened) give `UNKNOWN` under the
   strict rule, leaving Output text empty. Needs the owner's try after Phase 2b. Loosening the rule
   needs Switch; a default value is never trusted.
4. Microphone open delay may clip the first syllable in hold mode.
5. MME capture at 24 kHz, `winsound` file names and the consent registry value are assumed.
6. Everything marked [Windows] waits for the owner.

### Notes for Cypher (story text, not blocking)

*   20.2 must say that words arriving after stop are typed only while the same window is still in
    front; otherwise they stay in Output text (SEC-015). Smith checks it with the phase UAT.
*   20.9 and 22.3: add C1-C3; 20.9 retention and the once-only sound are testable here, so tag
    them [Both] (Smith).
*   The failure sound for stale words (section 4, step 8) extends 20.9's rule; Smith to confirm.
*   21.4's lock rule applies in toggle mode too (and suspend); it could move to STORY-SAYSO-20.
