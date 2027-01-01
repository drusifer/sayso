# Architecture Document: Sprint 9 — Local TinyASR CPU Dictation

*   **Status**: Draft — awaiting Oracle ADR recording, Smith Gate 2, and Switch Gate 2b
*   **Author**: Morpheus
*   **Last Updated**: 2026-12-31
*   **Scope**: Sprint 9 Architecture (`STORY-SAYSO-35` through `STORY-SAYSO-39`)
*   **Related**: [USER_STORIES_SPRINT9.md](USER_STORIES_SPRINT9.md), [SDLC.md](../SDLC.md), [DECISIONS.md](../DECISIONS.md) (`ADR-0021`–`ADR-0029`)

---

## 1. Executive Summary & System Overview

Sprint 9 adds **Local TinyASR** (`tinyasr>=0.3,<0.4`, English `en`) as a standalone CPU speech-to-text engine alongside **Remote Kyutai server**. A user with no Kyutai server can install SaySo, explicitly download two checksum-verified model files once (~33.8 MiB total), and dictate offline in English across Linux, Windows, and `sayso tui` without Rust, Cargo, or FFmpeg.

### Design Principles
- **One seam, zero OS-edge churn:** Plug Local TinyASR behind `Dictation`'s existing `new_stream` factory and keep `ibus_engine.py`, `field_replace.py`, `win/text_entry.py`, `win/replacer.py`, `linux/host.py`, `win/host.py`, `portal_shortcut.py`, and `win_hotkey.py` untouched.
- **KISS & DRY:** Reuse `text_file.py`, `audio_level.py`, `stt_stream.pcm16_to_floats`, `platformdirs`, `AppPresentation`, and `PresentationState` as the single source of truth for desktop QML, Settings, and `sayso tui`.
- **Honest boundaries:** Zero silent fallback between engines, zero auto-downloads, zero network requests once cached (with Cleanup off), zero draft words sent to external apps or cleanup LLMs, and zero dictated text or audio in logs or notifications.

### Non-Goals (Deferred)
Language selection and `tinylid` download; automatic rollover past TinyASR's 5-minute session cap; silent resampling when a microphone rejects 16 kHz mono PCM16; model cache-management UI; bundling weights in the wheel/repo; custom model path pickers; GPU acceleration; macOS acceptance or Windows installer packaging.

---

## 2. System Context & Boundaries

```mermaid
flowchart LR
    User["User (GUI / Settings / TUI / Hotkey)"] --> Shell["Qt Quick (Main/Settings) or Textual TUI"]
    Shell --> Pres["AppPresentation & SettingsEditor"]
    Pres --> EngineCfg["speech_engine.py (speech-engine)"]
    Pres --> ServerCfg["server_config.py (stt.env / legacy)"]
    Pres --> Models["local_models.py (Explicit HTTPS Download & Cache)"]
    Models -->|"User action only (HTTPS + SHA-256)"| GH["raw.githubusercontent.com/dkaraush/tinyasr (pinned commit)"]
    Models --> Cache["platformdirs user_cache_dir/sayso/tinyasr"]
    Pres --> Dict["Dictation + CleanupMode"]
    Dict --> Audio["AudioService (16 kHz / 24 kHz PCM16)"]
    Dict -->|"engine=remote"| Kyutai["StreamingSTT -> Kyutai moshi-server"]
    Dict -->|"engine=local (offline=True)"| Tiny["TinyAsrStream -> LocalAsrEngine (1 warm Model)"]
    Tiny --> Cache
    Dict --> Edge["Unchanged OS Text Entry (IBus / Win SendInput)"]
```

### Trust & Network Boundaries
- **Model download boundary (`local_models.py`):** The *only* outbound network path introduced in Sprint 9. Triggered exclusively by an explicit user action; never runs at startup, on engine switch, on `Start`/hotkey, or while Remote Kyutai is active. Allowlists exactly two pinned HTTPS files (`en-ru-uk.tzf.gz` ~31.9 MiB and `silero_vad.onnx.gz` ~1.9 MiB; never `tinylid`), enforces byte caps (compressed and decompressed) and SHA-256 verification before atomic commit to cache.
- **Local inference boundary (`tiny_asr_stream.py`):** Instantiates `tinyasr.Model` with `offline=True` (or verified explicit local paths verified in Tank Phase 0) so TinyASR can never trigger hidden downloads or outbound requests.
- **Credentials & config boundary (`speech_engine.py` + `server_config.py`):** Engine selection lives in its own `speech-engine` file. Existing `stt.env` and legacy `~/.config/pi-patch/stt.env` are never rewritten when switching to Local TinyASR, and legacy API keys are never copied into `stt.env`.
- **Privacy boundary (`Transcript` / `CleanupMode` / `notification_text.py`):** Revisable `Partial` drafts never enter `text_entry.commit_passage`, `BoxMemory`, `CleanupMode.session.text`, `Copy`, logs, or desktop notifications. Password/private fields suppress both finalized words and pending drafts.
- **Existing OS edge boundary:** Target apps receive finalized `Commit` words only, wrapped identically to Kyutai words (including Windows `Word(word)` arrival timestamping at commit time so long continuous phrases do not expire).

---

## 3. Component & Container Architecture

### New Modules (3 small, cohesive modules)

