# Phase 7.1 source retirement handoff

Built 2026-12-11; Tank's final wheel/SDLC proof and independent final source gates remain required.

- Moved the remaining IBus entry/restoration, portal shortcut and Linux former-name migration into `sayso/linux/`. Updated composition, explicit setup, test imports and every native Popen barrier. Restoration argv now names `sayso.linux.ibus_restore`. No compatibility files/re-exports remain; existing logger identifiers are preserved.
- Moved the unrun Windows trial, its 35 synthetic tests and guide together to `spikes/windows_trial/`, without copies. Entry: `py -m spikes.windows_trial.trial` from a project copy; guide: `spikes/windows_trial/README.md`. The copied-project/no-site-packages test still proves standard-library-only import/refusal on Linux. Reusable `sayso.win.keys/native` remain; the app never imports the probe.
- New AST/source guards enforce gi only in Linux, Qt only in UI/system, ctypes only in Windows, platform checks in system/composition, no GTK and no production spike imports or retired paths. Fresh-process guards and native/privacy/late-result regressions remain.
- Removed stale tray/GTK comments and the obsolete ydotool temporary-path Ruff exemption. Tank added only the parked trial caller to Vulture inputs so retained reusable Windows APIs have their actual external usage scanned; no ignores, dummy callers or runtime/package inclusion.

Verification:

- New boundary guards failed before the moves, then passed.
- Boundary/fresh-import/parked-probe checks: **41 passed, 1.01 s**.
- Affected Linux/native/privacy/Qt/migration checks: **238 passed, 6.77 s**.
- Final `bobp make test ARGS='-q tests spikes/windows_trial/test_trial.py --durations=10'`: **897 passed, 1 skipped, 17 subtests, 18.56 s**. This includes all 35 moved probe tests; the default production `tests/` suite intentionally excludes them rather than deleting their coverage.
- Tank's current `bobp make lint`: **PASS**, 11:51:57. No source changes afterward. `git diff --check` and shipped-source scans clean.

Source/test edits and build commands are idle. Tank has the final source snapshot for wheel proof (Linux modules present; root aliases, trial/spikes and D-Bus service excluded; reusable Windows modules present). Parent routes Trin final retained-coverage/boundary checks, Switch and Morpheus; Morpheus owns final empty-ledger reconciliation.

No owner config/input, real microphone/model/app, install, screenshots, commit or push. O1–O6 desktop checks remain open: this is source built and synthetically checked, not a claim of real-desktop parity. The parked Windows result and later probe deletion remain Windows follow-up.
