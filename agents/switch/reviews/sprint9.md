# Sprint 9 security reviews

## 2026-12-31 — Design Gate 2b (`*sec threat sprint9`)

- **Verdict:** No blocking findings (conditions for Tank Phase 0 and Neo below)
- **Date / reviewer:** 2026-12-31 / Switch
- **Target and version:** `docs/sprints/ARCH_SPRINT9.md` (draft, 2026-12-31) and `ADR-0026`..`ADR-0029` in `docs/DECISIONS.md` (`L831-L956`), against `docs/sprints/USER_STORIES_SPRINT9.md` and current `main` boundaries (`paths.py`, `text_file.py`, `env_file.py`, `server_config.py`, `settings.py`, `cleanup_mode.py`, `dictation.py`, `transcript.py`, `presentation.py`, `notification_text.py`, `runtime.py`, `stt_stream.py`, `capture_buffer.py`, `audio.py`, `Main.qml`, `Settings.qml`, `tui/app.py`, `tui/render.py`, `pyproject.toml`, `Makefile`, `.githooks/pre-commit`)
- **Assurance level:** L2 standard — introduces a prebuilt native binary wheel executing in-process, outbound HTTPS downloads of ~33.8 MiB parsed by native code, local file caching, and live draft handling near password/private fields and saved API keys
- **Findings:** 4 new open (Critical 0, High 0, Medium 3, Low 1) + carried pre-existing gaps (`SEC-007`, `SEC-008`, `SEC-011` active, `SEC-014`, gitleaks/Makefile hook gaps)
- **Related work:** `STORY-SAYSO-35`..`STORY-SAYSO-39`, `ADR-0026`..`ADR-0029`, `SEC-007`, `SEC-008`, `SEC-011`, `SEC-014`

### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Mouse | Plan Sprint 9 tasks carrying Tank Phase 0 (`SEC-020` + `security-scan` gaps) and Neo implementation conditions (`SEC-021`, `SEC-022`, `SEC-023`) plus Trin security regressions | Before Sprint 9 Phase 0 / Phase 1 dispatch |
| Tank | Execute Phase 0: inspect `tinyasr==0.3.0` wheel binaries/transitive deps/license/`models.json`, verify `offline=True` (or explicit local paths), cross-check SHA-256 digests against upstream `dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84`, verify `bobp make package` excludes weights, and triage pre-existing gitleaks/SAST/`pip-audit` gaps | Phase 0 (before Neo implements `local_models.py` / `tiny_asr_stream.py`) |
| Neo | Implement `SEC-021` (redirect/scheme/deadline/decompression/attempt-isolation), `SEC-022` (draft/private drain & projection, `lstat`+`O_NOFOLLOW`+`(st_dev, st_ino, st_size, st_mtime_ns)` cache check, `Text.PlainText` / `rich.text.Text`), and `SEC-023` (`cache_dir` basename + symlink root handling, error/log sanitization, draft cap, control-char hygiene, non-deadlocking `close()`) | Phase 1 / Phase 2 (before Switch Phase 5a) |
| Trin | Add synthetic regression tests for redirects/downgrades, gzip bombs, SHA-256 mismatch, cancel/concurrent attempts, mid-phrase password draft suppression (empty `words` queue), `Text.PlainText` / markup strings, exact `_KNOWN` notifications, and `speech-engine` corruption/legacy key isolation | Phase QA |
| Switch | Phase 5a `*sec review` of implemented Sprint 9 diff with `bobp make security-scan` and Bandit SAST evidence | Before Sprint 9 merge/close |

### Scope and Threat Model

- **In scope:** Architecture and trust boundaries for Sprint 9 Local TinyASR (`speech_engine.py`, `local_models.py`, `tiny_asr_stream.py`, plus listed surgical edits to `paths.py`, `audio.py`, `stt_stream.py`, `runtime.py`, `dictation.py`, `transcript.py`, `cleanup_mode.py`, `controller.py`, `presentation.py`, `notification_text.py`, `settings.py`, `settings_editor.py`, `Settings.qml`, `Main.qml`, `tui/app.py`, `tui/render.py`, `pyproject.toml`).
- **Out of scope:** Product code (not yet written), tests, builds, native desktop/Windows runs, `field_replace.py` / `win/text_entry.py` (unchanged), Cleanup LLM prompt injection (unchanged).
- **Assets worth protecting:** User microphone audio and dictated/draft text (especially in password/private fields); Kyutai `STT_API_KEY` in `stt.env` and legacy `~/.config/pi-patch/stt.env`; integrity of executed native code and parsed `.onnx`/`.tzf` model files; local disk/RAM/UI responsiveness; engine-selection integrity (no silent Local↔Remote audio routing).
- **Entry points and trust boundaries:**
  1. PyPI native wheel `tinyasr>=0.3,<0.4` (`yshalsager/tinyasr-python`, wrapping upstream `dkaraush/tinyasr`) → in-process execution with full user privileges.
  2. Explicit HTTPS download in `local_models.py` → `raw.githubusercontent.com/dkaraush/tinyasr/<pinned-commit>/models/*` (only new outbound path).
  3. Local cache directory (`cache_dir("tinyasr")`) and model files parsed by native code.
  4. Local config `config_dir() / "speech-engine"` (and read-only coexistence with `stt.env` / legacy `stt.env`).
  5. Microphone 16 kHz PCM16 capture → `TinyAsrStream` → `Partial` / `Commit` events → `Session` / `Transcript.draft` / `Main.qml` / `sayso tui` / `notification_text.py` / logs.
- **Applicable standards (`references/practices.md`):**
  - **STRIDE:** Spoofing (model host / redirect), Tampering (wheel, model bytes, `speech-engine`, cache TOCTOU), Repudiation (N/A: single-user local desktop app), Information disclosure (drafts in password fields, raw exceptions/paths in logs & notifications, unintended audio sent to Kyutai, legacy API key copy), Denial of service (slow-drip download, gzip bomb, runaway `Partial` / buffer, shutdown deadlock, rapid re-download race), Elevation of privilege (compromised wheel or malicious `.onnx` parsed in native code executes as local user).
  - **OWASP ASVS 5.0.0 (L2):** File upload/download integrity, output encoding (`Text.PlainText`, `rich.text.Text`), error/log sanitization, resource limits, dependency integrity.
  - **CWE Top 25 (2025) / targeted CWEs:** CWE-22, CWE-59, CWE-79, CWE-209, CWE-319, CWE-359, CWE-367, CWE-400, CWE-409, CWE-494, CWE-532, CWE-918, CWE-1357.
  - **SLSA 1.2:** Provenance and hash pinning of `tinyasr` wheel and upstream model weights.
  - **Not applicable:** OWASP CI/CD (no workflow changes in Sprint 9); OWASP GenAI/Agentic (no new LLM/tool/agent surface; `draft` never enters Cleanup LLMs).

### Mandatory Entry Checks, Method, and Coverage

- **Gitleaks / hooks check (`scan-setup.md`):**
  - `gitleaks version` → `8.30.1`.
  - `git config core.hooksPath` → `.githooks`; `.githooks/pre-commit` exists and is executable (`-rwxr-xr-x`).
  - **Pre-existing gaps (routed to Tank, not introduced by Sprint 9):**
    1. `.githooks/pre-commit` invokes `gitleaks protect --staged --redact` (legacy subcommand, missing `--ignore-gitleaks-allow`). `scan-setup.md` requires `gitleaks git --pre-commit --staged --redact --ignore-gitleaks-allow`.
    2. `Makefile` `security-scan-secrets` runs `gitleaks detect --source .` (committed history only; misses uncommitted working-tree changes and `--ignore-gitleaks-allow`).
    3. No `security-scan-sast` target (`bandit` runs only in `make lint`, without `--ignore-nosec` reporting) and no `security-scan-python` (`pip-audit`) / lockfile (`SEC-007`).