| Module | Single Responsibility | Inputs | Outputs |
|---|---|---|---|
| `sayso/speech_engine.py` | Persist and validate selected speech engine (`local` or `remote`) with fresh-vs-existing default rule | `speech-engine`, existence of `stt.env` / legacy `stt.env` | `LOCAL` / `REMOTE`, label, or fail-loud `ValueError` |
| `sayso/local_models.py` | Pinned two-file cache inspection, SHA-256 verification, and explicit cancellable HTTPS download state machine | User `start_download()` / `cancel()`, cache dir | `ModelSnapshot` (`status`, byte progress, error), verified local paths |
| `sayso/tiny_asr_stream.py` | `LocalAsrEngine` (single warm thread-safe `tinyasr.Model` holder) + `TinyAsrStream` matching `StreamingSTT` control surface | 16 kHz PCM16 capture, `LocalModelManager`, `on_text`, `on_partial` | Finalized `Commit` text (`on_text`), pending `Partial` draft (`on_partial`), `level`, `connected`, `words_confirmed`, `limit_reached`, `last_error` |

### Existing Modules (Minimal Surgical Updates)

| Module | Change | Why |
|---|---|---|
| `sayso/system/paths.py` | Add `cache_dir(name)` returning private (`0o700` POSIX) `user_cache_dir("sayso", appauthor=False) / name` | Reuses `platformdirs` and symlink/permission policy in one place |
| `sayso/system/audio.py` | Parameterize `pcm_format(sample_rate=24000)`, `AudioCapture(..., sample_rate=24000, frame_bytes=None)`, and `AudioService.open_capture(sample_rate=24000)` | Supports 16 kHz Local TinyASR and 24 kHz Kyutai; keeps default signature unchanged for callers/tests; reports exact missing rate in `OSError` |
| `sayso/stt_stream.py` | Add optional `engine_kind = "remote"` attribute (no behavioral change) | Lets `controller` / `presentation` pick engine-appropriate status copy cleanly |
| `sayso/runtime.py` | Create one `LocalModelManager` and one `LocalAsrEngine`; select `StreamingSTT` (24 kHz) or `TinyAsrStream` (16 kHz) dynamically per dictation inside `stream_factory`; expose both on `Runtime` and close them in `Runtime.close()`; supply engine-aware `setup_problem` and `setup_notice` | Keeps one composition root; engine switch applies on next dictation without restart |
| `sayso/dictation.py` | Add optional `setup_notice: Callable[[], str \| None]` (non-error uncached state: stays `"Mic off"`, no red log, no `on_failed`); attach `stream.on_partial = session.set_draft` if `hasattr(stream, "on_partial")`; expose `loading` / `engine_kind` properties; set `failed = bool(stream.last_error) and not getattr(stream, "words_confirmed", False)` when finishing cleanup | Preserves existing 1-arg `new_stream` test fakes; keeps uncached setup calm; allows Cleanup to run on flushed 5-minute limit words |
| `sayso/transcript.py` | Add `draft: str = ""` and `set_draft(text: str)`; clear `draft` in `replace()` and `clear()` | Separates immutable finalized `text` (Copy, Cleanup, `BoxMemory`) from revisable pending `draft` |
| `sayso/cleanup_mode.py` | Add lock-guarded latest-draft slot on `Session` (`set_draft`, `get_draft`); sync `transcript.set_draft` in `drain()` (withheld when `_is_private(session)`); clear draft on `_suppress()`, `finish()`, `shutdown()` | Non-queued draft state avoids backpressure/flicker and guarantees zero draft leaks into private fields or LLM inputs |
| `sayso/controller.py` | Add `LOADING_LOCAL = ("Loading…", "Stop", "content-loading-symbolic")` and optional `engine_kind: str = "remote"` on `state_view()` | Shows honest local model-loading status distinct from `"Connecting…"` / `"Not connected"` / `"Retrying…"` |
| `sayso/presentation.py` | Add `LocalModelState`, `PresentationState.draft`, `PresentationState.local_model`, `AppPresentation.download_models()`, `AppPresentation.cancel_download()`; update `_footer()` with engine-aware loading copy and calm `"info"` tone for uncached setup | Single projection shared by `Main.qml`, `Settings.qml`, and `sayso tui` |
| `sayso/notification_text.py` | Add `_KNOWN` entries for 5-min session limit, local model uncached/corrupt/download-failed/load-failed, and 16 kHz microphone format error | Prevents Local TinyASR notices from falling through to the generic `"speech server"` message |
| `sayso/settings.py` | Add `engine` field + `locked["engine"]` via `speech_engine`; gate `_server_warning` on `self.engine == REMOTE`; add `ENGINE_NOTE`; save `engine` only when changed using existing check-all-then-write flow | Suppresses `"Speech server not set up"` in Local mode and fails loud on unreadable `speech-engine` |
| `sayso/ui/settings_editor.py` | Expose `engine`, `engineLabel`, `engineNote`, `engineChoices`, `setEngine(value)`; recompute warning when toggling engine in draft | Keeps validation/writes in `SettingsDraft`; zero duplicate model-status timer |
| `sayso/ui/qml/Settings.qml` | Add **Speech engine** section (selector + Local model status/progress/**Download models (~34 MiB)**/**Cancel**/retry via `presentation`); rename `"Models"` heading to `"Cleanup models"`; show Remote **Address**/**API key**/**Show API key** when Remote is selected while keeping draft values intact | Satisfies `STORY-SAYSO-37` AC1/AC4 and keeps Remote and Local cleanly separated |
| `sayso/ui/qml/Main.qml` | Add calm non-error setup/progress/error row inside `dictationCard` when `local_model.engine === "local" && status !== "ready"`; add plain-text muted italic `outputDraft` label under `outputText` inside `outputCard`; support `"info"` footer tone | Plain-text only (no HTML/RichText); visible drafts and explicit download action in main window |
| `sayso/tui/app.py` & `sayso/tui/render.py` | Add `Binding("d", "download_models", "Download")` (downloads on `uncached`/`error`, cancels on `downloading`); render engine label, local model prompt/progress/error, and `state.error` (incl. 5-min limit) in `status_text(state)`; render `state.draft` as dim italic `rich.text.Text` after `state.transcript` | Resolves Smith carry-forward (`render.py` ignores `state.footer.message`); reuses shared `AppPresentation` |

