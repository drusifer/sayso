- [x] **REF-S9-1:** Unify Remote Kyutai (`StreamingSTT`) and Local TinyASR (`TinyAsrStream`) behind one shared `SpeechStream` / `SpeechBackend` / `SpeechChoice` interface (mirroring `ModelChoice`), removing engine branching from `dictation.py`, `runtime.py`, `controller.py`, and `presentation.py`.
  (*Owner: Morpheus | Level: L3 | Trace: owner live request (2026-12-31); ADR-0027 amendment; STORY-SAYSO-35/37/38 | Verification: `bobp make test-q ARGS="tests/test_dictation.py tests/test_controller.py tests/test_presentation.py tests/test_win_app.py tests/test_runtime_local.py tests/test_import_boundaries.py"` and `bobp make lint` (10.00/10, Bandit 0), followed by Trin QA → Switch Sec → Morpheus review.*)
  - **Files:** `sayso/speech_stream.py` (new, pure stdlib + `audio_level` + `speech_engine`), `sayso/stt_stream.py`, `sayso/tiny_asr_stream.py`, `sayso/win/host.py`, `sayso/dictation.py`, `sayso/runtime.py`, `sayso/controller.py`, `sayso/presentation.py`, `docs/DECISIONS.md` (ADR-0027 amendment), and tests (`tests/test_dictation.py`, `tests/test_controller.py`, `tests/test_presentation.py`, `tests/test_win_app.py`, `tests/test_runtime_local.py`).
  - **Acceptance criteria:**
    - `sayso/speech_stream.py` defines `STATE_STOPPED`, `STATE_RECORDING`, `STATE_STOPPING`, `MIC_LOST`, `pcm16_to_floats`, `SpeechStream` (shared lifecycle, `on_partial`, `_emit_partial`, `words_confirmed`, `error_for(private=...)`, `connecting_title`, `connecting_message`), `SpeechBackend`, and `SpeechChoice` (dynamic engine routing via `load_engine`, `filter_stream`, fail-loud `setup_problem`, `setup_notice`, `recovered_error`, `log_startup`, `open_stream`, safe `close`). Zero `gi`/`PySide6`/`ctypes`/`os.name`/`sys.platform` imports.
    - `sayso/stt_stream.py` re-exports shared constants/helpers, `StreamingSTT(SpeechStream)` accepts `on_partial`, sets `words_confirmed`, and adds `RemoteKyutaiBackend(SpeechBackend)`.
    - `sayso/tiny_asr_stream.py` has `TinyAsrStream(SpeechStream)` (removes duplicate `_emit_partial`, implements `error_for(private=...)`) and adds `LocalTinyAsrBackend(SpeechBackend)` (`close()` cancels downloads then closes ASR engine).
    - `sayso/win/host.py::filter_streams` wraps `on_text` with `Word(...)` when non-None and forwards `on_partial` only when non-None (keeping 1-arg factory compatibility).
    - `sayso/dictation.py` removes `from sayso.tiny_asr_stream import LIMIT_REACHED_PRIVATE`, accepts optional `speech=None`, adds `connecting_title`, `connecting_message`, `clear_error_if(expected)`, attaches `stream.on_partial = session.set_draft` unconditionally when `session` is present, uses `isinstance(stream, SpeechStream)` before `stream.error_for(private=...)`, and checks `stream.words_confirmed is not True`.
    - `sayso/runtime.py` removes all `if speech_engine.load() == ...` branching, builds one `SpeechChoice` with both backends, preserves `stream_factory` and `Runtime.local_models`/`local_asr` fields for compatibility, and adds `Runtime.speech`.
    - `sayso/controller.py` removes `LOADING_LOCAL` and `engine_kind` branching, replacing the parameter with `connecting_title: str = CONNECTING[0]`.
    - `sayso/presentation.py` reads `connecting_title`/`connecting_message` from `dictation` (guarding `isinstance(..., str)`), removes `if engine_kind == speech_engine.LOCAL` in `_footer()`, and uses `runtime.speech.recovered_error()` + `dictation.clear_error_if(recovered)` (no private `_error` poke when `clear_error_if` exists).
    - All targeted tests and `bobp make lint` (10.00/10, Bandit 0) pass.
  - **Gates:** Neo (implemented, 2026-12-31) → Trin (QA PASS, `439 passed, 1 skipped`) → Switch (Sec: `No blocking findings`) → Morpheus (active review).

```bobp-handoff
{"version": 2, "loop": "REF-S9-1", "kind": "refactor", "step": "4 - review",
 "output": "Implementer: Neo (lint 10.00/10, Bandit 0). Trin QA PASS (439 passed, 1 skipped). Switch Sec: No blocking findings. Morpheus code review verdict for SpeechStream/SpeechBackend/SpeechChoice and ADR-0027 amendment",
 "next": null}
```

## Result
Neo implemented (`438 passed, 1 skipped` + `53 passed` post-dedup; lint `10.00/10`, Bandit `0`).
Trin QA PASS (`439 passed, 1 skipped`, lint `10.00/10`, Bandit `0`).
Switch PASS (`No blocking findings`, `gitleaks` 421 commits / 0 leaks).
Morpheus APPROVE (`LOOP_REFACTOR: TWOHAT=A BASELN=S PARITY=S DESIGN=S ATOMIC=S`; zero blocking defects).
