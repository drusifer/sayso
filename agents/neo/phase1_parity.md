# Linux parity Phase 1 implementation handoff

2026-12-10, Neo. Built, pending independent Trin/Switch/Morpheus gates and owner desktop check O1.

## Changes

- Extracted `controller.py`: toolkit-free toggle/poll rules, shared state presentation/strings,
  notification decision and resource shutdown. GTK adapters now import the moved behavior.
- Moved main's composition to `runtime.py`, used by GTK and Qt; model/dictation/IBus wiring has
  one implementation. Linux dependencies remain at their old locations until Phase 7.
- Removed talk-mode's GLib path dependency. Preview passes `manage_autostart=False` so starting
  it or changing modes cannot overwrite/remove the installed login entry. Shared talk-mode
  preference still saves when the user changes the switch.
- Added `ui/window.py`, `ui/app.py`, `ui/preview.py`: minimal status/error, toggle/hold,
  read-only literal Output text, copy, Quit. Shared controller is polled by a Qt timer;
  dispatcher guard and input-method environment cleanup precede live startup. Handled signals
  and window/application quit use idempotent teardown.
- Added `linux/dbus_preview.py`: reuse bounded graceful old-owner shutdown, acquire Gio name
  without takeover, reject a racing owner, export legacy show/toggle/hold/quit actions. No
  setup/install/shortcut/autostart rewrite. Added package declarations for real new directories.

The `preview` target is now runnable but **was not run**. It stops installed GTK, shares its
settings, and offers only the Phase 1 controls. Quit preview, then launch installed SaySo or
press Super+Z to return to GTK. Preview leaves the installed shortcut and autostart entry intact;
shared hold preference changes are read by GTK on its next start. Saved cleanup settings are
still honored by the shared core; full cleanup/settings/compare UI follows in later phases.

## Verification

- Controller and Qt/bridge tests started red (missing modules), then 32 affected tests passed.
- Expanded import/signal/private/late-result/lifecycle run: 24 passed; new tests use fakes and
  Qt offscreen. A temporary import-guard failure was the test harness assuming nonexistent
  `gi.repository.__getattr__`; the fixed MetaPathFinder guard passes. It did not detect an
  application GTK import.
- `bobp make lint`: PASS (includes duplicate-code). Initial copied teardown was replaced with
  the single shared `release_resources`; dead GTK `_offline` state removed.
- `bobp make test ARGS='-q --durations=10'`: **786 passed, 1 skipped, 2 failed**, 33 warnings,
  17 subtests passed, 19.75 s. Only the documented locked-screen GTK pair failed:
  `TestCleanupWindow::test_real_cleanup_action_persists_and_is_independent` and
  `::test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append`.
  Read-only `org.gnome.ScreenSaver.GetActive` returned `(true,)`. Tank is validating those
  on a private display. No claims that full regression is green yet. Latest log was
  `build/build.out`; later targets replace that file.
- `git diff --check`: PASS. Tank fixed Taskfile test selection; filenames now select tests.
  No additional unchanged baselines should be rerun.

## Test-isolation incident and fix

In the first passing expanded 24-test run, the two new controller-flow tests called
`DictationController.shutdown()` using `Desk`'s synthetic `IBusTextEntry` factory. Its real
`close()` calls `subprocess.Popen([sys.executable, '-m', 'sayso.ibus_restore', self._previous],
start_new_session=True)`. The synthetic previous engine is `xkb:us::eng`; `ibus_restore`
waits one second and attempts `IBus.Bus().set_global_engine(name)`. Therefore the tests could
have attempted to change the owner's input method. No surviving helper process was found;
successful execution or actual input-method impact was not established. Do not claim it was
untouched, and do not make a compensating change.

The fixture now wraps shutdown with a mock of `sayso.ibus_engine.subprocess.Popen`, so the final
full run launches no real helper from these new tests. Other new fixtures use fake bus/resources,
temporary paths, offscreen Qt, or import-only subprocesses. Trin must independently verify this
isolation boundary. No app install, real preview, microphone, model or screenshot action ran.

## Next

Await Tank's safe private-display result, then Trin verifies Phase 1 P/H traces and fixture
isolation, Switch reviews ownership/privacy, and Morpheus reviews the shared boundaries. O1
real desktop checks remain unverified. Do not start Phase 2a before those gates clear.