### Unchanged Boundary Modules
`sayso/linux/ibus_engine.py`, `sayso/linux/field_replace.py`, `sayso/linux/host.py`, `sayso/linux/portal_shortcut.py`, `sayso/win/text_entry.py`, `sayso/win/replacer.py`, `sayso/win/host.py`, `sayso/system/win_hotkey.py`, `sayso/ui/app.py` (only `settings.saved` already triggers `refresh` via next poll; connect `settings.saved` to `presentation.refresh` if immediate update on Save is desired — 1 line).

---

## 4. Runtime Interaction & Critical Flows

### Flow A: First-Use Explicit Model Download (`STORY-SAYSO-36`)
1. Fresh install has neither `stt.env` nor `~/.config/pi-patch/stt.env`, so `speech_engine.load()` returns `LOCAL`. `create_runtime()` inspects cache paths only (no hashing of 34 MiB, zero network calls). `local_models.status` is `"uncached"`.
2. User views Main window, Settings, or `sayso tui` (or taps **Start** / hotkey): `Dictation.start()` sees `setup_notice()` returning the calm setup message, stays `"Mic off"`, sets `_error = None`, plays no failure cue, and sends no desktop notification. Zero requests go to GitHub.
3. User clicks **Download models (~34 MiB)** (or presses `d` in `sayso tui`) -> `AppPresentation.download_models()` -> `LocalModelManager.start_download()`.
4. One daemon worker downloads `en-ru-uk.tzf.gz` then `silero_vad.onnx.gz` over HTTPS into private `0o600` temp files inside `cache_dir("tinyasr")`, streaming in 64 KiB chunks with 15 s socket timeout, byte-size cap, and incremental SHA-256 hashing. Progress updates `ModelSnapshot` (`downloaded_bytes`, `total_bytes`), polled cleanly by `AppPresentation`.
5. If user clicks **Cancel**, presses `d`, or quits: `cancel_event` stops chunk reads, closes/unlinks the temp file in `finally`, leaves any valid existing cache untouched, and returns state to `"uncached"` without hanging shutdown (bounded join on quit).
6. On completion of each file: exact SHA-256 digest (and gzip integrity/decompressed size cap if `tinyasr` requires uncompressed files — verified in Tank Phase 0) is checked. Mismatch deletes the temp file and moves state to `"error"` with retry. Match atomically calls `os.replace(tmp, final_path)`. Once both files pass, state becomes `"ready"`.

### Flow B: Local Dictation, Warm Model Reuse, Draft Display & Clean Stop (`STORY-SAYSO-35`, `38`, `39`)
1. User starts dictation with `engine == LOCAL` and cache `"ready"`. `stream_factory()` calls `speech_engine.load()` freshly (so an engine change saved during an earlier dictation applies now) and returns `TinyAsrStream(..., open_capture=lambda: audio.open_capture(sample_rate=16000))`.
2. `Dictation._activated()` creates `CleanupMode` session, attaches `stream.on_partial = session.set_draft`, and calls `stream.start()`.
3. `TinyAsrStream.start()` opens the 16 kHz capture immediately on the Qt main thread (failing fast with the exact `"16 kHz mono PCM16"` message if unsupported). It enters `STATE_RECORDING` with `connected = False` (`loading = True`), starts `_read_mic` (bounded 5 s PCM16 deque; `level` stays `0.0` until `connected`) and `_run`.
4. `_run()` calls `LocalAsrEngine.ensure_loaded()` off the UI thread:
   - Checks `(size, mtime_ns)` of both cached files. If unchanged and `Model` is already loaded -> **reuses the single warm `Model` immediately**.
   - If deleted or externally altered -> drops cached `Model`, re-verifies SHA-256, and fails cleanly if invalid (zero fallback to Kyutai; resets `local_models` to `"error"` with retry prompt).
   - If first load -> verifies SHA-256, loads `tinyasr.Model(..., offline=True)` under lock (~120 MiB RAM).
5. If user released **Hold to talk** / pressed **Stop** while loading: `_run()` discards buffered audio, does **not** play `READY`, does **not** open `Model.stream()`, emits no stray words, closes capture, and sets `STATE_STOPPED`.
6. Otherwise `_run()` plays `READY`, flips `connected = True` (`"Listening. Speak now."`, live meter active), opens `model.stream(language="en")`, drains buffered and live 16 kHz PCM16 frames, and handles events:
   - `Partial(open, tail)` -> emits `on_partial(formatted_draft)` ONLY (never `on_text`). `CleanupMode.drain()` pushes draft to `Transcript.draft` unless `_is_private(session)`, in which case it clears draft immediately and suppresses output.
   - `Commit(words)` -> emits `on_partial(remaining_draft)` **before** `on_text(formatted_commit)` so committed words never duplicate as pending draft. `on_text` routes through `session.receive` -> `text_entry.commit_passage` -> `CleanupMode` -> `Transcript.add()`.
