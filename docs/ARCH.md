# Architecture

Current source (`v1.0.0`, `c86181c`) is one Qt Quick app using Material Dense controls,
supporting **English (Local TinyASR)** (16 kHz offline CPU) and **Remote Kyutai server**
(24 kHz WebSocket) behind one shared speech-engine seam. The
[Linux parity architecture](sprints/ARCH_SPRINT6_PARITY.md) and
[task board](../task.md) track built source and outstanding desktop acceptance.
Earlier GTK client evidence below is historical input-method evidence, not Qt desktop acceptance.
The owner accepted the running appearance on 2026-12-14 and live Linux Local TinyASR
dictation, IBus preedit drafts, Settings switching, and active engine display for `v1.0.0`
on 2027-01-01. The Linux host reads GNOME font/accent preferences through Gio/Pango; QML
uses that font family/size, regular text, system light/dark and native accent without
importing Gtk/Adw. Windows `win_amd64` / Python 3.14 install and native runtime acceptance
remain pending owner verification.

| Module | Role |
|---|---|
| `main.py`, `cli.py`, `runtime.py`, `startup_error.py` | Qt entry, fixed CLI commands, shared resource wiring (`SpeechChoice`, `LocalModelManager`, `LocalAsrEngine`, `CleanupMode`, `Sounds`, `AudioService`, `Notifications`), and safe startup-refusal errors |
| `ui/application.py`, `ui/app.py` | Qt application/session lifecycle, command handling, timers and signals |
| `system/host.py`, `linux/host.py`, `win/host.py` | Platform dispatch (`sys.platform == "win32"` isolated in `system/host.py`) selecting Linux or Windows text entry, replacer, talk mode, sound paths, log handlers, and stream filtering (`Word` arrival timestamps on Windows) |
| `system/instance.py`, `command_protocol.py` | Private bounded Qt local command channel and fixed verbs |
| `system/launch.py`, `system/activation.py`, `system/executable.py`, `system/procio.py` | Fixed background launch, opaque show activation token, safe executable resolution (no shell wrappers), and bounded subprocess pipe I/O with owned-process shutdown |
| `system/paths.py`, `system/notify.py` | Shared config/cache/runtime/log path policy (`cache_dir`, `check_private_file`, `private_directory`, `append_private`, owner-only checks with `os.name == "posix"` isolated here) and bounded status-only `desktop-notifier` worker on a private asyncio loop |
| `system/audio.py`, `capture_buffer.py`, `audio_level.py` | Qt default microphone capture/name (`open_capture(sample_rate)` for 24 kHz Kyutai or 16 kHz Local TinyASR), bounded PCM buffer, and loudness on a decibel scale |
| `system/sounds.py`, `cue_queue.py`, `sound_cues.py` | Nonblocking `QtMultimedia` (`QMediaPlayer` + `QAudioOutput`) playback on the owning Qt main thread, bounded 4-cue coalescing queue (`CueQueue`), and desktop freedesktop sound lookup on Linux (`win/host.py` resolves `%SystemRoot%\Media` WAVs on Windows) |
| `system/qt_clipboard.py`, `system/qt_focus.py`, `system/win_hotkey.py` | Clipboard paste-and-restore helper, local Qt focus metadata probe (no UIA round-trip for own window), and Windows `F9`/hotkey registration (`RegisterHotKey`, no keyboard hook) |
| `hotkey.py`, `talk_mode.py` | Shared saved talk hotkey parser/persistence (`Super+Z` Linux default, `F9` Windows default); toggle or hold mode, who owns the shortcut, start at login |
| `linux/portal_shortcut.py`, `linux/shortcut.py` | GlobalShortcuts portal press/release (with IBus fallback when Super releases before Z) and GNOME custom shortcut binding to `toggle` |
| `linux/desktop_setup.py`, `linux/startup.py`, `linux/dev_run.py` | Explicit Linux setup (desktop/icon, shortcut, hold autostart; refuses existing owners before writes and removes obsolete activation service), GLib dispatcher/owner guard + GNOME font/accent reader, and graceful owner-release helper for `make run` |
| `linux/former_name.py` | What is left from the old name: copies `~/.config/nerd-dock` once, whole or not at all, never changing it; the old desktop files and shortcut path |
| `speech_engine.py`, `speech_stream.py` | `speech-engine` persistence (`local`/`remote`; fresh installs default to Local, existing `stt.env` or legacy `~/.config/pi-patch/stt.env` stays Remote without rewriting credentials) and shared `SpeechStream`, `SpeechBackend`, and `SpeechChoice` router mirroring `ModelChoice` |
| `stt_stream.py` | Remote Kyutai backend (`RemoteKyutaiBackend`) and `StreamingSTT(SpeechStream)`: 24 kHz PCM16 capture, WebSocket protocol, reconnect backoff, final-word flush |
| `local_models.py`, `tiny_asr_stream.py` | Explicit, cancellable, SHA-256-verified HTTPS downloader for the two pinned TinyASR `.gz` files (`LocalModelManager`, never auto-downloaded, private `cache_dir("tinyasr")` leaf `0o700`); warm thread-safe `LocalAsrEngine` (`tinyasr.Model(..., offline=True)`, lazy import inside `_open_model()` so `av` does not load at startup), `LocalTinyAsrBackend`, and `TinyAsrStream(SpeechStream)` (16 kHz PCM16, 5-min session limit) |
| `server_config.py`, `model_names.py`, `env_file.py` | Remote server URL/key from `~/.config/sayso/stt.env` (else legacy `~/.config/pi-patch/stt.env`, key pinned to its own server), provider model overrides in `~/.config/sayso/models.env`, and `NAME=value` editor that never replaces unreadable files |
| `controller.py`, `dictation.py`, `notification_text.py` | Toolkit-free `DictationController` (`POLL_MS = 250`, `StateView`), `Dictation` mic switch driving `SpeechChoice` (exposing `connecting_title`/`connecting_message`, `clear_error_if()`), and `_KNOWN` status-only notification text filter (no raw exception strings, text, or drafts leak) |
| `ui/qml/Main.qml`, `ui/qml/Settings.qml`, `ui/qml/DiffView.qml` | The production Material Dense mic/draft/cleanup/comparison/settings views (plain-text `outputText` `TextArea`, plain-text muted italic `outputDraft` `Label`, active engine footer indicator, `Speech engine` switcher, `Cleanup models`, download/cancel controls); no parallel Widgets frontend |
| `presentation.py`, `ui/presentation.py`, `ui/presentation_data.py`, `ui/comparison_model.py` | Shared immutable `PresentationState`/`LocalModelState`/actions, Qt properties/slots, QML value conversion, and comparison rows consumed by QML |
| `tui/app.py`, `tui/render.py`, `tui/session.py`, `tui/clipboard.py` | Optional Textual view of the same `AppPresentation`: pure `rich.text.Text` rendering (including `Speech:` engine label, `[d]` download/cancel when Local & not ready, dim italic plain draft text, 5-min limit), session without a window, and `wl-copy`/OSC 52 copy (no Qt imports) |
| `ui/terminal.py`, `system/signals.py` | `sayso tui` entry: Textual on `QtAsyncio`'s GLib-backed loop, so the unchanged runtime, IBus and portal keep working ([ADR-0024](DECISIONS.md)); quit signals shared with the window |
| `ui/diff_document.py` | Literal `QTextDocument` formatting for QML change views; no HTML parsing |
| `linux/ibus_engine.py`, `linux/ibus_restore.py` | IBus input method (`IBusTextEntry`, `SaySoEngine`): activate, commit words, engine-owned preedit for live drafts and cleanup preview (`COMMIT` with finalized text, `CLEAR` when draft-only), restore previous engine; passes every key through (only compares releases/modifiers). `ibus_restore.py` restores the previous engine after exit |
| `win/text_entry.py`, `win/replacer.py`, `win/privacy.py`, `win/native.py`, `win/keys.py`, `win/processes.py` | Windows `SendInput` text entry (`WinTextEntry`, `Word` arrival timestamps, `update_draft` explicit no-op), UI Automation `ValuePattern` (`fix`) / `SendInput` + clipboard paste (`cleanup`/`prompt`) replacer, bounded COM-owning `Privacy` workers, Win32 fixed-width `ctypes` bindings (`Native`), allowed key/modifier definitions, and suspended job-object containment for provider subprocesses |

