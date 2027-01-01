# SEC-023: `cache_dir` traversal/symlink-root handling, `speech-engine` symlink note, error/log sanitization, and DoS caps

- **Severity:** Low — Defensive boundary checks on `cache_dir(name)`, `speech-engine`, error/log strings, draft length, control characters, and `LocalAsrEngine.close()` prevent path traversal, false symlink rejection on ostree Linux (`/home -> /var/home`), raw exception/path leakage, UI freezes, and shutdown deadlocks.
- **Status:** Fixed
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-31 / Switch
- **Affected:** `sayso/system/paths.py:25-38`, `sayso/text_file.py:13,27`, `sayso/dictation.py:167`, `sayso/notification_text.py:44-55`, `sayso/runtime.py:72`, future `sayso/speech_engine.py`, `sayso/local_models.py`, `sayso/tiny_asr_stream.py`, `sayso/tui/render.py`
- **Class / reference:** CWE-22 (Path Traversal), CWE-59 (Improper Link Resolution), CWE-209 (Error Message Information Exposure), CWE-532 (Insertion of Sensitive Information into Log File), CWE-400 (Uncontrolled Resource Consumption)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Neo | ~~All Phase 1 (`cache_dir`, `speech_engine.py`, `local_models.py` static errors) and Phase 3 (`create_runtime()` corrupt `speech-engine`, `_KNOWN` + `_ENGINE_READ_ERROR.fullmatch()`, `tiny_asr_stream.py` static errors/caps/C0 strip/non-deadlocking `close()`) items~~ **Verified in `S9-2.2` and `S9-4.2`.** | Fixed |
| Trin | ~~Add unit tests for `cache_dir("../x")`, corrupted/unreadable `speech-engine`, exact `_KNOWN` notification mapping (plus near-miss/trailing-`\n`), oversized/control-char `Partial`, and `close()` during simulated slow model load~~ **Done in `S9-2.1` and `S9-4.1`.** | Fixed |
| Switch | ~~Verify in Phase 5a diff review~~ **Verified in `S9-4.2` (`agents/switch/reviews/sprint9.md`).** | Fixed |

## Evidence

- **Reproduce / detect:**
  - `sayso/system/paths.py:30-38`: `private_directory()` requires `path.resolve() == path`, which rejects symlinked `/home -> /var/home` roots (this host's workspace is `/var/home/drusifer/Projects/sayso`).
  - `sayso/text_file.py:13,27`: `read_limited` uses plain `open()` (no `O_NOFOLLOW | O_NONBLOCK`) and `write_private` calls `os.path.realpath(...)` intentionally for dotfile symlinks.
  - `sayso/dictation.py:167` logs `error` verbatim; `sayso/notification_text.py:44-55` falls back to keyword matching / generic `"speech server"` if a message misses `_KNOWN`.
- **Observed:** Reusing existing helpers verbatim without these checks risks false cache rejections on ostree Linux, accidental raw `URLError`/`OSError` text in logs/notifications, or UI stalls/deadlocks on abnormal model output or shutdown.
- **Confidence:** High — directly observed in current source files.

## Impact and Reachability

Low likelihood / bounded impact (single-user desktop app). Prevents accidental local-path/exception disclosure, broken UX on ostree Linux, and shutdown hangs.

## Recommendation

- **Fix:** Implement the four small boundary guards listed in Next Action (reusing `config_file`'s basename rule and `notification_text._KNOWN`).
- **Verify:** Trin unit tests above plus Phase 5a review.
- **Alternatives rejected:** Rewriting `text_file.py` to break intentional dotfile-symlink support in `rules_file.py` / `names.py`.

## Risk Acceptance

Not accepted.