7. On Stop / Hold release: `stop()` sets `STATE_STOPPING`, closes capture immediately, `_run()` calls `stream.finish()`, emits final `Commit` words, emits `on_partial("")`, sets `words_confirmed = True`, plays `CLOSED`, and sets `STATE_STOPPED`.
8. `Dictation._sync_cleanup()` drains final words, sees `STATE_STOPPED`, clears draft, calls `CleanupMode.finish(session, failed=False)`. `CleanupMode` runs Cleanup / `prompt` / `fix` identically to Remote Kyutai using finalized `session.text` only. Starting a new dictation while flushing queues in `Dictation._queued`, so two local streams never overlap.

### Flow C: 5-Minute Session Limit (`STORY-SAYSO-38` AC4)
1. `model.stream(...)` raises `StreamLimitError` at 5 minutes (even if Hold-to-talk key remains held).
2. `TinyAsrStream._run()` closes capture immediately (`STATE_STOPPING`), calls `stream.finish()` to flush recognized words, delivers them via `on_text`, emits `on_partial("")`, sets `words_confirmed = True`, `limit_reached = True`, `last_error = LIMIT_REACHED`, calls `_report_failure()` (plays `FAILED` cue), and sets `STATE_STOPPED`.
3. `Dictation.sync()` moves `self._error = stream.last_error`, clears `self._stream = None` (`mic_on` is `False`), and calls `CleanupMode.finish(session, failed=False)` so all words recognized up to the limit are preserved (and cleaned if Cleanup is on).
4. Both `PortalShortcut` (`_held` stays `True`) and `WinHotkey` (`_timer` stays active) ignore key hold/repeat and treat release as a harmless `stop()` no-op. Starting again requires a fresh press.
5. `PresentationState.footer`, desktop notification (`safe_status`), and `sayso tui` `status_text` display the 5-minute limit message visibly.

### Flow D: Engine Switching Without Credential Loss (`STORY-SAYSO-37`)
1. Existing user with `stt.env` or `~/.config/pi-patch/stt.env` and no `speech-engine` file defaults to `REMOTE`.
2. User opens Settings, switches **Speech engine** to **English (Local TinyASR)**, and saves. Only `speech-engine` is written (`"local\n"`). `stt.env` and legacy `stt.env` are untouched; `_server_warning` is suppressed in Local mode.
3. If dictation is active during Save, the active stream completes on `REMOTE`; the next dictation calls `speech_engine.load()` and uses `LOCAL`.
4. Switching back to **Remote Kyutai server** restores the intact `stt.env` / legacy config without copying the legacy API key. Cancel/close discards unsaved edits.

### Flow E: Shutdown (`STORY-SAYSO-38` AC6, `STORY-SAYSO-36` AC3)
`Runtime.close()` runs existing `release_resources(dictation, talk_mode)`, then `local_models.cancel()` (bounded join, unlinks temp file), then `local_asr.close()` (marks closed, refuses new loads, drops model reference), then `sounds`, `audio`, and `notifications`.

---

## 5. Interface & Contract Specifications

### Configuration & Cache Files
- `config_dir() / "speech-engine"`: UTF-8 single value (`"local\n"` or `"remote\n"`), read via `text_file.read_limited` (max 64 chars) and written via `text_file.write_private`.
  - Missing file -> `REMOTE` if `server_config.CONFIG_FILE` or `server_config.LEGACY_FILE` exists as a regular file, else `LOCAL`.
  - Unreadable / invalid file -> raises `ValueError` (never silently falls back).
- `cache_dir("tinyasr")`: `platformdirs.user_cache_dir("sayso", appauthor=False) / "tinyasr"`, directory mode `0o700` on POSIX, verified not a symlink / owned by current UID.
  - Expected files (strict allowlist — never `tinylid`):
    - `en-ru-uk.tzf.gz` (~31.9 MiB)
    - `silero_vad.onnx.gz` (~1.9 MiB)
  - Source commit URL prefix: `https://raw.githubusercontent.com/dkaraush/tinyasr/c2e03f26442ab2e4b9e14c3919a85eede2f86d84/models/`
  - Exact SHA-256 digests, compressed byte caps, and whether `tinyasr==0.3.0` consumes `.gz` or decompressed `.tzf`/`.onnx` are pinned directly from the installed wheel's `models.json` during **Tank Phase 0** (no unverified hashes hardcoded in this design doc).

### Key Data Contracts

```python
# sayso/local_models.py
@dataclass(frozen=True)
class ModelSnapshot:
    status: str  # "uncached" | "downloading" | "ready" | "error"
    downloaded_bytes: int = 0
    total_bytes: int = 0
    error: str | None = None

# sayso/presentation.py
DOWNLOAD_LABEL = "Download models (~34 MiB)"

@dataclass(frozen=True)
class LocalModelState:
    engine: str            # "local" | "remote"
    engine_label: str      # "English (Local TinyASR)" | "Remote Kyutai server"
    engine_error: str | None
    status: str            # "uncached" | "downloading" | "ready" | "error"
    downloaded_bytes: int
    total_bytes: int
    error: str | None
    download_label: str = DOWNLOAD_LABEL
```

### `TinyAsrStream` Contract (Matches `StreamingSTT`)
- Constructor: `TinyAsrStream(engine: LocalAsrEngine, on_text, *, on_partial=None, on_open=None, on_close=None, on_fail=None, open_capture=None)`
- Public attributes/properties: `engine_kind = "local"`, `state`, `connected`, `level`, `last_error`, `words_confirmed`, `limit_reached`, `on_partial`.
- Methods: `start() -> bool`, `stop() -> bool`.
- Adapter isolation: Exact `tinyasr==0.3.0` `Partial` / `Commit` / `Model` constructor fields (verified in Tank Phase 0) live exclusively inside two tiny pure helpers (`_format_partial`, `_format_commit`) and `_open_model()` in `sayso/tiny_asr_stream.py`.

