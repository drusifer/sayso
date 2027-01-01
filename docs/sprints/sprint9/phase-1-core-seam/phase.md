# Phase 1: Core Engine Config, Paths, Audio & Hardened Downloader

**Goal**: Deliver the foundational non-UI Sprint 9 seams: `speech_engine.py`, `cache_dir(name)`, parameterized 16 kHz/24 kHz audio capture, `stt_stream.engine_kind`, and the hardened explicit HTTPS model downloader (`local_models.py`).

## Acceptance criteria

- `speech_engine.py` reads/writes `config_dir() / "speech-engine"` with strict `"local"`/`"remote"` allowlist, fresh-vs-existing `stt.env`/legacy detection via `os.path.isfile()`, fail-loud `ValueError` on corrupt/unreadable values, and zero mutation of `stt.env` or legacy `~/.config/pi-patch/stt.env` (`STORY-SAYSO-37` AC2/AC4/AC5/AC7, `ADR-0027`, `SEC-023`).
- `cache_dir(name)` validates a single basename, handles symlinked system `HOME` prefixes (e.g., `/home -> /var/home`) without weakening leaf `0o700`/owner/non-symlink checks, and never `chmod`s a foreign or symlinked directory (`SEC-023`).
- `AudioService.open_capture(sample_rate=24000)` / `pcm_format` / `AudioCapture` support 16 kHz mono PCM16 and default 24 kHz, reporting `"No microphone supporting 16 kHz mono PCM16 is available."` on unsupported format (`STORY-SAYSO-35` AC4, `ADR-0027`).
- `local_models.py` downloads only pinned `en-ru-uk.tzf.gz` and `silero_vad.onnx.gz` (never `tinylid`) using Phase 0 verified upstream hashes/format on explicit `start_download()`, enforcing `SEC-021` (HTTPS-only opener, strict redirect/host refusal, default TLS, `Content-Length` + streaming byte cap + wall-clock deadline, bounded chunked gzip decompression if needed, lock+generation worker serialization, unique `mkstemp(prefix=".sayso-dl-", dir=cache)` `0o600`, atomic `os.replace`, clean cancel/quit without hanging or clobbering valid cache) and `SEC-023` (static error strings; no `str(exc)`/paths/URLs in logs) (`STORY-SAYSO-36` AC1–AC7, `ADR-0028`).

## Constraints

- Zero live network calls in tests; use fake HTTP transports and temp directories only.
- Do not modify `text_file.py` in a way that breaks dotfile symlinks (`SEC-023`).
- Do not claim `O_NOFOLLOW` on `speech-engine` reads since `text_file.py` follows symlinks (`SEC-023`).
- Leave OS text-entry/hotkey modules untouched.

## Dependencies

- `phase-0-sdlc` (`S9-0.1`, `S9-0.2`) completed with verified upstream SHA-256 digests, byte caps, and `.gz` vs decompressed format in `agents/tank/sprint9_phase0.md`.