- **Risk-acceptance expiry check (`accepted-risks.json`):**
  - `SEC-011` (`nerd_dock/field_replace.py`, Linux `fix` replacement): accepted 2026-12-09, **expires 2027-03-09** (68 days remaining; warn from 2027-02-23). Sprint 9 leaves `field_replace.py`, `box_memory.py`, the 30 s hold, and what `fix` removes untouched; recheck trigger is not fired.
- **Scans run:** Not run — Stage 1 design review only (no product code or diff created; no tests/builds authorized).
- **SAST coverage:** N/A (design review; no Sprint 9 code diff yet — Bandit runs in Phase 5a via `lint`/SAST; missing `security-scan-sast` target noted above as a pre-existing Tank gap).
- **Not covered:** Actual `tinyasr==0.3.0` wheel internals, native binaries, transitive deps, `models.json` contents, exact `Model(...)` offline signature, and Windows `win_amd64` / Python 3.14 wheel behavior (all deferred to Tank Phase 0 and owner Windows verification).

### Threat-Model Area Checklist

| Area | What to check | Result |
|---|---|---|
| Input handling and injection | Strict `"local"`/`"remote"` allowlist in `speech-engine`; plain-text QML (`Text.PlainText`) and `rich.text.Text`; control-char hygiene; `cache_dir` basename check | Pass with conditions: [SEC-022](../findings/2026-12-31-sprint9-draft-privacy-toctou-markup.md), [SEC-023](../findings/2026-12-31-sprint9-cache-path-and-error-hygiene.md) |
| Authentication and sessions | `stt.env` and legacy `~/.config/pi-patch/stt.env` untouched when switching to Local; legacy key never copied; `server` draft preserved untouched; `os.path.isfile()` compatibility for symlinked dotfile setups | Pass (verify in Phase 5a) |
| Authorization and access control | `LocalModelManager` download triggered only by explicit user action (never launch/switch/Remote/Start/hotkey/`d` when Remote or ready); zero silent Local↔Remote fallback | Pass (verify in Phase 5a) |
| Secrets and cryptography | Pinned HTTPS TLS verification (no unverified SSL context); SHA-256 verification before atomic commit and on load; hashes cross-checked against upstream commit, not wheel `models.json` alone | Finding: [SEC-020](../findings/2026-12-31-sprint9-tinyasr-supply-chain.md), [SEC-021](../findings/2026-12-31-sprint9-downloader-hardening.md) |
| Data protection and privacy | Zero outbound network when Local + Cleanup off; drafts excluded from target apps, `Copy`, `BoxMemory`, Cleanup LLMs; password/private suppression covers `draft` even when `words` queue is empty; `SEC-014` Windows limit carried | Finding: [SEC-022](../findings/2026-12-31-sprint9-draft-privacy-toctou-markup.md) (plus carried `SEC-014`) |
| Error handling and logging | Exact `_KNOWN` entries in `notification_text.py`; no raw `str(exc)`, paths, URLs, audio, transcript, or draft in `last_error`, `ModelSnapshot.error`, or logs | Finding: [SEC-023](../findings/2026-12-31-sprint9-cache-path-and-error-hygiene.md) |
| Dependencies and supply chain | Native binary wheel `tinyasr>=0.3,<0.4` (`yshalsager/tinyasr-python` wrapping `dkaraush/tinyasr`), GPL-3.0-or-later license check, unlocked deps (`SEC-007`), `models.json` two-party trust | Finding: [SEC-020](../findings/2026-12-31-sprint9-tinyasr-supply-chain.md) (plus carried `SEC-007`) |
| Configuration, build, and CI | Python floor `>=3.12`; `bobp make package` excludes weights; pre-existing gitleaks/SAST/`pip-audit` gaps | Pass with Phase 0 checks (`SEC-020`; Tank hook gaps noted above) |
| Files, processes, and network | `0o700` cache dir (`private_directory` symlink-root edge case on `/home -> /var/home`), `O_NOFOLLOW`/`nlink==1`/`0o600` temp files, unique `mkstemp`, redirect/scheme/deadline/gzip-bomb caps, TOCTOU `(st_dev, st_ino, st_size, st_mtime_ns)` | Finding: [SEC-021](../findings/2026-12-31-sprint9-downloader-hardening.md), [SEC-022](../findings/2026-12-31-sprint9-draft-privacy-toctou-markup.md), [SEC-023](../findings/2026-12-31-sprint9-cache-path-and-error-hygiene.md) |
| Business logic and abuse cases | 5-min `StreamLimitError` stops cleanly with Hold held; `words_confirmed=True` does not bypass `overflow`/`private`; Hold released during load emits no words; `Dictation._queued` prevents concurrent streams; `draft` capped; `close()` non-deadlocking | Pass with conditions (`SEC-021`, `SEC-022`, `SEC-023`) |

### Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-020](../findings/2026-12-31-sprint9-tinyasr-supply-chain.md) | Two-party supply-chain trust root and unpinned wheel provenance for `tinyasr>=0.3,<0.4` | Medium | Open | Tank |
| [SEC-021](../findings/2026-12-31-sprint9-downloader-hardening.md) | `urllib.request` redirect/downgrade, wall-clock deadline, gzip-bomb, and attempt-race gaps in `local_models.py` | Medium | Open | Neo |
| [SEC-022](../findings/2026-12-31-sprint9-draft-privacy-toctou-markup.md) | Draft/private drain edge case, QML `AutoText` markup default, and cache-load TOCTOU fingerprint | Medium | Open | Neo |
| [SEC-023](../findings/2026-12-31-sprint9-cache-path-and-error-hygiene.md) | `cache_dir` traversal/symlink-root handling, `speech-engine` symlink note, error/log sanitization, and DoS caps | Low | Open | Neo |

### Carried Pre-existing Findings (Unchanged)

- **`SEC-007` (Low, Open):** Python dependencies are unlocked and unaudited (no lockfile, no `pip-audit`). Adding the native binary wheel `tinyasr` increases practical exposure; tracked alongside `SEC-020`.
- **`SEC-008` (Low, Open):** Hold-to-talk open-mic risk. Local TinyASR's 5-minute `StreamLimitError` bounds a single local hold session but does not close the general risk.
- **`SEC-011` (High, Accepted — expires 2027-03-09):** Linux `fix` replacement. Not triggered by Sprint 9.
- **`SEC-014` (Medium, Open):** Windows password probe silence — extends naturally to `Transcript.draft` on Windows (drafts are withheld only when UIA positively identifies a password box).

### Root Causes and Recommendations

All four new findings reflect the same pattern: the architecture sets sound high-level invariants (allowlist, SHA-256, `offline=True`, separate `draft`, exact `_KNOWN` strings), while leaving concrete stdlib/Qt/POSIX edge cases implicit for Phase 0 and implementation. Locking those exact mechanics into Tank Phase 0 and Neo Phase 1/2 tasks avoids any redesign of `ARCH_SPRINT9.md`. Note one positive architectural choice worth preserving: keeping `tinyasr` behind `Dictation.new_stream` and separating `speech-engine` from `stt.env` eliminates any regression path into the OS text-entry adapters or Remote Kyutai credentials.

### Sign-off

- **Re-review needed:** Yes — Phase 5a `*sec review` after Tank Phase 0 and Neo implementation (`local_models.py`, `tiny_asr_stream.py`, `speech_engine.py`, and touched modules).
- **Risk acceptance:** None added. Existing `SEC-011` acceptance remains unchanged (accepted 2026-12-09, expires 2027-03-09).
- **Verification:** Pending Phase 0 wheel inspection and Phase 1/2 implementation + Trin QA + Phase 5a scans.

SAST: N/A (design review; no Sprint 9 code diff yet — Bandit runs in Phase 5a via lint/SAST; missing `security-scan-sast` target noted for Tank)

security gate (design): No blocking findings

Severity: Medium | Verdict: No blocking findings | Owner: Mouse

---

## 2026-12-31 — Phase 0 Security Check (`S9-0.2`, `SEC-020`)