### User-Facing Copy (Engine-Specific, Registered in `notification_text._KNOWN`)
- Local engine label: `"English (Local TinyASR)"` (never exposes `en-ru-uk.tzf.gz` in user copy).
- Remote engine label: `"Remote Kyutai server"`.
- Uncached prompt (calm non-error): `"Local speech models (~34 MiB) are not downloaded yet. Download them to dictate offline in English."`
- Loading status: `"Loading local speech model…"` (title `"Loading…"`, distinct from `"Connecting…"` / `"Connecting to the speech server…"`).
- 5-minute limit (`LIMIT_REACHED`): `"Reached the 5-minute local session limit. Words were kept; start again to continue."`
- Unsupported mic: `"No microphone supporting 16 kHz mono PCM16 is available."`
- Corrupt / missing model on start: `"Local speech models are missing or damaged. Download them again to use Local TinyASR."`
- Download failed: `"Model download failed. Check your connection and retry."`
- Model load failed: `"Local speech model could not be loaded. Download it again or switch engines in Settings."`

### `sayso tui` Bindings
- Existing bindings (`space`, `h`, `c`, `m`, `p`, `y`, `o`, `e`, `s`, `q`, `1-9`) unchanged.
- New binding: `d` -> `action_download_models` (starts download when `engine == "local"` and `status in ("uncached", "error")`; cancels when `status == "downloading"`; no-op otherwise). Shown in footer when Local engine is selected and not `"ready"`, or always as `"Download"`.

---

## 6. Cross-Cutting Concepts & Resilience

### Failure Modes & Error Handling

| Failure Mode | Trigger / Condition | System Behavior | User / Client Impact | Blast Radius |
|---|---|---|---|---|
| Uncached local models | Fresh install or missing files while `engine=local` | Zero auto-download; `setup_notice` keeps mic off with no failure sound/notification | Calm setup prompt + **Download models (~34 MiB)** in Main, Settings, and TUI | Local start only |
| Unsupported 16 kHz mic | Default mic null or rejects 16 kHz mono PCM16 | `AudioService.open_capture(16000)` raises `OSError` before model stream starts | Clear 16 kHz error, failure cue, stays `"Mic off"`, user can switch mics/engines | Single start attempt |
| Model download cancelled or quit | User clicks Cancel, presses `d`, or quits mid-download | `cancel_event` stops reads, closes socket/file, unlinks `.sayso-dl-*` temp file; bounded join | Returns to calm uncached state; no hang; valid cache untouched | Download worker only |
| Download offline / HTTP error / timeout | Network down, non-200, redirect violation, socket timeout | Temp file deleted; state becomes `"error"`; failure cue played | Clear error + retry action; never shows `"Mic on"`; no fallback to Kyutai | Download worker only |
| SHA-256 mismatch or oversized body | Corrupt/truncated/tampered download or gzip bomb | Rejected before `os.replace`; temp file deleted; state becomes `"error"` | Clear error naming integrity check failure + retry action | Download worker only |
| External cache deletion or corruption | File removed/modified between dictations | `(size, mtime_ns)` mismatch triggers reload + SHA-256 check; invalid file refused | Clear missing/damaged error + **Download models (~34 MiB)**; no silent remote fallback | Local start only |
| Model load error (runtime/OOM) | `tinyasr.Model(...)` raises | Capture closed, failure cue played, `STATE_STOPPED`, no infinite retry loop | Clear local model-load error (not `"Not connected"` / `"Retrying…"`) | Single start attempt |
| 5-minute `StreamLimitError` | Continuous dictation hits TinyASR cap (incl. Hold held) | Capture closed, `finish()` flushes words, `words_confirmed=True`, `limit_reached=True`, failure cue | Words preserved (and cleaned if on); mic off; stays stopped while Hold held; clear limit notice | Single dictation |
| Hold released during load | Release before `connected=True` | `_stop` checked after `ensure_loaded()`; buffer dropped; no `READY`, no words | Mic stays off silently; zero stray text | Single dictation |
| New start while previous flushing | Rapid restart during `finish()` | Existing `Dictation._queued` waits for `_closing` | Never runs two concurrent local streams | Brief delay only |
| Unreadable/locked `speech-engine` | Non-UTF-8, oversized, or permission error | `SettingsDraft` locks `"engine"`; `setup_problem` reports error | Save fails loud leaving files untouched; no silent engine switch | Engine config only |
| Password / private field during draft | `_is_private(session)` true on focus or mid-speech | `session.set_draft("")`, `transcript.clear()`, `_suppress()` | Drafts and finalized words withheld from Output, Cleanup, Copy, logs, notifications | Current passage |
| Remote Kyutai misconfigured | Missing/bad `stt.env` while `engine=remote` | Existing `server_config` error; no switch to Local | Existing Remote error shown; ignored when `engine=local` | Remote start only |

