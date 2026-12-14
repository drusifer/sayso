# Phase 4 main-window handoff

Built 2026-12-11; independent gates and Trin's 4.3 coverage mapping remain pending.

- Qt `CleanupPanel` forwards actual Cleanup/model/Compare controls to the existing core. Status, verdict, prompt/fix recovery and copy labels use shared values. Model/context/preview decisions remain in the core; the widgets read no external field.
- `DiffText` inserts literal text with `QTextCursor`, never HTML. Removed text is struck on red, additions green; the first change is revealed. Click chooses, dragging selects. Unchanged refreshes preserve selection/scroll.
- `ComparisonPanel` maintains two cells per row, locked primary checkbox, per-model copies, scores/star and pick/choice outlines. Choices reach `CleanupMode.choose`, never the external field; late primary/comparison results preserve the choice and privacy guards.
- Transcript rendering now uses `Transcript.streamed` to distinguish append from replacement, including replacements beginning with the old text. Output stays plain/read-only, commands italic, replacements start at the top.
- Real callers replace all three temporary V105 annotations; their Ruff preservation setting is removed. Wiring ledger updated. The star is now the supported text glyph `★`, rather than the missing color-emoji glyph. No dependency/package additions.

Evidence:

- Tests first: missing DiffText collection failure before widget implementation; prefix-preserving replacement regression red before the streamed-state fix.
- First Qt bindings: 23 passed; expanded affected core/UI batch: 92 passed in 0.88 s.
- Final main-screen file: 24 passed in 0.70 s, including real temporary-file preference persistence, current-session snapshot, mode/context/manual recovery, unavailable/no-edit/moved/private/error cases, fix automatic recovery copy, and stale model/comparison results.
- Integration `bobp make test ARGS='-q --durations=10'`: 850 passed, 1 skipped, 17 subtests; two failures were exact old emoji-star expectations (17.38 s). Updated those glyph assertions, retaining score/picked/unpicked checks. Final affected `tests/test_qt_cleanup.py tests/test_qt_app.py tests/test_best_cleanup.py`: **66 passed, 1.18 s**. No unchanged full repeat.
- Final `bobp make lint`: **PASS**, 11:04:54. New UI methods are A/B complexity; no suppressions. `git diff --check` and source scan for GTK/HTML insertion/deferred annotations are clean.

All tests use offscreen Qt clipboard, temporary settings and fake fields/models/native boundaries. The new fixture explicitly refuses native Popen. No real app, microphone/model, owner config/input/clipboard, install, screenshots, commit or push. No active commands or source edits remain.

Next: Trin 4.3 smoke absorption/retirement map and Phase 4 verification, then Switch/Morpheus. Settings/meter/theme/accessibility stay Phase 5; real cross-app preview/replacement and unfocused Wayland clipboard acceptance O4 remain open.