- **Verdict:** No blocking findings (`S9-0.1` cleared; Neo Phase 1–3 conditions pinned below)
- **Date / reviewer:** 2026-12-31 / Switch
- **Target and version:** `git diff pyproject.toml docs/SDLC.md`, `agents/tank/sprint9_phase0.md`, installed `tinyasr==0.3.0` (`_models.py`, `models.json`, `Model.__init__`, `Model.stream`), and `build/package/sayso-0.9.0-py3-none-any.whl`
- **Assurance level:** L2 standard — third-party native binary wheel dependency and transitive FFmpeg shared libraries
- **Findings:** `SEC-020` (Medium, Open — Tank Phase 0 evidence verified; Neo pinning pending), new `SEC-024` (Low, Open — transitive `av==19.1.0` / bundled FFmpeg/`libx264`/`libx265` footprint & redistribution note); `SEC-021`, `SEC-022`, `SEC-023` remain Open for Neo Phase 1–3
- **Related work:** `S9-0.1`, `S9-0.2`, `SEC-007`, `SEC-020`..`SEC-024`, `ADR-0026`, `ADR-0028`, `STORY-SAYSO-35` AC3

### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Neo | In Phase 1–3, pin the verified `dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84` compressed sizes/SHA-256 digests (`en-ru-uk.tzf.gz`: `33400935` / `5215d4e6...`, `silero_vad.onnx.gz`: `1936861` / `4f4fd094...`) and exact decompressed byte caps (`38257705` / `2204103`); always call `tinyasr.Model(Path(...), vad=Path(...), offline=True)` and `model.stream(language="en")`; enforce `SEC-021`..`SEC-023` (especially `lstat`+`O_NOFOLLOW`+SHA-256 before calling `Model`, since `_models._read()` follows symlinks and runs unbounded `GzipFile.read()`) | Before Phase 5a |
| Tank | Clean stale `sayso-0.8.0.dist-info` in Linux `venv/` at sprint-close `sdlc-check`; if SaySo is ever frozen/bundled (AppImage/Flatpak/Windows installer), review `av` bundled FFmpeg/`libx264`/`libx265` licensing (`SEC-024`); carry pre-existing gitleaks/SAST/`pip-audit` gaps under `SEC-007` | Sprint close / before any binary bundling |
| Switch | Verify pinned hashes, `Path` + `offline=True`, `SEC-021`..`SEC-023`, and `av` non-import on streaming path during Phase 5a `*sec review` | Before Sprint 9 merge |

### Evidence Inspected (Independently Confirmed)

- **`git diff pyproject.toml docs/SDLC.md`:** Only `requires-python = ">=3.12"` and `"tinyasr>=0.3,<0.4"` added to `pyproject.toml`; `docs/SDLC.md` accurately records runtime floor, wheel platforms, licenses (incl. `av` / `libx264` / `libx265`), cache path, no-Rust/no-system-FFmpeg requirement, pre-existing security-scan gaps, Windows unverified status, stale `sayso-0.8.0.dist-info`, and `[tool.ruff] target-version = "py310"` lag. No secrets, scripts, or unexpected metadata.
- **Direct inspection of `tinyasr==0.3.0` (`venv/bin/python`):**
  - `tinyasr/models.json` matches Tank's report byte-for-byte for `en-ru-uk` (`size=33400935`, `sha256=5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53`) and `silero_vad` (`size=1936861`, `sha256=4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13`). Cross-checked by Tank against GitHub Git Trees API + streamed HTTPS bytes from `dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84` and Silero VAD v6.3 `NOTICE.md`.
  - `tinyasr/_models.py` `load(model, vad, offline)`: passing **`Path` objects** for both `model` and `vad` bypasses `_cached()` completely (zero access to `~/.cache/tinyasr`, zero download); `Model.stream(language="en")` avoids `load_detector` / `tinylid`.
  - `tinyasr/_models.py` `_read(path)`: uses `path.stat()` (follows symlinks) and `gzip.GzipFile(fileobj=f).read()` (unbounded decompression). Verified `.gz` hashes prevent a valid cached file from being a gzip bomb, but Neo must enforce bounded decompression on download (`SEC-021`) and `lstat`+`O_NOFOLLOW`+SHA-256 right before `Model(...)` (`SEC-022`) to close the symlink/TOCTOU window in the private `0o700` cache directory.
  - Note: `tinyasr._models._HTTPSRedirects` checks `newurl.startswith('https://')` only (would still allow arbitrary HTTPS hosts) — confirming SaySo's choice (`ADR-0028` + `SEC-021`) not to use `tinyasr`'s built-in downloader is sound.
- **Direct inspection of `build/package/sayso-0.9.0-py3-none-any.whl`:** `119` entries, `0` model/binary extensions (`.gz`, `.tzf`, `.onnx`, `.bin`, `.so`, `.dll`, `.dylib`, `.pt`, `.safetensors`), `Requires-Python: >=3.12`, `Requires-Dist: tinyasr<0.4,>=0.3`, `License-Expression: GPL-3.0-only`.
- **`bobp make security-scan` (`build/build.out`, exit 0):** `gitleaks detect --source .` scanned `419` commits (`~74.05 MB`) in `3.56s`, `0` leaks found. Uncommitted changes (`pyproject.toml`, `docs/SDLC.md`, `agents/tank/sprint9_phase0.md`) reviewed manually (not scanned by `gitleaks detect`).

### Explicit Weighing of `av==19.1.0` Transitive Dependency (`SEC-024`)

- `av==19.1.0` (`29.6 MB` wheel / `~111.9 MB` installed) bundles 35 FFmpeg shared objects including `libx264` and `libx265` solely for `tinyasr`'s unused `Model.transcribe()`.
- **Severity rationale (Low, non-blocking):** SaySo uses `Model.stream()` only (`av` / `tinyasr._audio` are unreachable in normal dictation), and SaySo's own wheel does not redistribute `av`. However, every installed user environment (including Remote-only users) carries ~112 MB of unpinned native media-codec libraries on disk — expanding latent CVE exposure while `SEC-007` lacks a lockfile/`pip-audit` — and any future frozen bundle would trigger FFmpeg/`libx264`/`libx265` redistribution/license review. Owner awareness recommended (no Phase 0 block; future option: request optional `tinyasr[transcribe]` extra upstream).

### Findings Summary (Phase 0 Delta)

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-020](../findings/2026-12-31-sprint9-tinyasr-supply-chain.md) | Two-party supply-chain trust root and unpinned wheel provenance (`Phase 0 inspection complete; Neo pinning & SEC-007 pending`) | Medium | Open | Neo |
| [SEC-024](../findings/2026-12-31-sprint9-av-transitive-footprint.md) | Unreachable transitive `av==19.1.0` bundles ~112 MB FFmpeg/`libx264`/`libx265` libs | Low | Open | Tank |

### Not Covered / Limitations

- Windows `win_amd64` / Python 3.14 wheel install and runtime remain unverified (pending owner verification).
- `gitleaks detect --source .` did not scan uncommitted files or run with `--ignore-gitleaks-allow`; no `pip-audit`/lockfile (`SEC-007`) and no `security-scan-sast` target (0 `.py` files changed in Phase 0).
- Native `.so` binary reverse-engineering / SBOM inside `tinyasr._native.abi3.so` and `av.libs/` was not performed; `ldd` linkage checked by Tank shows glibc-only for `tinyasr._native.abi3.so`.
- Stale `sayso-0.8.0.dist-info` remains in Linux `venv/` (non-blocking; Tank sprint-close check).

SAST: N/A (Phase 0 changed pyproject.toml and docs/SDLC.md only; 0 Python files changed); Secrets: gitleaks history PASS (419 commits, 0 leaks — uncommitted diff manual-read only, no --ignore-gitleaks-allow); SCA: GAP (no lockfile / pip-audit, SEC-007); native binaries: manual inspection (tinyasr glibc-only, av==19.1.0 bundles FFmpeg/x264/x265)

security gate (phase 0): No blocking findings