### Security & Privacy Notes
- **Switch Gate 2b focus areas:**
  1. Download URL/redirect policy: allow HTTPS only; verify whether redirects stay on pinned GitHub hosts (`raw.githubusercontent.com` only, or refuse unexpected redirects).
  2. Decompression safety: if `tinyasr` expects decompressed `.tzf`/`.onnx`, decompress in bounded chunks with a hard output-byte limit (no unbounded `gzip.decompress()`).
  3. Cache filesystem hygiene: `private_directory()` (`0o700`, owner UID, no symlink), `O_NOFOLLOW`, regular file `nlink == 1`, `0o600` temp files, atomic `os.replace`, ignore/delete leftover `.sayso-dl-*` files.
  4. Zero leakage: confirm `local_models.py` and `tiny_asr_stream.py` never log URL query strings, transcript text, partial drafts, or raw audio; confirm `notification_text._KNOWN` covers every new message.
  5. Supply chain: pin `tinyasr>=0.3,<0.4` (`cp312-abi3` wheel, `GPL-3.0-or-later`), exact upstream commit SHA, and exact SHA-256 checksums from `models.json`.

---

## 7. Technical Stack & SDLC / Build Impact

*   **Languages & Runtime:** Python **`>=3.12`** (raised from `>=3.11`; Linux host 3.15.3, Windows host 3.14; classifiers already start at `3.12`).
*   **Core Libraries & Tools:** Adds **`tinyasr>=0.3,<0.4`** (core dependency, `GPL-3.0-or-later`, compatible with SaySo `GPL-3.0-only`; upstream Rust core/models `Apache-2.0`; Silero VAD `MIT`). Prebuilt `cp312-abi3` CPU wheels exist for Linux x86_64 (`manylinux_2_28_x86_64`), Windows x64 (`win_amd64`), and macOS arm64 (`macosx_14_0_arm64`). No Rust compiler, Cargo, or FFmpeg required. No new test or lint tools; all tests use fake `tinyasr` / fake HTTP transport (zero live network in tests).
*   **Dependency Decision — Core vs Optional Extra:** **`tinyasr>=0.3,<0.4` as a core dependency**, raising `requires-python = ">=3.12"`, so fresh installs work backend-free out of the box per the owner's request (see `ADR-0026`). Users on Python 3.11 remain on `v0.9.0`. Upper bound `<0.4` follows the `typesafe-sdk>=0.7,<0.8` pre-1.0 pinning policy (`SEC-007`).
*   **Build-Environment Check (CRITICAL):**
    *   Does this design add a new language, package manager, runtime version, or external tool? **Yes — raises the Python runtime floor from `>=3.11` to `>=3.12` and adds the binary prebuilt wheel dependency `tinyasr>=0.3,<0.4`.**
    *   **Tank Phase 0 is REQUIRED before implementation:**
        1. Update `requires-python = ">=3.12"` and add `"tinyasr>=0.3,<0.4"` to `[project].dependencies` in `pyproject.toml`, and update `docs/SDLC.md` (runtime floor, wheel platform coverage, GPL-3.0-or-later license note, cache dir, no Rust/FFmpeg requirement).
        2. Run `bobp make setup` on Linux Python 3.15.3 (confirming prebuilt wheel installs with zero cargo/rustc/FFmpeg) and inspect the installed `tinyasr==0.3.0` wheel's `models.json` and API surface (exact `Model(...)` offline/local-path args, `Partial`/`Commit` field shapes, `StreamLimitError`, `.gz` vs decompressed format, exact SHA-256 checksums and byte sizes) so Neo pins verified facts.
        3. Verify `bobp make package` produces a wheel containing zero model weights and zero extra bundled data files.
        4. Note Windows `win_amd64` / Python 3.14 setup as pending owner verification on Windows.

---

## 8. Architectural Decisions (Draft ADRs for Oracle) & Technical Debt

Oracle records the four draft ADRs below into `docs/DECISIONS.md` (continuing from `ADR-0025`).

### ADR-0026: Add `tinyasr` as a core dependency and raise Python floor to `>=3.12`

*   **Status**: Proposed
*   **Deciders**: Morpheus, Owner (pending confirmation if Python 3.11 must remain supported)
*   **Date**: 2026-12-31
*   **Related**: `STORY-SAYSO-35`, `docs/SDLC.md`, `SEC-007`

#### 1. Context and Problem Statement
The owner wants a version of SaySo that runs locally on CPU with no backend speech server installed. `tinyasr==0.3.0` provides prebuilt `cp312-abi3` CPU wheels (`GPL-3.0-or-later`) for Linux x86_64, Windows x64, and macOS arm64 with no Rust/FFmpeg requirement, but declares `requires-python >=3.12`. SaySo currently declares `requires-python = ">=3.11"`, though its classifiers already start at `3.12` and active hosts run Python 3.15.3 (Linux) and 3.14 (Windows).

#### 2. Decision Drivers
* Fresh installs must work backend-free out of the box without an extra install flag.
* Pre-1.0 binary dependencies must be upper-bounded (`SEC-007`) and license-compatible with `GPL-3.0-only`.
* Build/setup must stay simple with no Rust compiler or FFmpeg requirement.

#### 3. Considered Options

| Option | Benefits | Costs / risks | Reason selected or rejected |
|---|---|---|---|
| Core dep `tinyasr>=0.3,<0.4`, `requires-python = ">=3.12"` | Out-of-the-box local CPU dictation; single install path; aligns with existing 3.12+ classifiers and active hosts | Drops Python 3.11 (stays on `v0.9.0`); platforms without prebuilt `cp312-abi3` wheel cannot install cleanly | Selected — directly matches the backend-free product goal |
| Optional extra `sayso[local]`, keep `>=3.11` | Preserves Python 3.11 and smaller Remote-only install | Fresh `pip`/`pipx` installs cannot dictate locally without extra flags; splits testing matrix and UX copy | Rejected — complicates setup and fails the out-of-the-box goal |
| Vendor/shell out to a Rust binary or `whisper.cpp` | Independent of Python version | Adds compiler/binary distribution burden, FFmpeg/platform packaging, and security maintenance | Rejected — unnecessary when prebuilt `cp312-abi3` wheels exist |

