# Sprint 9 User Stories: Local TinyASR CPU Dictation

*   **Branch**: `main` (per `docs/SDLC.md`; commits, pushes, installs and releases remain the owner's decision)
*   **Source**: Owner request, 2026-12-31, recorded in `agents/CHAT.md`
*   **Tier**: Tier 1 (Major). Adds a new binary third-party dependency (`tinyasr`), a Python version-floor change (`>=3.12` vs `>=3.11`), remote model download with local checksum-verified caching, speech-engine selection in Settings, and a 16 kHz local streaming path alongside Remote Kyutai. Needs Smith Gate 1, Morpheus architecture (`ARCH_SPRINT9.md`), Smith Gate 2, Switch design gate, and Tank Phase 0 if the design changes the build/runtime floor.
*   **Status**: Approved / Implemented in Sprint 9 (Smith Gate 1 approved 2026-12-31; live Linux/Windows owner acceptance pending)

> "/sprint local tinyasr model From what I read, it should run fine on a CPU. I want to have a version that can run without a back end installed, which would be really cool."

## Goal

A user with no Kyutai speech server installed or configured can dictate in English locally on their CPU using SaySo, with models downloaded once, checksum-verified, and reused offline. Existing Kyutai users keep their current server setup unchanged, and either engine can be chosen in Settings without losing saved server credentials or silently switching to the other engine. Cleanup, `prompt`, `fix`, password-field privacy, the desktop window, and the terminal UI continue to work on top of the selected speech engine.

## Context & Verified Constraints

- **Package & licensing:** `tinyasr==0.3.0` (`GPL-3.0-or-later`, compatible with SaySo's `GPL-3.0-only`); upstream Rust core and models are `Apache-2.0`; Silero VAD is `MIT`. Prebuilt `cp312-abi3` CPU wheels exist for Linux x86_64, Windows x64, and macOS arm64 — no Rust compiler or FFmpeg required.
- **Python floor delta:** `tinyasr 0.3.0` requires Python `>=3.12`; SaySo currently declares `requires-python = ">=3.11"` (though `pyproject.toml` classifiers already start at `3.12`). The Linux host runs Python 3.15.3 (no cargo/rustc) and the Windows host runs Python 3.14. Exact dependency/floor mechanism is deferred to Morpheus in `ARCH_SPRINT9.md`.
- **Streaming characteristics:** Local TinyASR expects 16 kHz mono PCM16 audio (vs Kyutai's 24 kHz), emits revisable live draft words alongside finalized immutable words, flushes remaining words on stop, and enforces a 5-minute per-session limit. During continuous speech without pauses, words may stay in draft until a pause or stop.
- **Models & memory:** `en-ru-uk.tzf.gz` (~31.9 MiB) and `silero_vad.onnx.gz` (~1.9 MiB), downloaded once from a pinned upstream commit with SHA-256 verification and reused offline (~120 MiB RAM when loaded; reused across dictations without stalling the window).

## Assumptions made for the owner

All are reversible. None is the owner's decision yet.

1. **Fresh installs default to Local TinyASR; existing Kyutai setups stay on Remote Kyutai.** When no engine choice has been saved yet, any existing `stt.env` or legacy `~/.config/pi-patch/stt.env` keeps SaySo on Remote Kyutai unchanged; without either file, SaySo defaults to Local TinyASR so a fresh install works without a backend.
2. **English (`en`) only in Sprint 9.** User-facing copy says **English (Local TinyASR)** and does not expose raw `en-ru-uk.tzf.gz` in user copy in a way that implies Russian or Ukrainian support. This keeps the first release focused and avoids downloading `tinylid` (~4 MiB) or adding a language picker.
3. **No automatic silent fallback between engines.** A broken or missing Remote Kyutai setup reports its error rather than switching to Local TinyASR; a broken or uncached Local TinyASR setup reports its error rather than sending audio to a remote server.
4. **Explicit download trigger only (decided assumption from Gate 1; owner may override before implementation).** SaySo never auto-downloads model files at launch, while Remote Kyutai is active, or on an accidental **Start** / Hold-to-talk hotkey tap. When Local TinyASR is selected and uncached, SaySo shows a calm non-error setup prompt with an explicit **Download models (~34 MiB)** action in **Settings** and the **main window**; `sayso tui` shows the same calm notice with an explicit download action/keybinding and points users to **Settings** as an alternative.
5. **Model files are not bundled in the SaySo wheel or repository.** They are downloaded once from the pinned source with SHA-256 verification and cached locally.
6. **At the 5-minute session limit, SaySo stops and flushes cleanly** instead of silently starting a second chained session. Starting again requires a fresh press (including in Hold-to-talk mode).
7. **One loaded local model reused per session,** keeping the window responsive across consecutive dictations.
8. **Pending draft words appear in Output text only (decided assumption from Gate 1; owner may override before implementation).** While speaking with Local TinyASR, revisable draft words are shown visibly as pending/draft text in **Output text**. External target apps receive finalized words once on pause/stop (or engine-owned inline preview only where supported), preventing duplicate or garbled edits. Draft text is withheld in password/private fields.
9. **Shared runtime across Linux, Windows, and TUI, with honest verification tags.** Windows native acceptance stays owner-verified on a Windows machine; automated checks here prove logic only.

## How each criterion is proven

*   **[Here]**: Automated tests on this host using fakes/synthetic 16 kHz audio, or offscreen Qt checks. Proves shared logic, not native OS mic/typing behavior.
*   **[Linux]**: Native Linux desktop verification (live mic and IBus typing).
*   **[Windows]**: Owner verification on a Windows machine. **Unverified until the owner reports it.**
*   **[Both]**: Logic verified in automated tests here plus live desktop confirmation (Linux and/or Windows, noted where specific).

Untried `[Windows]` criteria are reported as "built, not verified on Windows", never as verified Windows support.

---

## STORY-SAYSO-35: Dictate locally on CPU without a speech server `@Tank` `@Switch`

**Dependency:** None for dictation against cached/local models. `STORY-SAYSO-36` covers first-use downloading and offline cache verification.

**As a** person installing SaySo with no Kyutai speech server available,
**I want** to turn on the microphone and dictate English speech locally on my CPU,
**so that** I can use SaySo immediately without setting up, running, or paying for a speech server.

### Acceptance Criteria

1. **Given** no speech server address or API key is configured (`stt.env` and legacy `~/.config/pi-patch/stt.env` are absent) and the local models are already cached, **when** the user launches SaySo and starts dictation, **then** SaySo accepts the start without showing "Speech server not set up", captures 16 kHz mono audio on CPU, and produces recognized English text in **Output text** and the focused text field (unless suppressed as a password field). **[Here][Linux][Windows]**
2. **Given** Local TinyASR is active and models are cached, **when** the user dictates with **Cleanup** turned off, **then** SaySo makes zero network requests and sends no audio or text to any remote server. `@Switch` **[Here]**
3. **Given** a supported platform (Linux x86_64 or Windows x64) meeting the declared Python floor (`@Tank` to verify the Python `>=3.12` / dependency change in `pyproject.toml` and `docs/SDLC.md` once Morpheus selects the mechanism), **when** SaySo is installed and launched with Local TinyASR, **then** no Rust compiler, Cargo toolchain, or FFmpeg binary is required. `@Tank` **[Here][Linux][Windows]**
4. **Given** Local TinyASR is selected, **when** no microphone is available, the microphone does not support the required 16 kHz mono PCM16 format, the microphone fails to open, or the local speech model fails to load, **then** SaySo never shows "Mic on", displays a clear user-facing reason naming the local/microphone problem (not a server-connection error), plays the failure sound cue, and stays usable so the user can fix the issue or switch engines. **[Here][Both]**
5. **Given** Local TinyASR is active, **when** the user dictates any speech (succeeded or failed), **then** no dictated audio or recognized transcript text is written to logs or notifications. `@Switch` **[Here]**

---

## STORY-SAYSO-36: Download and cache local models on first use with offline reuse `@Switch`

**Dependency:** `STORY-SAYSO-35` (needs local engine wiring to exercise cache reuse).

**As a** first-time Local TinyASR user who may later work offline,
**I want** SaySo to download the required local speech models once with visible progress, verify their integrity, and reuse them offline afterwards,
**so that** I can trust what gets installed, know SaySo is not frozen during setup, and dictate later without internet access.

### Acceptance Criteria

1. **Given** no local models are cached, **when** SaySo launches on either engine, **or** the user dictates via Remote Kyutai, **or** the user presses **Start** / taps the Hold-to-talk hotkey with Local TinyASR selected, **then** SaySo starts **no** automatic model download and makes no requests to model hosting URLs. **[Here]**
2. **Given** Local TinyASR is selected and the required model files are not cached yet, **when** the user views the **main window**, opens **Settings**, or presses **Start** / taps the hotkey, **then** SaySo shows a calm non-error setup prompt (not a red `"Mic not turned on"` error) with an explicit **Download models (~34 MiB)** action in both **Settings** and the **main window** (and in `sayso tui`, a calm setup notice with an explicit download action/keybinding and a note that models can also be downloaded in **Settings**). Pressing **Start** / the hotkey while uncached never shows `"Mic on"`. **When** the user explicitly triggers that download action, **then** SaySo downloads only the required English-capable model (`en-ru-uk.tzf.gz` ~31.9 MiB) and voice-activity detector (`silero_vad.onnx.gz` ~1.9 MiB) — never `tinylid` — displays clear download status/progress with user-facing copy saying **English (Local TinyASR)** (not implying Russian/Ukrainian support), and keeps the window responsive. **[Here][Linux][Windows]**
3. **Given** a local model download is in progress, **when** the user selects **Cancel** or quits SaySo, **then** SaySo aborts the download cleanly without hanging, leaves no corrupted partial file posing as a valid cache, and returns to the calm uncached state so the user can retry later. `@Switch` **[Here]**
4. **Given** a model download completes, **when** SaySo checks the downloaded file against its pinned SHA-256 checksum, **then** a matching file is accepted into the local cache and used; a mismatched or truncated file is rejected, not loaded, not left marked as a valid cached model, and reported to the user with a clear error and retry path. `@Switch` **[Here]**
5. **Given** the user is offline, the download host is unreachable, or the download is interrupted before completion, **when** an explicit download fails, **then** SaySo never shows `"Mic on"`, leaves no corrupted partial file posing as a valid cache, displays a clear error explaining that the model download failed and can be retried, plays the failure cue, and succeeds cleanly when retried after connectivity returns. `@Switch` **[Here]**
6. **Given** both model files are already cached and valid locally, **when** the user starts SaySo without internet access and performs multiple dictations, **then** SaySo makes zero model-download network requests, reuses the cached models across restarts, keeps the window responsive across consecutive dictations, and does not leak/grow memory by reloading another model copy on each dictation. **[Here][Linux][Windows]**
7. **Given** cached model files are deleted or corrupted externally before a dictation, **when** the user starts Local TinyASR dictation, **then** SaySo refuses to load the invalid file, reports clearly what is missing or invalid, never falls back silently to a remote server, and offers the explicit **Download models (~34 MiB)** recovery action. `@Switch` **[Here]**

---

## STORY-SAYSO-37: Choose Local TinyASR or Remote Kyutai in Settings `@Switch`

**Dependency:** `STORY-SAYSO-35` (integrates with `STORY-SAYSO-36` model status when Local TinyASR is selected).

**As a** SaySo user (either new without a server or an existing Kyutai server user),
**I want** to pick between **Local TinyASR** and **Remote Kyutai server** in Settings,
**so that** I can switch speech engines at any time without losing my saved Kyutai configuration or hitting confusing errors.

### Acceptance Criteria

1. **Given** Settings is opened, **when** the user views the **Speech engine** (speech recognition) section — clearly distinct from the **Cleanup models** section (Gemini, Claude, Codex, Inkling, Jev) — **then** Settings offers an explicit choice between **Local TinyASR** (labeled **English (Local TinyASR)**) and **Remote Kyutai server**, shows Local model status (ready/cached, downloading with **Cancel**, not yet downloaded with **Download models (~34 MiB)**, or error with retry) when Local TinyASR is selected, and keeps the existing **Address**, **API key**, and **Show API key** controls available for Remote Kyutai server. **[Here][Linux][Windows]**
2. **Given** an existing user already has `stt.env` or legacy `~/.config/pi-patch/stt.env` and no engine choice saved yet, **when** they upgrade and start SaySo, **then** **Remote Kyutai server** stays selected automatically and dictation uses their existing server and key with zero reconfiguration. `@Switch` **[Here][Linux]**
3. **Given** a fresh user has neither `stt.env` nor `~/.config/pi-patch/stt.env` and selects (or defaults to) **Local TinyASR**, **when** they view or save Settings without entering a server address or API key, **then** Save succeeds and SaySo displays no "Speech server not set up" warning. **[Here]**
4. **Given** a user has a saved Kyutai server configuration (including legacy `~/.config/pi-patch/stt.env`), **when** they switch to **Local TinyASR**, save, dictate locally, and later switch back to **Remote Kyutai server** and save, **then** their saved address and API key remain intact, the legacy API key is never copied into `stt.env` or sent to any other server, and Remote Kyutai resumes working. `@Switch` **[Here]**
5. **Given** **Remote Kyutai server** is selected and its address or API key is missing, invalid, or unreachable — OR **Local TinyASR** is selected and its model is missing, corrupt, or fails to load — **when** the user starts dictation, **then** SaySo reports that selected engine's error and never silently switches to the other engine. `@Switch` **[Here]**
6. **Given** the user changes the engine in Settings while a dictation is currently active, **when** they save, **then** the active dictation finishes on the engine it started with and the new choice applies from the next dictation without restarting SaySo. **[Here]**
7. **Given** the engine setting file is unreadable or locked, or the user closes/cancels Settings without saving, **when** they attempt to save or dismiss the dialog, **then** a save failure shows the reason and leaves existing files untouched, and Cancel/close discards unsaved edits. **[Here]**

---

## STORY-SAYSO-38: Live feedback, clean stop flush, and 5-minute session limit

**Dependency:** `STORY-SAYSO-35`.

**As a** person dictating locally with TinyASR,
**I want** honest live feedback, complete delivery of my last words on stop, and clean handling of the 5-minute per-session limit,
**so that** I know SaySo is listening, never lose the end of a sentence, and am never surprised by a silent cutoff.

### Acceptance Criteria

1. **Given** Local TinyASR is selected with cached models and the user starts dictation, **when** the local model is still loading before capture begins, **then** SaySo displays a local model-loading status (distinct from `"Connecting to the speech server…"`). **Once** capture starts, the microphone level meter responds to loudness, the status shows active local listening, and the ready sound cue plays. **[Here][Linux][Windows]**
2. **Given** Local TinyASR is recording into a non-password field, **when** the user speaks continuously without pauses or pauses between phrases, **then** revisable draft words appear visibly as pending/draft text in **Output text** while speaking; external target applications receive **finalized words only** once on pause or stop (or engine-owned inline preview only where supported, never committing revisable draft fragments as permanent text); and on each pause, finalized words are delivered exactly once with natural spacing and without duplicating earlier draft text or previously finalized phrases. **Given** the focused field is positively identified as a password or private field, **when** the user speaks, **then** draft text is withheld from **Output text**, preview, logs, and notifications. `@Switch` **[Here][Both]**
3. **Given** Local TinyASR is recording, **when** the user stops dictation (Stop button, toggle hotkey, or Hold-to-talk release), **then** the microphone closes immediately, all remaining pending words are flushed and delivered exactly once before the session reports stopped, and the closed sound cue plays on clean completion. **[Here][Both]**
4. **Given** a single continuous Local TinyASR dictation reaches the 5-minute per-session limit, **when** the limit is hit (including while a **Hold to talk** key is still held down), **then** SaySo stops recording cleanly, flushes and preserves all words recognized up to the limit, leaves the mic state as off (never stuck on and never auto-restarting while **Hold to talk** remains held), displays a clear user-facing status/notification explaining that the 5-minute local session limit was reached and they can start again, plays the failure sound cue, and lets the user start a new dictation with a fresh press. **[Here]**
5. **Given** Local TinyASR is opening or still loading its model, **when** the user releases Hold to talk before capture starts, **then** the microphone stays off and no stray words are emitted. **Given** the previous dictation is still flushing, **when** the user starts a new dictation, **then** the new start waits until the previous session finishes flushing so two local streams never run concurrently. **[Here]**
6. **Given** the user quits SaySo during an active or flushing Local TinyASR dictation, **when** shutdown runs, **then** capture and the local stream stop cleanly without hanging the application. **[Here][Linux][Windows]**

---

## STORY-SAYSO-39: Preserve Cleanup, Prompt, Fix, password privacy, and shared runtime across Linux, Windows, and TUI `@Switch`

**Dependency:** `STORY-SAYSO-35` and `STORY-SAYSO-38`.

**As a** SaySo user who relies on Cleanup, `prompt`, `fix`, privacy protections, or the terminal UI (on Linux or Windows),
**I want** Local TinyASR to work with every existing post-dictation feature and surface without regressions,
**so that** switching from a remote speech server to local CPU dictation does not cost me features or safety guarantees.

### Acceptance Criteria

1. **Given** Local TinyASR is active and **Cleanup** is on, **when** the user dictates a passage (including phrases finalized across multiple pauses plus words flushed on stop), **then** only the single completed transcript (no duplicated draft fragments) is sent to the selected cleanup model, **First**, **Best (Jev)**, or **Compare models**, and the cleaned result replaces or is offered in **Output text** and the target box identically to Remote Kyutai. **[Here][Linux][Windows]**
2. **Given** Local TinyASR is active and **Cleanup** is on, **when** the user dictates a `prompt` command or a `fix OLD to NEW` command, **then** `prompt` evaluates the stripped prompt text identically to Remote Kyutai and `fix` performs local find-and-replace without calling any LLM. **[Here][Linux][Windows]**
3. **Given** Local TinyASR is active and **Cleanup** is off, **when** the user dictates into a target application (with or without inline-preview support), **then** revisable draft text never causes duplicate words or garbled leftovers in the target application; finalized words commit cleanly once on pause/stop, and **Output text** holds only the current dictation (cleared on the next start). **[Here][Linux][Windows]**
4. **Given** Local TinyASR is active and the focused field is positively identified as a password or private field, **when** the user dictates, **then** SaySo withholds the words from **Output text**, Cleanup, `prompt`, `fix`, and logs, displays the existing privacy-suppression message, and plays the failure cue once per suppression episode (matching Remote Kyutai). `@Switch` **[Here][Linux][Windows]**
5. **Given** Local TinyASR is configured in Settings, **when** the user launches `sayso tui`, **then** the terminal UI shares the same configured engine without separate TUI settings, renders uncached setup prompts (with explicit download action/keybinding and Settings alternative, never auto-downloading on `Space` or hotkey), model-loading status, download progress/errors, and 5-minute limit notices visibly in its status area (never hidden in an unrendered field), and preserves existing keybindings and quit behavior. **[Here][Linux]**
6. **Given** **Remote Kyutai server** is selected, **when** the user runs normal dictation, Hold to talk, Cleanup, `prompt`, `fix`, password suppression, and `sayso tui`, **then** existing Remote Kyutai behavior is unchanged. **[Here][Linux]**

---

## Out of Scope

- **Customizable slash codewords** with prompt templates and optional message (separate feature idea).
- **Per-text-box dictation history** for cleanup (separate feature idea).
- **Language selector and automatic language detection** (`tinylid`, ~4 MiB extra download); Sprint 9 runs English (`en`) within `en-ru-uk`.
- **Other TinyASR model sizes/families**, custom local model path picker in Settings, or GPU acceleration.
- **Text-to-speech (TTS)** or running Kyutai `moshi-server` locally.
- **Silent automatic fallback** between Remote Kyutai and Local TinyASR on error.
- **Automatic seamless session rollover** past TinyASR's 5-minute per-session limit (Sprint 9 stops cleanly, flushes, notifies, and lets the user start again).
- **Bundling model weights** (~33.8 MiB) inside the SaySo wheel, PyPI package, or git repository.
- **Model cache-management UI** (disk-usage display, manual delete/clear-cache button, or retention policies).
- **Changes to Cleanup/Prompt/Fix behavior**, LLM providers, Jev scoring, or comparison history.
- **macOS acceptance** or new Windows installer packaging.

## Open Questions

1. **Python 3.11 compatibility vs raising floor to `>=3.12` (and core dependency vs optional extra):** *Owner / Morpheus / Tank.* `tinyasr==0.3.0` requires Python `>=3.12`, whereas SaySo currently declares `requires-python = ">=3.11"` (note: `pyproject.toml` classifiers already start at Python `3.12`). Both active hosts satisfy `>=3.12` (Linux 3.15.3, Windows 3.14). Should SaySo raise `requires-python` to `>=3.12` with `tinyasr` installed by default so fresh installs work backend-free out of the box, or keep `>=3.11` with an optional extra? *Assumed until answered:* optimize for backend-free out-of-the-box use; flagged for Morpheus in `ARCH_SPRINT9.md` (and owner confirmation if an optional extra is chosen) before Tank updates `pyproject.toml` and `docs/SDLC.md`.
2. **Windows live verification:** *Owner.* Will the owner run the Windows `[Windows]` checks (install/launch without Rust, explicit download & cancel, CPU dictation, stop flush, Settings switch) on their Python 3.14 Windows machine? *Assumed until answered:* `[Windows]` criteria remain tagged "built, not verified on Windows" until reported.
