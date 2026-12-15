# Sprint 7 Task Board: Terminal UI on the shared presentation

* **Goal**: A `sayso tui` front end (Textual) that drives the same `AppPresentation` and runtime as the Qt app: mic status and level, live output, cleanup/compare controls, diff with copy/choose. One shared implementation; no parallel presenter, state store or rules.
* **Tier**: Tier 2 spike-first. Phase 0 is a time-boxed decision gate; later phases are only planned in detail once it passes.
* **Branch**: `main`; no commit, push, install or release without the owner's request (SDLC §6).
* **Status**: Phase 0 PASSED 2026-12-14 (option A, ADR-0024). Phases 1-4 built; tests 914 pass, lint clean. Owner check O1 (real mic, IBus, Super+Z, wl-copy) unrun.
* **Parked**: Settings editing, SSH/headless dictation, attach-to-running-instance.

## Assumptions (change these and the plan changes)

1. The TUI is a **control and review panel beside the existing flow** (Super+Z, IBus into the focused app), not a text sink. Starting the mic from inside the terminal types into the terminal itself.
2. The TUI **owns its runtime** (one process, same as the Qt app). It does not attach to a running SaySo.
3. Textual is an **optional extra** (`pip install sayso[tui]`), never a core dependency.
4. `AppPresentation`/`PresentationState` are reused unchanged unless Phase 0 shows a real defect.

## Findings that shape the plan (read from source, 2026-12-14)