#### 4. Decision Outcome & Justification
* **Chosen Option:** **Core dependency `tinyasr>=0.3,<0.4` with `requires-python = ">=3.12"`.**
* **Justification:** Satisfies the owner's goal with minimal packaging complexity, compatible licensing (`GPL-3.0-or-later`), and prebuilt wheels on both active OSes. Tank Phase 0 validates wheel installation and inspects `tinyasr==0.3.0`'s exact API before coding.

##### Consequences
- **Expected benefit:** One install works without a speech server on Linux x86_64, Windows x64, and macOS arm64.
- **Costs or risks:** Python 3.11 users stay on `v0.9.0`. Non-prebuilt architectures (e.g., Linux arm64, Windows arm64) lack wheels until upstream publishes them. Dependency footprint increases by `tinyasr` and its transitive wheel deps.

---

### ADR-0027: Speech-engine seam behind `Dictation.new_stream` with parameterized audio capture and no silent fallback

*   **Status**: Proposed
*   **Deciders**: Morpheus
*   **Date**: 2026-12-31
*   **Related**: `STORY-SAYSO-35`, `STORY-SAYSO-37`, `STORY-SAYSO-38`, `ADR-0021`, `ADR-0022`

#### 1. Context and Problem Statement
SaySo must support both 16 kHz Local TinyASR and 24 kHz Remote Kyutai with a single runtime, clean Settings switching, preserved Kyutai credentials (including legacy `~/.config/pi-patch/stt.env`), warm reuse of the ~120 MiB local model, and honest handling of TinyASR's 5-minute `StreamLimitError` without touching OS input-method adapters.

#### 2. Decision Drivers
* Preserve existing `stt.env` and legacy `~/.config/pi-patch/stt.env` untouched; zero silent fallback between engines.
* Keep one runtime and avoid duplicating `Dictation`, `CleanupMode`, or OS text-entry code.
* Allow engine switching without restart while keeping an active dictation on the engine it started with.
* Distinguish a clean flushed 5-minute limit stop from a fatal unconfirmed stream failure.

#### 3. Considered Options

| Option | Benefits | Costs / risks | Reason selected or rejected |
|---|---|---|---|
| Separate `speech-engine` file + dynamic `stream_factory` + parameterized `AudioService.open_capture(sample_rate)` + `TinyAsrStream` + `LocalAsrEngine` | Minimal diff; reuses `Dictation` & OS edges unchanged; clean dynamic switching; zero `stt.env` mutation | One new flag (`words_confirmed`) on stream completion; rejects mics that lack 16 kHz mono PCM16 | Selected — simplest design supporting the full lifecycle |
| Store engine choice inside `stt.env` | One fewer config file | Risks touching/rewriting legacy/credential file when switching to Local mode | Rejected — violates credential separation invariant |
| Add a software 24 kHz -> 16 kHz resampler now | Works on 48 kHz-only mics | Extra DSP code/dependency before real hardware failure is demonstrated | Rejected (YAGNI) — fail loud naming 16 kHz; revisit only if hardware requires it |
| Dual `Dictation` instances or separate runtime | Isolates local and remote completely | Duplicates lifecycle, queueing, talk-mode, and cleanup wiring | Rejected — violates DRY and single-runtime architecture |

#### 4. Decision Outcome & Justification
* **Chosen Option:** **Separate `speech-engine` file with dynamic `stream_factory`, parameterized `AudioService.open_capture(sample_rate)`, warm `LocalAsrEngine`, and `TinyAsrStream` matching `StreamingSTT`.**
* **Justification:** Keeps all existing OS adapters untouched, preserves credentials safely, avoids redundant abstractions, and reuses `Dictation._queued` to prevent concurrent local streams. `words_confirmed=True` lets `CleanupMode` keep and clean flushed words after a 5-minute limit while `last_error` still reports the limit and plays the failure cue.

##### Consequences
- **Expected benefit:** Clean two-engine seam, warm model reuse, no credential risk, zero regression path into Remote Kyutai or OS edges.
- **Costs or risks:** Microphones rejecting 16 kHz mono PCM16 fail clearly instead of resampling. Changing the engine mid-dictation takes effect on the next dictation.

---

### ADR-0028: Explicit, cancellable, SHA-256-verified local model downloader (`offline=True` runtime)

*   **Status**: Proposed
*   **Deciders**: Morpheus, Smith (Gate 1 explicit-trigger decision)
*   **Date**: 2026-12-31
*   **Related**: `STORY-SAYSO-36`, `STORY-SAYSO-37`

#### 1. Context and Problem Statement
TinyASR requires `en-ru-uk.tzf.gz` (~31.9 MiB) and `silero_vad.onnx.gz` (~1.9 MiB) from a pinned upstream commit (`c2e03f26442ab2e4b9e14c3919a85eede2f86d84`). SaySo must never auto-download at launch or on accidental hotkey taps, never fetch `tinylid`, allow cancellation mid-download with no corrupted cache, verify SHA-256 before caching and on load, and guarantee zero outbound traffic once cached.

#### 2. Decision Drivers
* Explicit user trigger only with visible progress and clean cancel/quit.
* Strict two-file allowlist, pinned HTTPS URLs, byte caps, SHA-256 verification, and atomic cache replacement.
* Zero reliance on third-party library hidden download behavior during dictation.