## State

The user sees mic on and mic off, the active speech engine (**English (Local TinyASR)** or
**Remote Kyutai server**), and while on, whether the engine is loading/connecting or actively
listening. `Dictation.mic_on`, `connected`, `loading`, `connecting_title`,
`connecting_message`, and `last_error` are the truth; `AppPresentation` polls them every
250 ms (`POLL_MS`) on the Qt main thread (and `sayso tui` polls the same presenter), so
failures show up without cross-thread calls. An error stays after the mic goes off until
cleared (e.g., `clear_error_if()` once a re-download reaches `"ready"`) or until the next
start.

Both engines share `SpeechStream` states: `RECORDING`, then `STOPPING` (microphone closed,
final words flushing), then `STOPPED`, routed dynamically per dictation by `SpeechChoice`:

- **Remote Kyutai (`StreamingSTT`, 24 kHz mono PCM16):** one WebSocket connection per
  mic-on (about 20 ms to connect on a local network), released after final-word flush.
- **Local TinyASR (`TinyAsrStream`, 16 kHz mono PCM16):** loads the two pinned,
  SHA-256-verified `.gz` files from `cache_dir("tinyasr")` (leaf `0o700`, parent
  owner-only-writable `0o755` allowed for Qt cache files) via `LocalAsrEngine` with
  `offline=True`. One loaded `tinyasr.Model` stays warm across dictations and reloads if
  file `(st_dev, st_ino, st_size, st_mtime_ns)` changes. On TinyASR's 5-minute
  `StreamLimitError`, capture closes, recognized words flush (`words_confirmed = True`),
  `limit_reached = True`, the failure cue plays, and the session stays stopped even while
  Hold-to-talk remains held.