Severity: Medium | Verdict: No blocking findings | Owner: Neo

---

## 2026-12-31 — Phase 2 Security Review (`S9-2.2`, `phase-1-core-seam` diff)

- **Verdict:** No blocking findings (`security gate (phase 1): No blocking findings`)
- **Date / reviewer:** 2026-12-31 / Switch
- **Target and version:** Uncommitted `phase-1-core-seam` diff (`sayso/local_models.py`, `sayso/speech_engine.py`, `sayso/system/paths.py`, `sayso/system/audio.py`, `sayso/stt_stream.py`), plus `docs/sprints/UAT_PLAN_SPRINT9.md`
- **Assurance level:** L2 standard — outbound HTTPS downloader, gzip parsing, cache filesystem security, engine allowlist/credential isolation
- **Findings:** `SEC-021` **Fixed**; `SEC-020` & `SEC-023` Phase 1 portions verified (remain Open for Phase 3/4 items + `SEC-007`); `SEC-022` Open (Phase 3/4, with `validate_file` helper ready); `SEC-024` Open (Low, Phase 3 check); new `SEC-025` **Low** Open (`http.client.HTTPException` can strand `status="downloading"`)
- **Related work:** `S9-1.1`, `S9-1.2`, `S9-2.1`, `S9-2.2`, `ADR-0027`, `ADR-0028`, `SEC-020`..`SEC-025`

### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Run `S9-2.3` code review of `phase-1-core-seam` | Next gate |
| Neo | In Phase 3/4: wire `validate_file(..., verify_hash=True)` + `tinyasr.Model(Path(...), vad=Path(...), offline=True)` + `model.stream(language="en")` (`SEC-020`/`SEC-022`), close `SEC-022`/`SEC-023` runtime/UI items, and widen `local_models.py:426` catch to handle `http.client.HTTPException` (or `Exception` logging `type(error).__name__` only) (`SEC-025`) | Phase 3 / Phase 4 (before Phase 5a) |
| Trin | Add synthetic regression test raising `http.client.IncompleteRead` during `response.read()` once `SEC-025` is patched | Next QA pass |
| Switch | Phase 5a `*sec review` on Phases 3–4 diff (incl. `av`/`_audio` non-import check, `SEC-022`, `SEC-023`, `SEC-025`) | Before Sprint 9 merge |

### Manual Inspection & Area Verification

- **`sayso/local_models.py` (lines 1–592):**
  - **Allowlist & pinned hashes (`SEC-020`):** `ASSETS` contains strictly `en-ru-uk.tzf.gz` and `silero_vad.onnx.gz` (no `tinylid`), matching Tank Phase 0 (`dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84`) character-for-character on commit SHA, host, compressed size/SHA-256 (`33400935` / `5215d4e6...`, `1936861` / `4f4fd094...`), and raw size/SHA-256 (`38257705` / `78ab8bfd...`, `2204103` / `f6f4407b...`).
  - **Transport & `# noqa: S310` (`local_models.py:450`, `SEC-021`):** Accepted as justified. `build_https_opener()` constructs an empty `OpenerDirector` with only `HTTPSHandler(context=ssl.create_default_context())`, `UnknownHandler`, `HTTPDefaultErrorHandler`, `HTTPErrorProcessor`, and `_StrictRedirectHandler` (rejects all 3xx). `_verify_asset_url(asset.url)` enforces `https`, exact host `raw.githubusercontent.com`, port `None`/`443`, and no credentials immediately before constructing `Request`. Also checks `status == 200` and `response.geturl() == asset.url`. (`ProxyHandler` is omitted — fail-closed; noted in `SEC-025`.)
  - **Size, deadline, gzip & race isolation (`SEC-021`):** Checks `Content-Length` (if present), streams in `65_536`-byte chunks with `min(CHUNK_SIZE, remaining + 1)` cap against `compressed_size`, checks `FILE_DEADLINE` (`300.0s`) + `SOCKET_TIMEOUT` (`15.0s`), verifies exact compressed SHA-256 **before** `_verify_gzip_fd()`, then performs bounded chunked `zlib.decompressobj(16 + zlib.MAX_WBITS)` checking `raw_size`, `eof`, `unused_data`, trailing bytes, and `raw_sha256`. Uses lock + `_generation` token + `cancel` event checked under lock before `os.replace(temp_path, dest)`, unique `tempfile.mkstemp(prefix=".sayso-dl-", dir=cache)` (`0o600`), `S_ISDIR` guard on `dest`, and `os.samestat`-checked `_safe_unlink`.
  - **Cache metadata & error/log hygiene (`SEC-022`/`SEC-023`):** `validate_file()` checks `lstat` (`S_ISREG`, `st_nlink == 1`, no reparse point, POSIX owner UID, no `0o022`), opens with `O_NOFOLLOW | O_BINARY`, confirms `os.samestat(info, opened)`, hashes with cap, and returns `(st_dev, st_ino, st_size, st_mtime_ns)`. Logs emit `type(error).__name__` or HTTP status integer only — zero `str(exc)`, URLs, headers, or paths; errors use static module constants (`DOWNLOAD_FAILED`, `INTEGRITY_FAILED`, `MISSING_OR_DAMAGED`).
  - **Subtle gap (`SEC-025`, Low):** `_run()` (`local_models.py:426`) catches `(OSError, ValueError)` only; `http.client.HTTPException` (e.g., `IncompleteRead` from `response.read()`) is not an `OSError` subclass and would leave `_snapshot.status` stuck in `"downloading"` (temp file still unlinked in `finally`). Also notes `LocalModelManager(cache_path=...)` calls `private_directory()` directly (expects an already-resolved path; production uses `cache_path=None` → `cache_dir("tinyasr")`).
- **`sayso/speech_engine.py` (`SEC-023`):** Strict `("local", "remote")` allowlist (`ValueError` on invalid/non-str/oversized/unreadable files, zero fallback, zero echoed value/path); `os.path.isfile()` matches `server_config.py:38` for symlinked dotfile setups; `save()` writes only `speech-engine`; docstring honestly disclaims `O_NOFOLLOW` since `text_file.py` follows symlinks.
- **`sayso/system/paths.py` (`SEC-023`):** `_require_basename()` rejects `""`, `"."`, `".."`, `/`, `\`, and non-basename inputs; `cache_dir()` resolves the OS `base` parent (handling `/home -> /var/home`) while enforcing non-symlink, `S_ISDIR`, owner UID, and `0o700` on SaySo's own `sayso/` and `<name>/` leaf directories with zero `chmod`.
- **`sayso/system/audio.py` & `sayso/stt_stream.py`:** Positive rate & positive-even `frame_bytes` validation; `16 kHz` frame size `2560` bytes (80 ms, bounded by `CaptureBuffer`); exact `"No microphone supporting 16 kHz mono PCM16 is available."` error; `engine_kind = "remote"` only in `stt_stream.py`.
- **Untouched OS edge modules:** `git status --short sayso/linux/ sayso/win/ sayso/system/win_hotkey.py` returned empty.

### Tool Results & Coverage

- **`bobp make security-scan` (`build/build.out`, exit 0):** `gitleaks detect --source .` scanned `419` commits (`~74.05 MB`) in `2.88s`, `0` leaks found. Uncommitted Phase 1 files reviewed manually (not scanned by `gitleaks detect`).
- **Bandit / lint (reused from Trin `S9-2.1`, 15:51:00, no source edits since):** `bobp make lint` exit 0 — `ruff check` (`All checks passed!`; `local_models.py:450 # noqa: S310` reviewed above), `ruff format --check`, `vulture`, `bandit` (`0` findings), `pylint` duplicate-code (`10.00/10`), Radon A/B.
- **QA evidence (reused from Trin `S9-2.1`):** `13/13` scenarios PASS (`UAT-S9-P1-01`..`13`), `108 passed, 1 skipped` (`3.21s`), zero live network.
- **Not covered / limitations:** Phase 3–5 runtime/UI/notification/`TinyAsrStream` code not yet written; `gitleaks detect` skips uncommitted working tree and lacks `--ignore-gitleaks-allow`; no `security-scan-sast` target (Bandit ran via `make lint` without `--ignore-nosec`); no lockfile / `pip-audit` (`SEC-007`); Windows `win_amd64` unverified.