#### 3. Considered Options

| Option | Benefits | Costs / risks | Reason selected or rejected |
|---|---|---|---|
| Small stdlib downloader (`urllib.request` + `hashlib` + `tempfile` + `os.replace`) + `tinyasr.Model(..., offline=True)` | Exact control over no-auto-download, two-file allowlist, cancel, progress, byte caps, permissions, and atomic swap | Small amount of downloader code (~150 lines) and pinned manifest copied from wheel's `models.json` | Selected — enforces every UX, integrity, and privacy invariant directly |
| Reuse `tinyasr`'s built-in downloader | Less code | No guaranteed cancel/progress/no-`tinylid`/temp-file atomicity contract; risks hidden download inside `Model()` | Rejected — cannot prove Gate 1 / `STORY-SAYSO-36` AC1–AC4 invariants |
| Bundle weights in SaySo wheel / git repo | Works offline immediately | Adds ~33.8 MiB to every package release and git history | Rejected — explicitly out of scope |

#### 4. Decision Outcome & Justification
* **Chosen Option:** **Own small stdlib cancellable SHA-256-verified downloader in `sayso/local_models.py`, paired with `offline=True` (or explicit verified local paths) at inference time.**
* **Justification:** Gives auditable, testable guarantees for cancellation, integrity, private cache hygiene, and zero network traffic after setup without adding any new HTTP library dependency.

##### Consequences
- **Expected benefit:** Deterministic offline reuse, clean cancel/quit behavior, clear Switch-auditable download boundary, no extra dependencies.
- **Costs or risks:** Upstream commit/checksum updates require updating the pinned constants in `local_models.py` when bumping `tinyasr`.

---

### ADR-0029: Separate `Transcript.draft` seam for pending Local TinyASR words

*   **Status**: Proposed
*   **Deciders**: Morpheus, Smith (Gate 1 draft-display decision)
*   **Date**: 2026-12-31
*   **Related**: `STORY-SAYSO-38`, `STORY-SAYSO-39`, `ADR-0023`

#### 1. Context and Problem Statement
Kyutai streams immutable finalized words; Local TinyASR emits revisable `Partial(open, tail)` drafts alongside finalized `Commit(words)`. `Transcript` and `CleanupMode` are append-only today. Drafts must be visibly displayed in **Output text** (and `sayso tui`) without leaking into external target apps, `Copy`, `BoxMemory`, Cleanup LLMs, logs, notifications, or password/private fields.

#### 2. Decision Drivers
* Zero duplicate or garbled words in target applications, Output text, or Cleanup input.
* Safe plain-text rendering (no HTML/RichText markup injection).
* Immediate suppression in password/private fields.
* Minimal changes to `Transcript`, `CleanupMode`, and `AppPresentation`.

#### 3. Considered Options

| Option | Benefits | Costs / risks | Reason selected or rejected |
|---|---|---|---|
| Separate `Session` latest-draft slot + `Transcript.draft` + `PresentationState.draft` | Immutable `transcript.text` protects Copy/Cleanup/`BoxMemory`; non-queued draft avoids backpressure/flicker; plain-text styling in QML and `rich.text.Text` in TUI | Adds one small field across `Transcript`, `PresentationState`, `Main.qml`, and `render.py` | Selected — cleanest separation with zero mutation risk to finalized text |
| Append and slice/overwrite inside `Transcript.text` | No new field | Easy to leak drafts into Copy, `session.text`, `command_heard`, or Cleanup; fragile offset tracking | Rejected — risks duplicate/corrupted output and breaks append-only contract |
| Type `Partial` drafts into target apps and erase with BackSpaces | Live words appear in external apps | Fragile cross-app BackSpace erasure, risks deleting user text, violates `STORY-SAYSO-38` AC2 | Rejected — unsafe and out of scope |

#### 4. Decision Outcome & Justification
* **Chosen Option:** **Separate `Transcript.draft` and `PresentationState.draft` backed by a lock-guarded latest-draft slot on `Session`.**
* **Justification:** Keeps finalized text immutable, renders drafts cleanly as italic muted plain text in `Main.qml` and dim italic `rich.text.Text` in `sayso tui`, and withholds drafts automatically in private fields.

##### Consequences
- **Expected benefit:** Clear live visual feedback during continuous local speech without corrupting target apps, Copy, or Cleanup.
- **Costs or risks:** External target apps update on pauses/stop rather than mid-phrase, matching Gate 1's accepted assumption.

---

### Acknowledged Technical Debt & Trade-offs
* **No software resampling in Sprint 9:** Microphones that reject 16 kHz mono PCM16 show a clear error rather than resampling. Revisit only if real user hardware hits this limit.
* **Exact `tinyasr==0.3.0` wheel API & checksums deferred to Tank Phase 0:** Because `tinyasr` is not yet installed in the repo venv, exact `models.json` SHA-256 digests, compressed vs uncompressed load format, `Model(...)` offline args, and `Partial`/`Commit` field shapes are verified in Phase 0 before Neo writes `local_models.py` and `tiny_asr_stream.py`.
* **5-minute cap stops cleanly rather than chaining sessions:** Users press Start / Hold again for a fresh 5-minute session. Seamless rollover can be a future sprint if requested.
* **Non-prebuilt wheel architectures & Python 3.11:** Users on Python 3.11 remain on `v0.9.0`; platforms without a prebuilt `cp312-abi3` wheel are outside Sprint 9's verified target matrix.
