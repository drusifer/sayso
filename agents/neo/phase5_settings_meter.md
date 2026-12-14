# Phase 5 handoff

Built 2026-12-11; independent gates and owner O5 remain pending.

QA follow-up (11:22): Trin caught the original 80 ms meter cadence being folded into
the 250 ms controller refresh, slowing the .04 decay. Her timer regression failed
before the fix. `AppSession.meter_timer` now updates only the meter every 80 ms;
the 250 ms refresh no longer updates it, initialization updates once, and close
stops both timers. QA settings/meter subset **21 passed, 0.70 s**; final lint
**PASS, 11:22:49**. QA then added four unreadable-group edited-Save cases: each
rejects before any unrelated write. Strengthened the expected exception to name
the affected file while fixing formatting: **4 passed, 0.43 s**, final lint
**PASS, 11:23:50**. No full 871-test repeat; no active commands or edits.

- `settings.py` owns the draft and whole-form validation, using existing server/model/rules/names APIs and formats. Only edited settings are saved; unchanged Save creates no files and never copies a legacy key. Unreadable groups stay locked and explained. Explicit Restore may repair a rules override, only on Save. Every edited value and readable target is checked before any write. Filesystem failures are reported; multi-file writes are not an atomic transaction.
- Qt `SettingsDialog` has the address, hidden/revealable key, all five provider models, rules/restore and names. Cancel/close/Escape discard; Enter in a line field saves. Non-Save buttons cannot become the default (a red offscreen test caught Restore taking Enter). Labels have buddies; Alt+D focuses Address. Reopening reads current files, with one visible dialog; main-window close dismisses it.
- `audio_level.meter_state` preserves the existing 20-segment count, .28/.52 thresholds, .04 fall and minimum one quiet segment. Qt `LevelMeter` binds these to colours and accessible words/count. It reads `Dictation.level` while the server is unreachable and clears on mic off. Default microphone names remain live and literal/wrapped.
- Required prototype colours/rounded controls/focus styles live once in `ui/theme.py`; the window follows Qt's system colour-scheme signal. System fonts/native controls remain. Narrow/wide main sizing and vertical-only scroll areas remain; offscreen narrow/focus/tab checks pass.
- Deleted `spikes/qt_look/qt_look.py` and its 18 static PNGs after extracting required styling. No prototype imports/assets or duplicated settings/diff/meter logic remain. Duplicate ledger updated. No dependency or package additions.

Verification:

- Missing settings/meter modules confirmed red before implementation.
- Settings core/dialog: 13 passed; combined settings/meter/theme/existing Qt: 57 passed, 1.78 s.
- `bobp make test ARGS='-q --durations=10'`: **871 passed, 1 skipped, 17 subtests, 17.63 s**.
- Final settings/meter subset after the microphone-label wrapping adjustment: **20 passed, 0.60 s**.
- Final `bobp make lint`: **PASS**, 11:19:25. New code A/B complexity; no broad suppressions. Source/deletion scan and `git diff --check` clean.

All config tests use temporary files, existing native barriers remain, and Qt uses offscreen clipboard/windows. No owner config/input, real mic/model/app, install, screenshots, commit or push. No active commands or edits remain.

Next: Trin Phase 5 P15/P28/P30/P31/H6 and retired-settings/meter contract mapping, then Switch/Morpheus. Real desktop theme/scaling/keyboard/screen-reader acceptance O5 is open. Desktop setup/upgrade is Phase 6; this phase installs nothing.
