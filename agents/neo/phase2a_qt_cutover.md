# Phase 2a and slice Q — Qt-only source handoff

Neo, 2026-12-10. Supersedes Phase 1's GTK fallback/preview design. Independent gates pending.

## Delivered

`sayso.main` now routes to the one Qt application. There is no GTK SaySo shell, preview
compatibility bridge, old-owner stop path or legacy Gio action export. Startup only performs a
bounded read-only `NameHasOwner` check and refuses a running installed owner. The neutral
instance channel and verbs remain Phase 2b. No installed app or desktop setup was changed.

`system/audio.py` captures 24 kHz mono PCM16 via QAudioSource and follows default-device changes
with QMediaDevices plus a 2-second poll. Hardware calls stay on the Qt owner thread. The pure
`CaptureBuffer` bounds pending raw audio to 640 ms, wakes a reader on stop, treats a 2-second
stall as lost capture and discards stale samples. StreamingSTT receives the capture factory and
retains its existing 5-second reconnect buffer. All subprocess capture code moved out of
production; synthetic transport tests inject a process adapter from `tests/fakes.py`.

`system/sounds.py` uses QMediaPlayer/QAudioOutput on the Qt thread. Pure `CueQueue` coalesces four
status cues and bounds pending playback. Files remain system-sound data; missing sounds/player
are silent. Timer, error and end-of-media paths advance or stop playback without subprocesses.

`system/notify.py` uses one bounded/coalesced asyncio worker with desktop-notifier. Status kinds
are fixed; arbitrary errors/keys/words are converted to fixed safe notification text before
queuing. Pending work is bounded to one item per kind. Same-kind replacement is serialized
clear-old then send-new, with generations rejecting stale work and a timeout for backend calls.
This is the accepted brief-gap behavior, not atomic replacement. Failure logging is type-only;
dependency body/traceback logs are suppressed. Runtime teardown can send a fixed safe warning
for quit-interrupted cleanup. Changed problem errors are separately notified.

Qt uses these neutral defaults directly. `cleanup_view.py` is a real toolkit-free snapshot
feeding Qt's cleanup status; it retains mode/recovery contracts for later controls. Correction
clipboard callbacks stop after Quit. Runtime close releases dictation/hotkey/sounds/audio and
notifications even if independent cleanup fails.

## Removed, preserved, pending

Deleted GTK application/actions/window/settings/compare/diff/meter/transcript/text-box/fields
modules, legacy sounds/mic-name modules, old restart/preview bridge and their obsolete tests.
Trin's `agents/trin/gtk_retirement_mapping.md` maps the retirement. Preserved pure rules-file,
notification-decision and command/Desk assertions; rewrote main composition tests against fake
neutral services. All native IBus, privacy, replacement, model and process tests remain.

Missing Qt settings, model comparison, recovery/diff controls and segmented meter rendering
remain explicit Phase 4/5 requirements. The meter's 20-segment/.28/.52/.04 scale and labels were
moved as pure data to `audio_level.py`. No full feature-parity or desktop behavior claim.

Exactly three temporary per-symbol Vulture annotations remain: `CleanupMode.set_model`,
`CleanupMode.choose`, `Comparison.set_model_on` (`V105`). Wire them and remove the annotations
in Phase 4. Ruff `external=["V"]` preserves Vulture annotations, per Ruff's supported interop;
it suppresses no Ruff rule. Public settings-file/diff APIs are explicitly exported with
`__all__`; no dummy calls or blanket Vulture exclusions. Record these deadlines in the ledger
at architecture review. Existing core tests still cover these deferred APIs.

## Evidence and current fix

- Service/Qt/core focused run: 59 passed during integration; final affected run including real
  synthetic transport adapter: **50 passed in 3.75 s**.
- Full Qt/core regression: **752 passed, 1 skipped, 17 subtests**, 93% coverage, **14.77 s**,
  `bobp make test ARGS='-q --durations=10'`. The count changed because GTK/legacy-tool suites
  were retired with their implementation; see mapping and pending UI gaps above.
- One later P18 changed-error regression was written red then fixed; Qt/notifier focused run
  **15 passed in 0.52 s**, then lint passed. No unchanged full-suite repeat.
- Source scan found no Gtk/Gdk/Adw imports, legacy stop-running/Gio application/action path, or
  parec/paplay/pactl references. `git diff --check` passed.
- QA then reproduced H4 odd oversized buffer truncation: cap8 + `abcdefghijk` shifted PCM
  alignment. Surgical fix now computes whole-sample discard across old+incoming data before
  slicing, preserving `efghij` and trailing `k` for the next byte. Trin's red test was supplied
  first; combined QA buffer/audio/notification checks passed **18 in 0.55 s**, including new
  worker ownership, device removal, stale generation, clear failure and timeout cases.

No live microphone, sound, notification, app launch, screenshot, model call, install or input
method action was run in this slice. The earlier Phase 1 helper-isolation incident remains in
its report; no compensation was attempted.

## Next

Post-QA maintainability pass: Extract Method `_deliver` from `Notifications._work` without
changing notice ordering, generations, timeouts or failure handling. Radon is now **B8/B8**
for `_work`/`_deliver` (was C15 loop); notifier tests **7 passed in 0.39 s**, final lint
**PASS 21:55:17**, diff check clean. No full regression repeated for this extraction.

Finish the H4 affected recheck, then Trin verifies service ordering/timeouts, source retirement
mapping and capture ownership. Switch and Morpheus gates follow. Phase 2b supplies the real
neutral instance/command channel; O1/O2 desktop checks remain unverified.