* `sayso/presentation.py` is Qt-free: frozen `PresentationState`, plain actions, `refresh()` polled on a timer. Reusable as is.
* `create_runtime()` is not toolkit-neutral. Three seams:
  * **Qt**: `system/audio.py` (`QAudioSource`, needs the owner thread's event loop), `system/sounds.py` (`QMediaPlayer`), `system/instance.py` (Qt local socket).
  * **GLib**: `linux/ibus_engine.py` and `linux/portal_shortcut.py` use `GLib.idle_add/timeout_add` and Gio D-Bus. `ui/application.py` already requires "Qt's GLib event dispatcher". An asyncio-only TUI would silently never dispatch IBus commits or Super+Z.
  * **Qt-free already**: `system/notify.py` (own asyncio thread), `StreamingSTT` (takes any Popen-shaped `open_capture`).
* So the real question is **which event loop hosts the runtime**, not the widgets.

## Stage 0: gates

- [x] **S0.1 (L1)** Confirm `docs/SDLC.md` exists. **Owner:** Mouse.
- [ ] **S0.2 (L2)** Owner confirms or changes the four assumptions above. **Owner:** owner.
- [ ] **S0.3 (L2)** Review this plan and ordering. **Owner:** Morpheus.

## Phase 0: loop-hosting spike (decision gate, time-box one session)

Goal: pick how the runtime and Textual share a process. Build the smallest throwaway in `spikes/tui_host/`; the winner is rebuilt properly in Phase 1.

- [x] **0.1 (L3)** Option **A: Qt/GLib loop on the main thread, Textual on it via `PySide6.QtAsyncio`** (or a QTimer pump). No change to runtime, audio, sounds, IBus or portal. Prove: Textual renders and takes keys; `QAudioSource` reads; a GLib `idle_add` fires; `refresh()` ticks. **Owner:** Neo. **Verification:** spike script, headless where possible (Textual `run_test`), `QT_QPA_PLATFORM=offscreen`.
- [x] **0.2 (L3)** Option **B: Textual on the main thread, Qt/GLib loop in a worker thread** (not built: A passed) that owns the runtime. Prove thread-affinity rules for `AudioService` and the IBus engine; the TUI reads only the frozen state and posts actions through a queue. **Owner:** Neo.
- [x] **0.3 (L3)** Option **C: ports** (not built: A passed). Qt-free `open_capture` over `parec` (present at `/usr/bin/parec`; `pw-record` is not), no-op or `paplay` sounds, and a GLib loop thread for IBus/portal. Largest change; only if A and B both fail. **Owner:** Neo.
- [x] **0.4 (L2)** Decision note (ADR-0024): pick one, record the reason and rejected options in `docs/DECISIONS.md` as the next ADR. Prefer A, then B; C only with an owner OK because it creates a second capture path (keep-it-DRY). **Owner:** Morpheus.

**Gate:** if none of A/B/C works without forking runtime behavior, stop and report. No later phase starts.

## Phase 1: runtime host and entry

*Depends on Phase 0. Detail depends on the winner; the shape below holds for A and B.*

- [x] **1.1 (L3)** Factor the host-specific part of `ui/application.py` (loop requirement check, runtime creation, close order) so Qt and TUI share it; no copy. **Owner:** Neo. **Verification:** existing Qt tests unchanged and green; `make test`, `make lint`.
- [x] **1.2 (L2)** `sayso/tui/` package, `tui` extra in `pyproject.toml`, `sayso tui` verb routed in `cli.py` (fixed-verb list, not sent over the Qt command channel). Missing Textual gives a one-line install hint. **Owner:** Neo.
- [x] **1.3 (L2)** Single-instance rule: the TUI refuses to start while the Qt app owns the command channel or IBus engine, with a clear message. **Owner:** Neo. **Trace:** two owners of one IBus engine is the failure to prevent.

## Phase 2: main screen

- [x] **2.1 (L2)** Status line, device name, error, and level meter from `StateView`/`runtime.dictation.level`; 250 ms timer calls `refresh()` and re-renders only when `state.revision` or level changes. **Owner:** Neo.
- [x] **2.2 (L2)** Output pane (`state.transcript`) and keys: space toggles the mic, `h` hold, `c` cleanup, `m` model, `q` quit. Respect `toggle_enabled`. **Owner:** Neo.
- [x] **2.3 (L2)** Private state renders blank, same as Qt (`presentation_private`); a test asserts no text reaches the screen. **Owner:** Neo, Switch review.

## Phase 3: cleanup, compare and diff

- [x] **3.1 (L3)** Diff view from `cleanup.diff` segments (Rich `Text` styles, no HTML); copy and choose through `copy_result`/`choose_result` with the revision check; clipboard through a host port (OSC 52 plus `wl-copy` fallback). **Owner:** Neo.
- [x] **3.2 (L3)** Comparison grid from `ComparisonState.results`, keyed by model name like `ComparisonModel`, so rows keep selection across polls. **Owner:** Neo.
- [x] **3.3 (L2)** Recovery actions via `copy_recovery` (output, cleaned, old, said). **Owner:** Neo.

## Phase 4: close-out

- [x] **4.1 (L2)** Tests: Textual `run_test` pilot against fake runtime (`tests/fakes.py`), no display, no mic. **Owner:** Trin.
- [x] **4.2 (L1)** `docs/ARCH.md` module table, `docs/USER_GUIDE.md` section, README line, `docs/architecture/QML_PRESENTATION.md` note that a second host now consumes the same state. **Owner:** Oracle.
- [ ] **4.3 (L1)** Owner check O1: real dictation with the TUI open beside a target app; IBus restored on quit; Super+Z still works. Unrun until the owner asks.

## Gates per coding phase

Trin `*qa uat` → Switch `*sec review` (dependency add in Phase 1; privacy in 2.3) → Morpheus `*lead review` (DRY: no second presenter, state store or capture path). `make test` and `make lint` must pass; do not advance past a failed gate.

## Risks

| Risk | Mitigation |
|---|---|
| Textual's asyncio does not coexist with Qt/GLib loops (Phase 0) | Three options tried in order; hard stop if none is clean |
| TUI and Qt app both claim the IBus engine | 1.3 refuses to start; explicit message |
| Terminal receives its own dictation | Documented in USER_GUIDE; mic start from the TUI is allowed but warned |
| Clipboard from a terminal is unreliable | OSC 52 plus `wl-copy`; failure shown, never silent |
| New dependency (SEC-007 area) | Optional extra, pinned range, Switch dependency review |