### Findings Summary (Phase 2 Delta)

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-021](../findings/2026-12-31-sprint9-downloader-hardening.md) | `urllib.request` redirect/downgrade, wall-clock deadline, gzip-bomb, and attempt-race hardening | Medium | Fixed | Switch |
| [SEC-025](../findings/2026-12-31-sprint9-downloader-http-exception-state.md) | Uncaught `http.client.HTTPException` in `_run()` can strand `status="downloading"` (plus `cache_path` & proxy notes) | Low | Open | Neo |

`SEC-020` (Medium, Open — Neo Phase 3 `Path`+`offline=True`+`language="en"` + `SEC-007`), `SEC-022` (Medium, Open — Phase 3/4), `SEC-023` (Low, Open — Phase 3/4 slice), and `SEC-024` (Low, Open — `av` non-import check in Phase 5a) remain tracked as stated above.

SAST: Python: bandit 0 findings (via S9-2.1 lint; security-scan-sast target GAP, no --ignore-nosec); ruff S310 noqa at local_models.py:450 justified; Secrets: gitleaks history PASS (419 commits, 0 leaks — uncommitted diff manual-read only, no --ignore-gitleaks-allow); SCA: GAP (no lockfile / pip-audit, SEC-007)

security gate (phase 1): No blocking findings

Severity: Medium | Verdict: No blocking findings | Owner: Morpheus

---

## 2026-12-31 — Phase 4 Security Review (`S9-4.2`, `phase-3-tinyasr-runtime` diff)

- **Verdict:** No blocking findings (`security gate (phase 3): No blocking findings`)
- **Date / reviewer:** 2026-12-31 / Switch
- **Target and version:** Uncommitted `phase-3-tinyasr-runtime` diff (`sayso/tiny_asr_stream.py`, `sayso/cleanup_mode.py`, `sayso/controller.py`, `sayso/dictation.py`, `sayso/local_models.py`, `sayso/notification_text.py`, `sayso/runtime.py`, `sayso/stt_stream.py`, `sayso/transcript.py`, `tests/test_notifications.py`), plus `docs/sprints/UAT_PLAN_SPRINT9.md` (Phase 3 slice)
- **Assurance level:** L2 standard — runtime native model load boundary, draft/password privacy, notification sanitization, shutdown concurrency, and `SEC-025` fix
- **Findings:** `SEC-023` **Fixed**; `SEC-025` **Fixed**; `SEC-020` code controls verified (residual `SEC-007` lockfile policy only); `SEC-022` Phase 3 runtime/TOCTOU verified (Phase 5 UI/QML/TUI slice remains Open); `SEC-024` updated with empirical `import tinyasr` → `av` eager-load fact
- **Related work:** `S9-3.1`, `S9-3.2`, `S9-4.1`, `S9-4.2`, `ADR-0027`, `ADR-0029`, `SEC-020`, `SEC-022`..`SEC-025`

### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Run `S9-4.3` code review of `phase-3-tinyasr-runtime` (note Trin's report-only Radon C items: `Dictation._activated C(12)`, `controller.state_view C(11)`, `CleanupMode.finish C(11)`) | Next gate |
| Neo | In Phase 5 (`phase-5-ui-tui-settings`), close remaining `SEC-022` UI items: gate `PresentationState.draft` on `private` and include in `content`, explicitly set `textFormat: Text.PlainText` on new `outputDraft` / `dictationCard` / `Settings.qml` model-status & error `Label`s, and render `draft`/`error` via `rich.text.Text` (no Rich markup f-strings) in `tui/render.py` | Phase 5 (before Phase 5a / final review) |
| Switch | Verify Phase 5 UI/TUI slice closing `SEC-022` (plus final `bobp make security-scan`) | Phase 5 / Phase 6 gate |

### Manual Inspection & Area Verification

- **`SEC-025` closure (`sayso/local_models.py:426`):** `_run()` now catches `(OSError, ValueError, http.client.HTTPException)` and logs `type(error).__name__` only before calling `self._fail(generation, DOWNLOAD_FAILED)`; temp file cleanup stays in `finally`. Verified with Neo/Trin `test_incomplete_read_sets_error_and_cleans_temp`. **Fixed.**
- **`SEC-020` (`sayso/tiny_asr_stream.py:83-88,328`):** `_open_model()` passes explicit `Path(model_path), vad=Path(vad_path), offline=True` and `_open_stream()` passes single `language="en"` (zero `tinylid`, zero `~/.cache/tinyasr` access, zero outbound network). Code mitigations complete; only pre-existing `SEC-007` lockfile policy stays open.
- **`SEC-022` Phase 3 slice (`cleanup_mode.py`, `dictation.py`, `transcript.py`, `tiny_asr_stream.py`):**
  - `CleanupMode.drain()` (`cleanup_mode.py:256-291`) uses `break` on `queue.Empty` and runs `_sync_draft(session)` outside the `words` loop, suppressing via `_suppress(session)` when `_is_private(session)` and `draft or self.transcript.draft` is non-empty (no repeat beep when already quiet/private).
  - `Session.set_draft()` (`cleanup_mode.py:89-94`) is lock-guarded and returns immediately when `self.closed`. In `finish()` and `shutdown()`, setting `session.closed = True` before calling lock-guarded `session.clear_draft()` prevents any post-close draft resurrection (linearizable under `_draft_lock`).
  - `Transcript.draft` is isolated from `Transcript.text` and cleared in `replace()` (even when empty) and `clear()`.
  - `Dictation._sync_cleanup()` (`dictation.py:150-154`) sets `failed = bool(stream.last_error) and getattr(stream, "words_confirmed", False) is not True`; `CleanupMode._skip_reason()` still enforces `overflow` and `_is_private(session)` when `failed=False`. `Dictation._stream_error()` substitutes `LIMIT_REACHED_PRIVATE` when `limit_reached` and `presentation_private` are true.
  - `LocalAsrEngine.ensure_loaded()` (`tiny_asr_stream.py:173-224`) checks `(st_dev, st_ino, st_size, st_mtime_ns)` via `local_models.validate_file()` (`lstat` + `S_ISREG` + `st_nlink == 1` + POSIX UID/mode + `O_NOFOLLOW` + `samestat`), re-verifies SHA-256 on first load or any swap (incl. same-size/same-mtime inode swap), calls `mark_invalid(MODEL_INVALID)`, and never invokes `_open_model()` on invalid cache.
  - `_emit_events()` clears draft (`_emit_partial("")`) before delivering finalized `Commit` text.
  - Remaining for Phase 5: `AppPresentation._project()` draft privacy gating, QML `Text.PlainText`, and `tui/render.py` `rich.text.Text`.
- **`SEC-023` (`notification_text.py`, `tiny_asr_stream.py`, `runtime.py`):**
  - `_ENGINE_READ_ERROR` (`notification_text.py:16-18,66-67`): `re.compile(r"^Speech engine setting cannot be read \([A-Za-z_][A-Za-z0-9_]*\)\.$")` called with `.fullmatch(message)` — strictly linear `O(n)` (no nested/adjacent quantifiers), returns static `_ENGINE_UNREADABLE` with zero echo. Python's `re.fullmatch()` requires end-of-string match even with `$` (trailing `\n` returns `None`, already verified in `tests/test_notifications.py:61`). All 8 Local/16 kHz strings and 3 static `speech_engine` errors map verbatim/`_KNOWN` with zero `"speech server"` fallthrough.
  - `tiny_asr_stream.py`: all error/debug logs emit `type(error).__name__` only; `_safe_mic_error()` allowlists 4 exact static strings; `MAX_DRAFT_CHARS = 4000`; `_sanitize_text()` strips C0 (`< 0x20` except `\n`/`\t`) and DEL (`0x7F`); `LocalAsrEngine.close()` never holds `_lock` during hashing/load/inference and discards late-loaded models if `_closed` flipped.
  - `runtime.py`: corrupt `speech-engine` surfaces `ValueError` via `setup_problem()` and `logger.warning(str(error))` (safe static/`type(error).__name__` text only) with zero fallback dictation. (`current_engine()` returning `LOCAL` for display while `setup_problem()` blocks start is safe.)