Rapid restarts queue in `Dictation._queued` until the previous stream reaches `STOPPED`,
bounding speech concurrency to one active stream per app. Hold release or another toggle
cancels a queued start.

## Threads

- **Remote Kyutai (`StreamingSTT`):** one thread reads the 24 kHz microphone (keeping the
  level true and buffering the last ~5 s), one connects/streams/reconnects with backoff,
  and one per connection receives words. Stop closes the mic, sends trailing silence and a
  `Marker`, and waits for the server echo (~2 s).
- **Local TinyASR (`TinyAsrStream`):** one thread reads the 16 kHz microphone (80 ms
  frames, ~5 s buffer while loading; `level` stays `0.0` until ready) and one loads or
  reuses `LocalAsrEngine`, pushes PCM16 frames to `model.stream(language="en")`, emits
  `on_partial` drafts before `on_text` commits (clearing draft first on commit so words
  never duplicate), flushes on stop or 5-min limit, and plays `CLOSED` or `FAILED`.
- **Model downloads (`LocalModelManager`):** at most one daemon worker thread, started
  only on explicit user download (`start_download()`), streaming HTTPS chunks into `0o600`
  temp files with 15 s socket timeout, wall-clock deadline, byte/gzip caps, strict
  redirect host check, and SHA-256 verification before atomic `os.replace`.
- **UI/audio/notifications/privacy:** `Sounds` (`QtMultimedia`) runs on the owning Qt
  main thread; `Notifications` runs one daemon asyncio worker coalescing by kind; Windows
  `Privacy` runs bounded COM-owning workers (separate worker for `before_caret` reads);
  cleanup and comparison run bounded worker threads described below.

## Optional after-stop cleanup and voice commands (ADR-0007 to ADR-0016, ADR-0025)

The window adds a remembered, default-off **Cleanup** preference, independent of
toggle versus hold-to-talk. The Qt panels forward preference, choice and comparison
changes to the existing core. `runtime.py` wires the adapters and `ui/app.py` updates
processing, recovery and settings-error display:

| Module | Added responsibility |
|---|---|
| `cleanup_mode.py` | Snapshot the preference per session, drain finalized words and lock-guarded latest `draft` slot on the main thread (suppressing both in private fields), parse voice commands, schedule bounded cleanup/prompt work, reject stale results, retain recovery text in memory |
| `cleanup_view.py` | Toolkit-free cleanup status/recovery copy (`COPY_LABEL`, subtitles) shared by QML and TUI |
| `voice_command.py` | Modes (`CLEANUP`, `PROMPT`, `FIX`), fail-closed `validate_mode()` (a model may be given `CLEANUP` or `PROMPT` only, never `FIX`), which modes send context, and anchored linear-time `parse_command()` |
| `prompt_command.py` | Static tool-less `PROMPT_INSTRUCTIONS` |
| `fix_match.py` | `fix OLD to NEW`, standard library only and pure: `parse_request()`, `find_replace()` returning an `Edit(start, end, new)` (`difflib` ratio at least 0.75, words under 4 characters exact, 1 to 3 word runs, best score then nearest the end then shorter, 32,000-character cap) |
| `box_memory.py` | In memory only: what SaySo typed, the app's report and the last dictation; picks what a `fix` searches; after a replacement, `kept_before()` puts the untouched text before the edit back in front of what was typed |
| `fix_delivery.py` | One outcome per `fix`, computed at once: `decide()` returns the `Edit` or why the words are kept (bare, no request, old over three words, case only, no match, nothing to fix); `deliver()` settles an edit as sent, uncertain or pasted |
| `replacer.py`, `replacement.py` | Shared replacement eligibility, edit span, text handling and delivery outcomes |
| `linux/field_replace.py`, `win/replacer.py` | Native replacement edges. Linux forwards BackSpace and commits through IBus. Windows `fix` reads and sets the value of the original writable UI Automation Edit. Windows cleanup and `prompt` can use SendInput (or clipboard paste for newlines/tabs) to replace dictated words. See [ADR-0025](DECISIONS.md#adr-0025-trial-in-place-replacement-on-windows-and-linux). |
| `text_diff.py` | Character-level changes between original and cleaned text |
| `other_models.py` | Tool-less one-shot Claude CLI call |
| `cleanup_error.py` | `CleanupError`, the user-visible reason any cleanup step raises (`cleanup.py` re-exports it) |
| `codex_server.py` | Warm, tool-less `codex app-server`, fresh thread per passage |
| `tinker_cleanup.py` | Inkling (default `Inkling-2-Small`) on Tinker through the `openai` client; no tools offered, key from `~/.config/sayso/tinker.env`, transcript, context and names leave the machine |
| `model_choice.py` | Saved cleanup model; forwards to that adapter |
| `comparison.py`, `comparison_history.py` | Opt-in side-by-side results (one box per model, memory only) and append-only metadata-only `comparisons.jsonl` log (run ID, timestamps, durations, completion order, Jev scores; zero transcripts/prompts/answers/keys) |
| `best_cleanup.py` | Opt-in `Best (Jev)` choice: Jev picks among the checked models' answers; a Jev failure keeps the original |
| `first_cleanup.py` | Opt-in `First` choice: the first good answer from the checked models |
| `model_race.py` | Ask several models at once; shared by `Best` and `First` |
| `jev_judge.py` | One TypeSafe Jev `Choice` over unnamed candidates; key from `~/.config/sayso/typesafe.env`; transcript, context, names, rubric and answers leave the machine. The base URL is fixed in code and the SDK logger is held at WARNING |
| `model_switches.py` | Saved set of unchecked models; unreadable means none is checked and nothing is overwritten |
| `rubric.py` | The built-in ranked cleanup rules, shared by the cleanup models and Jev |
| `rules_file.py` | The rules in use: the owner's `~/.config/sayso/rules.txt`, else `rubric.py`; the data and no-tools guards stay outside it |
| `settings.py`, `ui/settings_editor.py` | One staged draft validates/preflights edits before writes (including `engine` via `speech_engine.py`, gating remote server warnings on `REMOTE`); QML settings forward through Qt bindings and lock unreadable groups |
| `text_file.py` | Read settings files whole; write them atomically and owner-only |
| `names.py` | The owner's names list from `~/.config/sayso/names.txt`, sent with every cleanup request; only a missing file means no names |
| `keyed_client.py` | Shared key lookup, lazy construction and close for the Inkling and Jev clients |
| `transcript.py` | Finalized dictated text (`text`) plus separate revisable `draft` field in memory; `CleanupMode` populates both while skipping private fields, and **Copy** reads `text` only |
| `cleanup.py` | The shared instructions, request (`request_text`) and output validation; and the Gemini adapter, which keeps one ACP server warm with a fresh session per passage |
| `acp_transport.py` | Serialize bounded JSON-RPC, match request IDs, reject permission/filesystem/terminal requests and enforce deadlines |
| `linux/ibus_engine.py` | Own native preedit composition for live Local TinyASR drafts and cleanup previews, then finalize the owned raw or corrected passage once without deleting committed text |
| `dictation.py` | Finish cleanup only after the stream's final words; keep the input method active until pending work completes |

**Finalized text and live draft delivery (ADR-0007, ADR-0029):**
- On Linux with IBus `PREEDIT_TEXT` support, `IBusTextEntry.update_draft()` renders
  intermediate drafts in engine-owned preedit for both **Cleanup** ON
  (`IBus.PreeditFocusMode.COMMIT` once finalized `token.original` exists; `CLEAR` when
  draft-only) and **Cleanup** OFF (`CLEAR`, cleared before committing finalized words
  while keeping `token.valid` active for subsequent drafts). Draft-only preedit never
  commits or records `landed` on raw/native finish; `replace_passage()` and
  `FieldReplacer._preview()` refuse `not token.preview` or non-empty `draft`.
- On Windows (`WinTextEntry.update_draft()` is an explicit no-op) and non-preedit Linux
  clients, drafts appear in **Output text** (`Main.qml` `outputDraft`) and `sayso tui`
  only, while finalized words enter target apps as committed text.
- Password/private fields immediately suppress both finalized words and pending drafts
  (`_suppress()` clears `session` draft, `Transcript.draft`, and calls
  `update_draft(token, "")`; `SEC-014` Windows UIA password limits remain carried).

With Cleanup off, finalized words queue for immediate main-thread commit. With Cleanup on
and a supported Linux client, finalized words accumulate in an owned inline preedit while
cleanup is pending. After mic-off and final stream flush, a worker passes finalized
`session.text` (never `draft`) to the selected cleaner (`model_choice.py`). `CleanupMode`
runs one such worker at a time and keeps only the latest pending session. Starting a new
session revokes older automatic correction; stale results and results after quit cannot edit
the field. Each new dictation clears Output text. The owned raw preview is finalized once
on failure, context loss/reset, a new session or quit. A valid completion commits the
corrected owned composition.

Windows and Linux clients without preedit receive raw words as committed text. The
[source trial in ADR-0025](DECISIONS.md#adr-0025-trial-in-place-replacement-on-windows-and-linux)
attempts to replace those words for cleanup and `prompt` when the passage still qualifies.
If the target is unavailable when the answer arrives, the window offers the result for copy.
Windows also falls back if a shortcut modifier is held. A delivery that may have deleted text
without inserting the replacement shows an uncertainty message. SEC-004 documents the risks
of relying on cached cursor evidence. Native desktop verification and acceptance for ordinary
enablement of the expanded scope remain pending.

Every adapter offers `name`, `available`, `prepare()`, `clean(text, context, *, mode=CLEANUP)` and
`cancel()`. `Best` and `First` offer the same, so the controller does not know it is
using several models. Cleanup instructions come from `rubric.py` (or `rules.txt`), prompt
instructions from `prompt_command.py` (a `fix` never reaches an adapter), and the user turn
from `request_text(text, context, mode)`.

### Several models at once

For `Best` and `First`, `model_race.py` starts one daemon thread per checked,
set-up model, and the cleanup worker reads answers as they arrive.

- `First` returns the first successful answer. `Best` waits for all of them; from 15 s
  after the start it stops once one has succeeded, and it gives up at 40 s. It then asks
  Jev about the distinct answers (5 s timeout, no retry).
- **Stragglers are not cancelled.** They run to their adapter's own deadline (Gemini
  20 s; Claude, Codex and Inkling 30 s). The group limit does not stop them; Quit
  cancels every cleaner. Codex and Gemini serialize their own requests, so a straggler
  can delay the next passage's call to the same model. The one-worker rule does not
  bound how many model calls overlap across passages.
- With **Compare models** on and a single model chosen, `comparison.py` starts its own
  thread for each other checked model. With `Best` or `First` it reads the group's
  answers instead, so no model is called twice.
- Group boxes are built on the Qt main thread when the 250 ms poll reads them. Each built
  box is cached until its answer changes; the first character diff of each still costs
  main-thread time that grows faster than the text (backlog).

### Settings and failures

Only a missing file counts as "no names" or "nothing unchecked". A `names.txt` that is
unreadable, not UTF-8 or over 4,000 characters raises `CleanupError`. An unreadable
`models-off` checks no model and is never overwritten; that error and a failed save
reach the status line and notify once (`CleanupMode.settings_error`). An unreadable or
invalid `speech-engine` fails loud (`SettingsDraft` locks `"engine"` and refuses save).
The saved model choice does not yet follow this rule: `model_choice.py` silently uses
Codex when it cannot be read (backlog).

### Gemini adapter

The Gemini model (built in: `gemini-4-hydrogen-low`, see `model_names.py`) runs through
a warm `agy acp` process with a fresh ACP session per passage; a changed model replaces
the warm process. A production two-passage probe took 2.542 s cold and 1.744 s warm in the
same process with distinct session UUIDs; these are samples, not a latency SLA.

The adapter uses `agy` 1.5.22 with cached authentication and ACP v1 JSON-RPC over
stdin/stdout. Preparing it makes a fresh empty session; after delivery, background work
closes that session and prepares the next. It never calls session/load/resume. Explicit
model configuration is checked, default customizations are excluded, the cleanup-only
profile denies external actions, and no client file/terminal capabilities are
advertised. Permission requests are answered cancelled; other client requests are
unavailable. Reply text is filtered to the current session and matching request; tool
attempts reject the result.

The CLI searches PATH then `~/.local/bin/agy`. Bounds are 32k input characters (all
adapters), 64k result characters and 512k received bytes per protocol call, with a 20 s
request deadline including lock/preparation wait. Timeout or Quit kills the owned
process group; cancellation rechecks spawn registration races and cannot respawn. After
32 sessions the server is retired to bound closed-session caches/records. Permission
rules are not an OS sandbox. See the warm-ACP receipt in `agents/neo/agy_warm_spike.md`.

The process cwd/profile/log and records live in an owned mode-0700 temporary
`~/.gemini/sayso-cleanup-*` namespace. Records can remain until process retirement
or Quit; teardown removes only that namespace, best effort. Crash residue and Google
service-side retention remain explicit limits; other CLI conversations, settings and
authentication are untouched. One observed warm process used 260,920 kB resident memory
(about 255 MiB); an actual cancel returned in 0.0004 s and its group/namespace were
gone within 3 s.

### Prompt command (ADR-0014, ADR-0015)

When **Cleanup** is on, `CleanupMode.finish` checks stream failure, input overflow
(>32,000 characters), and private/password fields (both sticky `token.sensitive` and
live `entry.private_field`, clearing `Transcript` on sensitive skip) before calling
`voice_command.parse_command()`. A completed dictation starting with the standalone
word `prompt` (case-insensitive, optional leading whitespace, followed by space or
separator punctuation — excluding hyphenated compounds, filenames, identifiers, and
prefix words) switches the session to `mode="prompt"` and strips the trigger. A bare
`prompt` with no body skips LLM, Jev, Compare, and `names.txt` reads, invalidates the
preview once, and reports why.

- **Shared `mode` contract and trust boundary:** `clean()`, `JevJudge.pick()`,
  `Comparison.start()`, `Race`, and `candidates()` take an explicit `mode` parameter
  validated fail-closed by `validate_mode()`. In prompt mode, `CleanupMode._launch`,
  `request_text()`, and `JevJudge.pick()` unconditionally omit field `context` and
  `rules.txt`/`rubric.RULES` to block indirect prompt injection and proofreading refusals,
  while keeping `names.txt` as JSON-encoded spelling reference data with fail-loud
  `CleanupError` validation. `validated_text()` rejects empty, >64,000-character, C0
  (other than `\n`, `\t`, `\r`), DEL (`0x7F`), and C1 (`0x80`–`0x9F`) output.
- **Adapter isolation and hardening (SEC-009, SEC-010):**
  - **Codex (`codex_server.py`):** keeps one warm `codex app-server` and passes
    `baseInstructions=instructions(mode)`, `developerInstructions=""`, and
    `approvalsReviewer="user"` per ephemeral `thread/start`. Disables 18 tool/capability
    features (`DISABLED`), applies 8 `-c` overrides (`CONFIG_OVERRIDES`, disabling
    `web_search`, inherited `developer_instructions`, `AGENTS.md` via
    `project_doc_max_bytes=0`, history persistence, and environment/apps/permissions/collaboration
    instructions) plus per-MCP disables; `_collect()` rejects server-initiated JSON-RPC
    requests (`"id" in message`), filters notifications by `threadId`, and enforces a
    cumulative `MAX_BYTES` (2 MB) cap per turn; `clean()` pre-validates `request_text()`
    and bounds `_io_lock` to the request deadline.
  - **Gemini (`cleanup.py`, `AgyCleaner`):** tracks the full written profile
    (`_profile_text(mode)` with mode-specific frontmatter description and `instructions(mode)`)
    and resets the owned process group and temporary `~/.gemini/sayso-cleanup-*`
    namespace whenever mode or rules change, while keeping consecutive same-mode calls
    warm (`_reset()` clears `_profile`); pre-validates `request_text()` before touching
    the warm server.
  - **Claude (`other_models.py`, `ClaudeCleaner`):** one-shot subprocess passes
    `--permission-prompts none` alongside `--safe-mode`, `--tools ""`,
    `--strict-mcp-config`, `--setting-sources ""`, `--no-session-persistence`,
    `--disable-slash-commands`, and `--system-prompt instructions(mode)`; pre-validates
    before spawn and caps stdout (`_communicate_bounded`, `MAX_CLI_BYTES`) with
    process-group `SIGKILL` on overflow or timeout.
  - **Inkling (`tinker_cleanup.py`, `InklingCleaner`):** sends no `tools`, pre-validates
    before `_connect()`, and clamps `logging.getLogger("openai")` to `WARNING` in
    `_create()`.
- **Multi-model, Jev prompt rubric, and plain Compare rendering:** `FirstCleaner` and
  `BestCleaner` key `_latest` by `(text, mode)` and clear `_latest` on `cancel()`.
  `JevJudge.pick(..., mode=PROMPT)` uses `PROMPT_QUESTION` over
  `{"prompt": text, "speakers_names_and_terms": known_names()}` (judging accuracy,
  directness, completeness, and clarity while penalizing filler, unnecessary refusals,
  and tool/file claims); a single distinct answer skips Jev, and Jev failure keeps the
  original text without silent substitution. `Comparison` formats prompt answers as
  plain untagged `((SAME, answer.strip()),)` runs (no character diff, no `"No changes"`
  label).
- **Delivery, UI scroll behavior, and complexity hygiene:** In prompt mode, `CleanupMode`
  skips the `"No edits needed."` shortcut in both `_accept()` and `_keep_aside()`,
  sets `diff = ()`, uses mode-specific copy (`_COPY`: `"Evaluating prompt…"`,
  `"Answer inserted."`, `"Copy answer"` on recovery), and drains `_results` / resets
  memory on `shutdown()`. In `ui/qml/Main.qml`, the read-only `TextArea` (`outputText`,
  `TextEdit.PlainText`) tracks `previousText` in `onTextChanged` and moves `cursorPosition`
  to the end only when `window.view.streamed && previousText.length > 0 &&
  text.startsWith(previousText)`, resetting to `0` on full replacement so multi-line
  answers open at line 1.

### Fix command (ADR-0016)

`fix` is a command, not a model mode: `fix OLD to NEW` is a local find and replace. No model,
Jev, provider, `names.txt` or `rules.txt` is involved, so nothing about a `fix` leaves the
machine, and **Compare models**, **First** and **Best (Jev)** do not apply. `CleanupMode`
reads the target from `box_memory` when the dictation ends, `fix_delivery.decide()` parses the
request and calls `fix_match.find_replace()`, and the outcome is settled at once. A `fix` that
is not a request, has no target or no match keeps the spoken words as dictated. The design is in
`docs/sprints/ARCH_SPRINT5.md`. Both platforms use the shared matcher. Linux edits the
available caret-bound text. Windows snapshots the original writable Edit before sending the
spoken command. It writes the corrected whole value only when removing the landed command from
the current value reconstructs the original exactly and the focus and value still match.
Windows leaves unsupported controls intact
and can offer a correction of the last dictation. A wrong near match can change unintended words.
**Copy old text** is available for recovery after a write. See
[ADR-0025](DECISIONS.md#adr-0025-trial-in-place-replacement-on-windows-and-linux) for trial limits.

### Data and diagnostics

- **Network & model weights:** With **Local TinyASR** and **Cleanup** off, zero outbound
  requests happen once the two pinned `.gz` model files (`35,337,796` bytes total) are
  cached in `cache_dir("tinyasr")` (never bundled in git or the wheel; never auto-fetched).
  With **Remote Kyutai**, audio and the API key go to `STT_SERVER_URL`.
- **Transcripts, drafts, and cleanup:** Finalized transcripts and prompts leave the
  machine only for enabled, nonempty, non-sensitive completed sessions within the limit,
  to the providers in use (ADR-0009). Pending drafts never enter target apps as committed
  text, `Copy`, `BoxMemory`, Cleanup models, logs, or notifications. SaySo saves no
  transcript history (**Output text** is memory only and cleared on Quit) and logs no
  transcript, prompt, draft, or model bodies. Logs carry phases, mode (`cleanup`,
  `prompt` or `fix`), lengths, model names, durations, Jev's winning probability, error
  types and static skip/preview invalidation reasons. Enabled comparisons also append
  metadata-only records to `comparisons.jsonl` (`comparison_history.py`).
- **Notifications & sound cues:** Failure/recovery notifications remain visible with the
  window hidden (`system/notify.py`, filtered through `notification_text.safe_status`).
  Stream feedback (`READY` / `CLOSED` / `FAILED`) fires on actual engine open, flush,
  failure, or 5-min limit rather than microphone toggles or received words. `CleanupMode`
  emits `CLEANUP` only after corrected preview text is applied. `Sounds`
  (`system/sounds.py`) plays desktop sounds nonblockingly on the owning Qt main thread
  via `QtMultimedia` (`QMediaPlayer` + `QAudioOutput`), backed by `CueQueue`
  (`cue_queue.py`, max 4 coalesced cues, 2 s single-shot timeout) — freedesktop files on
  Linux (`sound_cues.py`, `/usr/share/sounds` or `/run/host/usr/share/sounds`) and
  `%SystemRoot%\Media` WAVs on Windows (`win/host.py`). The package bundles no sounds;
  missing files or unavailable playback stay silent without interrupting dictation.
- **Core dependencies (`pyproject.toml`, `requires-python = ">=3.12"`):** `tinyasr>=0.3,<0.4`
  (lazy-imported inside `_open_model()` so transitive `av` FFmpeg libs do not load at
  startup; `SEC-024`), `websockets`, `msgpack`, `openai`, `typesafe-sdk>=0.7,<0.8`,
  `PySide6-Essentials`, `PySide6-Addons`, `desktop-notifier`, `platformdirs`, and
  `comtypes` on `win32`. See [SDLC](SDLC.md) for toolchain, licensing, and known gaps.
