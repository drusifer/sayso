- [x] **FIX-S9-2:** Show the active speech engine (`English (Local TinyASR)` / `Remote Kyutai server`) in the status area of both `sayso/ui/qml/Main.qml` (`appFooter` `RowLayout`: right-aligned plain-text helper-font `Label` `objectName: "speechEngineStatus"`, `text: window.view.local_model.engine_label`, `textFormat: Text.PlainText`, `font: window.helperFont`, `color: window.helperColor`, `Layout.alignment: Qt.AlignTop`, `Accessible.name: "Speech engine: " + text`, no bold override; all 11 geometry cases pass) and `sayso/tui/render.py` (`status_text()`: append `\nSpeech: {state.local_model.engine_label}` via plain `Text.append(..., style="grey50")`).
  (*Owner: Neo | Level: L1 | Trace: owner live UX request; STORY-SAYSO-37 | Verification: `bobp make test-q ARGS="tests/test_qt_layout.py tests/test_qt_preferences_geometry.py tests/test_tui.py"` and `bobp make lint`.*)

```bobp-handoff
{"version": 2, "loop": "FIX-S9-2", "kind": "fix", "step": "1 - implementation",
 "output": "Status-area speech engine indicator in Main.qml and tui/render.py with geometry/layout/TUI tests and lint PASS",
 "next": "Trin *qa verify FIX-S9-2"}
```

## Result
Neo added `speechEngineStatus` (`Text.PlainText`) in `Main.qml` `appFooter` and `Speech: ...` in `tui/render.py`.
Verified in same Trin/Switch/Morpheus pass (`118 passed, 1 skipped` incl. all 11 Qt geometry cases, lint `10.00/10`, gitleaks 420 commits / 0 leaks, `LOOP_IMPL: S/S/S/S/S`).