- **`SEC-024` empirical correction (Python import check):** `sayso.tiny_asr_stream` does **not** import `tinyasr`, `tinyasr._audio`, or `av` at module import time (`av loaded: False`, `_audio loaded: False`). However, once Local dictation invokes `_open_model()`, `import tinyasr` **eagerly imports both `tinyasr._audio` and `av`** (`av: True`, `_audio: True`), mapping FFmpeg shared libs into the SaySo process even though `Model.transcribe()` is never called. No audio/files are passed to `av`; severity remains **Low** (unreachable call path, not in SaySo wheel), documented accurately in `SEC-024`.
- **Untouched OS edge modules:** `git status --short sayso/linux/ sayso/win/ sayso/system/win_hotkey.py` returned empty.

### Tool Results & Coverage

- **`bobp make security-scan` (`build/build.out`, exit 0):** `gitleaks detect --source .` scanned `419` commits (`~74.05 MB`) in `2.99s`, `0` leaks found. Uncommitted Phase 3 files reviewed manually (not scanned by `gitleaks detect`).
- **Bandit / lint (reused from Trin `S9-4.1`, 16:05:09, no source edits since):** `bobp make lint` exit 0 — `ruff check`, `ruff format --check` (`197` files), `vulture`, `bandit` (`0` findings), `pylint` duplicate-code (`10.00/10`).
- **QA evidence (reused from Trin `S9-4.1`):** `14/14` scenarios PASS (`UAT-S9-P3-01`..`14`), `tests/test_notifications.py` `9 passed in 0.10s`.
- **Not covered / limitations:** Phase 5 UI/QML/TUI slice not yet written; `gitleaks detect` skips uncommitted working tree and lacks `--ignore-gitleaks-allow`; no `security-scan-sast` target (Bandit via `make lint` without `--ignore-nosec`); no lockfile / `pip-audit` (`SEC-007`); Windows `win_amd64` unverified; `SEC-014` remains open on Windows when UIA cannot positively identify a password box.

### Findings Summary (Phase 4 Delta)

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-023](../findings/2026-12-31-sprint9-cache-path-and-error-hygiene.md) | `cache_dir` traversal/symlink-root, `speech-engine` allowlist, static errors/logs, draft cap/C0 strip, non-deadlocking `close()` | Low | Fixed | Switch |
| [SEC-025](../findings/2026-12-31-sprint9-downloader-http-exception-state.md) | Uncaught `http.client.HTTPException` in `local_models._run()` | Low | Fixed | Switch |
| [SEC-024](../findings/2026-12-31-sprint9-av-transitive-footprint.md) | Transitive `av==19.1.0` (~112 MB FFmpeg/`libx264`/`libx265`; eagerly imported by `import tinyasr`, unused by SaySo) | Low | Open | Tank |

`SEC-020` (Medium, Open — code controls verified; residual `SEC-007` lockfile policy only) and `SEC-022` (Medium, Open — Phase 3 runtime/TOCTOU verified; Phase 5 UI/QML/TUI items remain) stay tracked for Phase 5.

SAST: Python: bandit 0 findings (via S9-4.1 lint; security-scan-sast target GAP, no --ignore-nosec); Secrets: gitleaks history PASS (419 commits, 0 leaks — uncommitted diff manual-read only, no --ignore-gitleaks-allow); SCA: GAP (no lockfile / pip-audit, SEC-007)

security gate (phase 3): No blocking findings

Severity: Medium | Verdict: No blocking findings | Owner: Morpheus

---

## 2026-12-31 — Phase 6 Security Review (`S9-6.2`, `phase-5-ui-tui-settings` diff)

- **Verdict:** No blocking findings (`security gate (phase 5): No blocking findings`)
- **Date / reviewer:** 2026-12-31 / Switch
- **Target and version:** Uncommitted `phase-5-ui-tui-settings` diff (`sayso/presentation.py`, `sayso/settings.py`, `sayso/ui/app.py`, `sayso/ui/presentation.py`, `sayso/ui/settings_editor.py`, `sayso/ui/qml/Main.qml`, `sayso/ui/qml/Settings.qml`, `sayso/tui/app.py`, `sayso/tui/render.py`)
- **Assurance level:** L2 standard — privacy projection of live drafts, plain-text/Rich markup boundaries, Settings credential isolation, explicit download trigger enforcement
- **Findings:** `SEC-022` **Fixed** (final UI/QML/TUI slice verified). All Sprint 9 code-level findings (`SEC-021`, `SEC-022`, `SEC-023`, `SEC-025`) are now **Fixed**. Remaining open items are non-blocking policy/awareness/carried gaps: `SEC-020` (code controls complete; residual `SEC-007` lockfile policy only), `SEC-024` (Low, `av==19.1.0` transitive footprint), `SEC-007`, `SEC-008`, `SEC-011` (accepted through 2027-03-09, untouched), and `SEC-014` (Windows UIA password silence extending to `draft` on Windows).
- **Related work:** `S9-5.1`, `S9-5.2`, `S9-6.1`, `S9-6.2`, `SEC-022`, `STORY-SAYSO-36` AC1, `STORY-SAYSO-37` AC4, `STORY-SAYSO-39` AC5

### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Run `S9-6.3` code review of `phase-5-ui-tui-settings` (note Trin's `modelStatusText` duplication note in `Main.qml`/`Settings.qml` and light `dictation._error` coupling in `presentation.py:241`) | Next gate |
| Tank | Sprint-close `*devops sdlc-check` (incl. stale `sayso-0.8.0.dist-info`, `SEC-024` bundling note, and pre-existing gitleaks/SAST/`pip-audit` gaps) | Sprint 9 closeout |
| User | Optional owner-run Windows `win_amd64` / Python 3.14 verification and decision on `SEC-007` lockfile / `SEC-024` core-vs-extra preference | Before release / future sprint |

### Manual Inspection & Area Verification

- **`SEC-022` UI/QML/TUI slice (`presentation.py`, `Main.qml`, `Settings.qml`, `tui/render.py`):**
  - `AppPresentation._project()` (`sayso/presentation.py:251-278`): sets `private = self._closed or cleanup.presentation_private is True`, gates `raw_draft = "" if private else getattr(cleanup.transcript, "draft", "")`, enforces `isinstance(raw_draft, str)`, includes `draft` (and `local_model`) in `content`, and emits `PresentationState.draft`.
  - `CopyIntent` draft exclusion: `copyOutput` in `Main.qml` stays gated on `window.view.transcript.length > 0`, and `copy_recovery()` / `copy_result()` never read `draft`.
  - Explicit `textFormat: Text.PlainText` verified on **every** new QML `Label`: `Main.qml` (`localModelStatus`, `outputDraft`) and `Settings.qml` (`engineHeading`, `engineNote`, `settingsModelStatus`, `cleanupModelsHeading`), alongside pre-existing `statusMessage` and `settingsStatus`.
  - `sayso/tui/render.py`: `output_text()` uses `Text(state.transcript)` + `text.append(state.draft, style="italic grey70")`; `_append_local_model_status()` uses `text.append(...)` only (no Rich markup parsing, no `Text.from_markup`).
  - **Closed: `SEC-022` Fixed.**
