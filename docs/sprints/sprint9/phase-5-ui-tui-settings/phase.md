# Phase 5: Settings, Shared Presentation, QML & TUI Surfaces

**Goal**: Expose the **Speech engine** switch, calm uncached prompt, explicit **Download models (~34 MiB)** / **Cancel** actions, live plain-text drafts, and visible 5-minute limit notices across Settings, `Main.qml`, and `sayso tui` via the single `AppPresentation` projection.

## Acceptance criteria

- Settings exposes **Speech engine** (**English (Local TinyASR)** vs **Remote Kyutai server**) distinct from **Cleanup models**, suppresses `"Speech server not set up"` in Local mode, preserves `stt.env` and legacy API key across switches without copying, fails loud on locked/unreadable `speech-engine` leaving files untouched, and closing Settings does not abort an intentional download (`STORY-SAYSO-37` AC1–AC7).
- `AppPresentation._project()` gates `draft` with `"" if private else cleanup.transcript.draft`, includes `draft` in `content` (`SEC-022`), supports `"info"` footer tone for calm uncached state, exposes `download_models()` / `cancel_download()`, and clears stale `"missing or damaged"` error on re-download ready (Smith carry-forward).
- `Main.qml` shows calm setup/progress/error row in `dictationCard` when Local and not ready, shows `outputCard` when draft-only before first `Commit` (Smith carry-forward), and sets explicit `textFormat: Text.PlainText` on every new `Label` in `Main.qml` and `Settings.qml` (`SEC-022`) (`STORY-SAYSO-36` AC2, `STORY-SAYSO-38` AC2).
- `sayso tui` adds `d` binding (download on `uncached`/`error`, cancel on `downloading`), mentions `[d]` and **Settings** alternative in uncached prompt (Smith carry-forward), shows `output-box` when draft-only before first `Commit`, renders `state.error` (including 5-min limit) and model status/progress visibly in `status_text`, and renders `state.draft` via `rich.text.Text` (no Rich markup f-strings, `SEC-022`) (`STORY-SAYSO-39` AC5).

## Constraints

- Zero duplicate timers or model-status state outside `AppPresentation` / `LocalModelManager`.
- Offscreen Qt and Textual unit tests only; no live network, mic, or desktop launches.
- Do not imply Russian/Ukrainian support or expose `en-ru-uk.tzf.gz` in user copy.

## Dependencies

- `phase-3-tinyasr-runtime` and `phase-4-tinyasr-runtime-gates` (`S9-4.1`–`S9-4.3`) passed.
