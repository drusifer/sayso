# Phase 3: Warm Local TinyASR Engine, Runtime Wiring & Draft Privacy Seam

**Goal**: Add `LocalAsrEngine` + `TinyAsrStream`, wire dynamic engine selection into `Runtime`/`Dictation`/`Controller`, isolate pending `Transcript.draft` with full password/private suppression (`SEC-022`), and register exact `_KNOWN` Local TinyASR notifications (`SEC-023`).

## Acceptance criteria

- `LocalAsrEngine` reuses one warm `tinyasr.Model(..., offline=True)` (or Phase 0 verified explicit paths) across dictations, validates `(st_dev, st_ino, st_size, st_mtime_ns)` plus `lstat` (`S_ISREG`, `st_nlink == 1`, no symlink/reparse point, POSIX owner UID, no `0o022` write bits) and `O_NOFOLLOW` SHA-256 read before native load (`SEC-022`), and `close()` never deadlocks on a slow load/inference (`SEC-023`) (`STORY-SAYSO-35` AC1–AC2, `STORY-SAYSO-36` AC6–AC7, `ADR-0027`, `ADR-0028`).
- `TinyAsrStream` matches `StreamingSTT`, isolates `tinyasr==0.3.0` fields in `_format_partial`/`_format_commit`/`_open_model()`, caps draft length and strips C0 controls except `\n`/`\t` (`SEC-023`), discards audio cleanly if Hold is released while loading, emits `on_partial` before `on_text` on `Commit`, and on `StreamLimitError` closes mic, flushes remaining words, sets `words_confirmed=True` & `limit_reached=True`, plays `FAILED` cue, and leaves Hold stopped (`STORY-SAYSO-38` AC1–AC6).
- `CleanupMode.drain()` checks `_is_private(session)` and syncs draft outside/after the `words` queue loop; `Session.set_draft()` is a no-op after `session.closed`; draft clears on `_suppress()`, `finish()`, `shutdown()`, `Transcript.replace()`, and `Transcript.clear()`; `words_confirmed` never bypasses `overflow` or `_is_private` (`SEC-022`, `STORY-SAYSO-39` AC1–AC4, `ADR-0029`).
- Every new user-facing error/notice string has an exact `_KNOWN` entry in `notification_text.py` (no `"speech server"` fallthrough, no `str(exc)`/paths/draft/audio in logs or notifications; 5-minute limit wording says `"Any spoken words were kept"` or omits when private) (`SEC-023`, `STORY-SAYSO-35` AC5).
- Remote Kyutai, `Cleanup`, `prompt`, `fix`, and OS text-entry/hotkey modules remain unchanged.

## Constraints

- Zero live network, microphone, or LLM calls in tests; use fake `tinyasr` modules and synthetic 16 kHz audio only.
- Do not send pending `Partial` drafts to `text_entry.commit_passage`, `BoxMemory`, `Copy`, or Cleanup LLMs.

## Dependencies

- `phase-1-core-seam` and `phase-2-core-seam-gates` (`S9-2.1`–`S9-2.3`) passed; verified `tinyasr==0.3.0` API in `agents/tank/sprint9_phase0.md`.