- **Settings & legacy API key isolation (`settings.py`, `settings_editor.py`, `Settings.qml`):**
  - `SettingsDraft` tracks `engine` separately from `server`, suppresses `_server_warning` when `engine != "remote"`, locks `"engine"` with `ValueError` on unreadable/corrupt `speech-engine` (blocking edits and leaving files untouched), and writes `speech-engine` only when changed (preserving `stt.env` and legacy `~/.config/pi-patch/stt.env` verbatim without copying the legacy key).
  - `SettingsEditor.setEngine()` validates `value in speech_engine.ENGINES` without mutating `draft.server`; `Settings.qml` hides `remoteServerSection` without clearing draft values, keeps `reveal.checked = false` on open, and discards unsaved edits on close without aborting an active download.
- **Zero auto-download triggers:** `downloadModels()` / `download_models()` are wired exclusively to `downloadModelsButton.onClicked` (`Main.qml`), `settingsDownloadModels.onClicked` (`Settings.qml`), and `action_local_models` (`d` key in `tui/app.py`, gated to `engine == "local"` and `status in ("uncached", "error")`, hidden by `check_action` when Remote or ready). `_local_model_state()` reads `models.snapshot()` only (zero hashing/network).
- **Non-blocking note for Morpheus (`S9-6.3`):** `_sync_model_recovery()` (`presentation.py:241-247`) reaches into `dictation._error` solely to clear stale `MISSING_OR_DAMAGED` once `models.snapshot().status == "ready"` (never clears limit, privacy, or Remote errors).
- **Untouched OS edge modules:** `git status --short sayso/linux/ sayso/win/ sayso/system/win_hotkey.py` returned empty.

### Tool Results & Coverage

- **`bobp make security-scan` (`build/build.out`, exit 0):** `gitleaks detect --source .` scanned `419` commits (`~74.05 MB`) in `3.1s`, `0` leaks found. Uncommitted Phase 5 files reviewed manually (not scanned by `gitleaks detect`).
- **Bandit / lint (reused from Neo `S9-5.2`, 16:13:48; zero source edits in `S9-6.1`):** `bobp make lint` exit 0 (`10.00/10`, Bandit `0` findings).
- **QA evidence (reused from Trin `S9-6.1`, 16:15:04):** `12/12` scenarios PASS (`UAT-S9-P5-01`..`12`), `123 passed, 1098 deselected in 11.89s` offscreen Qt/TUI (plus Neo's 11 geometry tests).
- **Not covered / limitations:** `gitleaks detect` skips uncommitted working tree and lacks `--ignore-gitleaks-allow`; no `security-scan-sast` target (Bandit via `make lint` without `--ignore-nosec`); no lockfile / `pip-audit` (`SEC-007`); Windows `win_amd64` / Python 3.14 and live desktop mic/IBus remain unverified (`SEC-014` still open on Windows).

### Findings Summary (Phase 6 Delta)

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-022](../findings/2026-12-31-sprint9-draft-privacy-toctou-markup.md) | Draft/private drain edge case, QML `AutoText` markup default, and cache-load TOCTOU fingerprint | Medium | Fixed | Switch |

**Sprint 9 Roll-up:** `SEC-021`, `SEC-022`, `SEC-023`, `SEC-025` **Fixed**; `SEC-020` Open (code controls verified; residual `SEC-007` lockfile policy only); `SEC-024` Open (Low, `av==19.1.0` transitive footprint). Carried pre-existing: `SEC-007`, `SEC-008`, `SEC-011` (expires 2027-03-09, untouched), `SEC-014`.

SAST: Python: bandit 0 findings (via S9-5.2 lint, no source edits in S9-6.1; security-scan-sast target GAP, no --ignore-nosec); Secrets: gitleaks history PASS (419 commits, 0 leaks — uncommitted diff manual-read only, no --ignore-gitleaks-allow); SCA: GAP (no lockfile / pip-audit, SEC-007)

security gate (phase 5): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Morpheus

---

## 2026-12-31 — Post-Sprint 9 Fix Security Review (`FIX-S9-1`, `FIX-S9-2`)

- **Verdict:** No blocking findings (`security gate (FIX-S9-1/2): No blocking findings`)
- **Date / reviewer:** 2026-12-31 / Switch
- **Target and version:** Uncommitted surgical diff across `sayso/system/paths.py`, `sayso/local_models.py`, `sayso/notification_text.py`, `sayso/ui/qml/Main.qml`, and `sayso/tui/render.py`
- **Assurance level:** L2 standard — POSIX cache directory mode mask, static cache-error notification, plain-text UI/TUI engine indicator
- **Findings:** No new findings; `SEC-023` remains Fixed (boundary preserved)
- **Related work:** `FIX-S9-1`, `FIX-S9-2`, `SEC-023`

### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Run `*lead review FIX-S9-1 FIX-S9-2` | Next gate |

### Manual Inspection

- **`FIX-S9-1` (`sayso/system/paths.py:42-93,133-143`):** `app_dir` (`~/.cache/sayso`, created `0o755` by Qt for `qmlcache`/shader caches) now checks `mode_mask=0o022` — still enforcing absolute resolved path (no symlink), `S_ISDIR`, owner UID, and zero group/world write bits, with zero `chmod`. `leaf_dir` (`tinyasr`) and `private_directory()` (runtime dir & comparison history parent) remain strict `mode_mask=0o077` (`0o700`); `_history_file()` stays strict `0o600`. `check_private_file()` extracts the existing `S_ISREG` / `st_nlink == 1` / no-reparse `0x400` / UID / no-`0o022` check cleanly with identical semantics. Integrity of `tinyasr/` and confidentiality of model/temp files inside `tinyasr/` remain intact.
- **`FIX-S9-1` (`sayso/local_models.py:65-67,329-349,414-420`, `sayso/notification_text.py:7,50`):** `CACHE_UNUSABLE` is a static constant registered verbatim in `notification_text._KNOWN` (zero path/exception text, no `"speech server"` fallthrough); `_run()` reports `CACHE_UNUSABLE` on `_resolve_cache(create=True)` failure and logs `type(error).__name__` only; `_probe_cache()` deduplicates warnings per error class under `self._lock` (via `snapshot()`/`cancel()` callers; single-threaded in `__init__`).
- **`FIX-S9-2` (`sayso/ui/qml/Main.qml`, `sayso/tui/render.py`):** `speechEngineStatus` sets explicit `textFormat: Text.PlainText` bound to static `engine_label`; `tui/render.py` uses `Text.append()` (no Rich markup parsing).
- **Untouched OS edge modules:** `git status --short sayso/linux/ sayso/win/ sayso/system/win_hotkey.py` returned empty.

### Tool Results & Coverage

- **`bobp make security-scan` (`build/build.out`, exit 0):** `gitleaks detect --source .` scanned `420` commits (`~75.08 MB`) in `3.02s`, `0` leaks found. Uncommitted diff reviewed manually (not scanned by `gitleaks detect`).
- **Bandit / lint (reused from Neo; zero source edits during Trin verification):** `bobp make lint` exit 0 (`10.00/10`, Bandit `0` findings).
- **QA evidence (reused from Trin):** `118 passed, 1 skipped` (incl. 11 geometry cases), host probe verified `0o755 ~/.cache/sayso` untouched / `tinyasr` not created.
- **Pre-existing gaps unchanged:** `gitleaks detect` skips uncommitted working tree and lacks `--ignore-gitleaks-allow`; no `security-scan-sast` target (Bandit via `make lint` without `--ignore-nosec`); no lockfile / `pip-audit` (`SEC-007`).

SAST: Python: bandit 0 findings (reused Neo lint 10.00/10; security-scan-sast target GAP, no --ignore-nosec); Secrets: gitleaks history PASS (420 commits, 0 leaks — uncommitted diff manual-read only, no --ignore-gitleaks-allow); SCA: GAP (no lockfile / pip-audit, SEC-007)

security gate (FIX-S9-1/2): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Morpheus

---

## 2026-12-31 — Post-Sprint 9 Security Review (`REF-S9-1`, `REF-S9-2`)

