# SEC-022: Draft/private drain edge case, QML `AutoText` markup default, and cache-load TOCTOU fingerprint

- **Severity:** Medium — Missing draft/privacy sync on empty `words` queue leaves pending speech visible in password fields until a pause; Qt Quick `Label` defaults to `Text.AutoText` (HTML/RichText); `(size, mtime_ns)` alone misses same-size/same-mtime file swaps before native `.onnx` loading.
- **Status:** Fixed
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-31 / Switch
- **Affected:** `sayso/cleanup_mode.py:231-249`, `sayso/presentation.py:162-168`, `sayso/ui/qml/Main.qml`, `sayso/ui/qml/Settings.qml`, `sayso/tui/render.py`, future `sayso/tiny_asr_stream.py` & `sayso/local_models.py`
- **Class / reference:** CWE-359 (Exposure of Private Personal Information), CWE-367 (TOCTOU Race Condition), CWE-79 (Improper Neutralization of Input / markup interpretation)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Neo | ~~(1) `CleanupMode.drain()` draft/private sync outside `words` loop, `Session.set_draft()` closed guard, clear on `_suppress()`/`finish()`/`shutdown()`/`replace()`/`clear()`; (2) `AppPresentation._project()` gates `draft` on `private` and includes `draft` in `content`; (3) explicit `textFormat: Text.PlainText` on new `outputDraft`, `dictationCard`, and `Settings.qml` model-status/error `Label`s, and `rich.text.Text` in `tui/render.py`; (4) `LocalAsrEngine.ensure_loaded()` `(st_dev, st_ino, st_size, st_mtime_ns)` + `lstat`/`O_NOFOLLOW` + SHA-256 before `tinyasr.Model(...)`~~ **Verified in `S9-4.2` and `S9-6.2`.** | Fixed |
| Trin | ~~Mid-phrase password focus with empty `words` queue, late `set_draft`, same-size/mtime swap, `private=True` blanks `PresentationState.draft`, HTML/Rich-markup dictated strings stay literal plain text~~ **Verified in `S9-4.1` and `S9-6.1`.** | Fixed |
| Switch | ~~Verify Phase 5 UI/TUI slice in final review~~ **Verified in `S9-6.2` (`agents/switch/reviews/sprint9.md`).** | Fixed |

## Evidence

- **Reproduce / detect:**
  - `sayso/cleanup_mode.py:231-249`: `drain()` returns immediately on `queue.Empty` before any post-loop code would run.
  - `sayso/presentation.py:162-168`: `_project()` gates `transcript.text` on `private` and builds `content = (cleanup.presentation_key, private, text, projection)`.
  - `sayso/ui/qml/Main.qml:111,428` and `Settings.qml:150` explicitly set `PlainText`, whereas other `Label` elements omit `textFormat` (defaulting to `Text.AutoText`).
  - `docs/sprints/ARCH_SPRINT9.md` §4 Flow B step 4 specifies `(size, mtime_ns)` for warm-model reuse check.
- **Observed:** Structural seams exist in current code and design where naive additions would leave drafts exposed in private fields, allow HTML/RichText interpretation of dictated strings, or miss same-size/mtime swaps before native `.onnx` parsing.
- **Confidence:** High — confirmed directly in current source files and `ARCH_SPRINT9.md`.

## Impact and Reachability

Runtime scope during Local TinyASR dictation. Exposure of pending speech in a password box violates `STORY-SAYSO-38` AC2 and `STORY-SAYSO-39` AC4; `AutoText` lets dictated markup render as HTML (e.g., layout abuse or unintended image tags if Qt attempts loading); tampered `.onnx` parsed in native code creates a memory-safety risk (note: Windows ACLs remain host-managed, and `SEC-014` remains open on Windows when UIA cannot positively identify a password box).

## Recommendation

- **Fix:** Apply all four targeted safeguards listed in Next Action. Keep `words_confirmed=True` strictly separate from `session.overflow` and `_is_private(session)` checks in `CleanupMode._skip_reason()`.
- **Verify:** Trin regression tests listed above plus Phase 5a manual inspection.
- **Alternatives rejected:** Dropping `draft` display entirely (violates Gate 1 / `STORY-SAYSO-38` AC2).

## Risk Acceptance

Not accepted.