- **Verdict:** No blocking findings (`security gate (REF-S9-1): No blocking findings`; `security gate (REF-S9-2): No blocking findings`)
- **Date / reviewer:** 2026-12-31 / Switch
- **Target and version:** Uncommitted `REF-S9-1` & `REF-S9-2` diff (`sayso/speech_stream.py`, `sayso/stt_stream.py`, `sayso/tiny_asr_stream.py`, `sayso/win/host.py`, `sayso/win/text_entry.py`, `sayso/linux/ibus_engine.py`, `sayso/linux/field_replace.py`, `sayso/cleanup_mode.py`, `sayso/dictation.py`, `sayso/runtime.py`, `sayso/controller.py`, `sayso/presentation.py`, `docs/DECISIONS.md` amendments)
- **Assurance level:** L2 standard — Linux IBus preedit/focus/privacy boundary (`ibus_engine.py`, `field_replace.py`, `cleanup_mode.py`), shared speech-backend fail-loud config routing, Windows stream wrapper
- **Findings:** No blocking findings; 1 `Info` polish note (`dictation.py:107-108` brief pre-`sync()` `last_error` read) and 1 factual note (`win/host.py` never stripped control chars — `_sanitize_text()` lives in `tiny_asr_stream.py`)
- **Related work:** `REF-S9-1`, `REF-S9-2`, `SEC-001`, `SEC-004`, `SEC-011`, `SEC-012`, `SEC-022`, `ADR-0027`, `ADR-0029`

### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Run `*lead review REF-S9-1` and `*lead review REF-S9-2` (note Trin's Radon items and `speech_stream.py:3` docstring nit) | Next gate |
| Neo | Optional follow-up (non-blocking): route `Dictation.last_error` (`sayso/dictation.py:107-108`) through `self._stream_error(self._stream)` so private 5-min limit copy cannot flicker for one poll tick before `sync()` | Optional future cleanup |

### Manual Inspection & Invariant Verification

- **`SEC-001` (zero keystroke logging/storage):** Full read of `sayso/linux/ibus_engine.py` (lines 1–490) confirms `do_process_key_event` and `update_draft` never log or store key values, text, `original`, `draft`, or `landed`. Log calls record `reason` and boolean `mic_off` only (and `_finish_raw` skips logging when `reason == "interaction"`).
- **`SEC-004` / `SEC-012` / `SEC-022` (`ibus_engine.py`, `field_replace.py`, `cleanup_mode.py`):**
  - `_render_preedit`: `IBus.PreeditFocusMode.COMMIT` only when `token.original` is non-empty; `CLEAR` when draft-only; `_hide_preedit` when empty.
  - `_finish_raw`: sets `token.valid = False`, clears `token.draft = ""`, hides preedit, and commits `token.original` only when non-empty and `SaySoEngine.current is token.engine` (never commits `draft` or empty string).
  - `_native_finished`: always calls `SaySoEngine.memory.disturbed()`, appends `token.original + token.draft` to `token.landed` only in `COMMIT` mode (`token.preedit_active and token.original` — matching what the app actually committed), clears `token.draft = ""`, sets `token.abandoned = True` when `token.released and token.preedit_active`, and clears `valid`/`preedit_active`.
  - Mid-draft `do_set_content_type` (`_sensitive`): latches `token.sensitive = True`, disturbs `BoxMemory`, and calls `_finish_raw(token, "private_field")` — clearing `token.draft`, hiding preedit, and committing nothing when draft-only (if `token.original` is present, `_commit` sees `engine._sensitive` and disturbs `BoxMemory` instead of recording).
  - `commit_passage` (`not token.preview`): clears `token.draft`, hides draft preedit before `_type_words`, keeps `token.valid` for later sentences' drafts, and respects `token.abandoned` and `token.sensitive`.
  - `update_draft`: checks `valid`, `_active`, `token is self._passage`, non-`abandoned`, non-`sensitive`, and `engine is token.engine` (calling `_finish_raw` on sensitive/focus change); bounds to `MAX_PASSAGE_CHARS - len(token.original)`; dedups identical drafts.
  - `discard_passage` clears `token.draft = ""`. `replace_passage` (`ibus_engine.py:419-431`) and `FieldReplacer._preview` (`field_replace.py:75-81`) both reject `not token.preview` and non-empty `token.draft`.
  - Post-release key press in `do_process_key_event`: marks `token.abandoned = True` and calls `_finish_raw(token, "interaction")`; late `commit_passage`/`update_draft` are dropped.
  - `CleanupMode`: calls optional `update_draft` on `_sync_draft`, `_suppress`, and `finish` (and `invalidate_passage` in `shutdown()`); linearizable `closed = True` + `clear_draft()` preserved.
  - `WinTextEntry.update_draft` is an explicit documented no-op.
- **`SEC-011` repo-wide grep:** `forward_key_event(` appears **only** in `sayso/linux/field_replace.py:104-105`; `delete_surrounding_text(` has **0** matches across `sayso/`.
- **`REF-S9-1` (`SpeechStream`, `SpeechBackend`, `SpeechChoice`, `dictation.py`, `runtime.py`, `controller.py`, `presentation.py`):**
  - `sayso/speech_stream.py` is pure stdlib + `speech_engine` (zero `gi`/`PySide6`/`ctypes`/`os.name`/`sys.platform`). Note: line 3 docstring cites `sayso.audio_level`, which is not imported.
  - Fail-loud corrupt `speech-engine` handling: `SpeechChoice.setup_problem()` returns `str(error)` (static/`type(error).__name__` only from `speech_engine.py`), `setup_notice()` and `recovered_error()` return `None`, `log_startup()` logs warning without fallback, and `open_stream()` raises `ValueError` (zero silent Local↔Remote fallback).
  - `TinyAsrStream.error_for(private=True)` returns `LIMIT_REACHED_PRIVATE` when `limit_reached` and `last_error` are set; `Dictation._stream_error()` gates on `isinstance(stream, SpeechStream)` and `presentation_private is True`. **Info note (pre-existing from Phase 3):** `Dictation.last_error` (`sayso/dictation.py:107-108`) reads `self._stream.last_error` directly before `sync()` runs `_stream_error()` (no spoken text leaked; brief 1-tick wording window).
  - `sayso/win/host.py::filter_streams`: preserves `Word(word)` wrapping (including `on_text=None` fallback to default) and forwards `on_partial` only when non-None. Factual note: control-char stripping never lived in `win/host.py`; it remains intact in `sayso/tiny_asr_stream.py::_sanitize_text()` (C0 except `\n`/`\t` and DEL `0x7F`).
  - `sayso/runtime.py`: `SpeechChoice.close()` closes all backends even if the first raises; `LocalTinyAsrBackend.close()` cancels downloads before closing ASR engine.

### Tool Results & Coverage

- **`bobp make security-scan` (`build/build.out`, exit 0):** `gitleaks detect --source .` scanned `421` commits (`~76.15 MB`) in `3.25s`, `0` leaks found. Uncommitted diff reviewed manually (not scanned by `gitleaks detect`).
- **Bandit / lint (reused from Trin, 23:53:32; no source edits since):** `bobp make lint` exit 0 (`10.00/10`, `198` files formatted, Bandit `0` findings).
- **QA evidence (reused from Trin):** 20 targeted test modules `439 passed, 1 skipped` (`27.84s`).
- **Not covered / limitations:** Live Linux IBus preedit behavior in target apps and Windows native runtime remain pending owner check; `gitleaks detect` skips uncommitted files and lacks `--ignore-gitleaks-allow`; no `security-scan-sast` target (Bandit via `make lint` without `--ignore-nosec`); no lockfile / `pip-audit` (`SEC-007`).

SAST: Python: bandit 0 findings (reused Trin lint 10.00/10; security-scan-sast target GAP, no --ignore-nosec); Secrets: gitleaks history PASS (421 commits, 0 leaks — uncommitted diff manual-read only, no --ignore-gitleaks-allow); SCA: GAP (no lockfile / pip-audit, SEC-007)

security gate (REF-S9-1): No blocking findings
security gate (REF-S9-2): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Morpheus
