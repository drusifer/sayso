"""Local CPU speech-to-text via TinyASR, matching StreamingSTT's control surface.

The exact ``tinyasr==0.3.0`` API shape (``Model(Path, vad=Path, offline=True)``,
``model.stream(language="en")``, ``Partial(open, tail)``, ``Commit(words)``,
``Word(text, start, end, join)``) is isolated in ``_open_model``,
``_format_partial``, and ``_format_commit``.
"""

import contextlib
import logging
import sys
import threading
from collections.abc import Callable
from pathlib import Path

from sayso import local_models, speech_engine
from sayso.audio_level import level as audio_level
from sayso.sound_cues import CLOSED, FAILED, READY
from sayso.speech_stream import (
    MIC_LOST,
    STATE_STOPPED,
    STATE_STOPPING,
    SpeechBackend,
    SpeechStream,
    pcm16_to_floats,
)

__all__ = [
    "BUFFER_FRAMES",
    "FRAME_BYTES",
    "FRAME_SAMPLES",
    "FRAME_SECONDS",
    "LIMIT_REACHED",
    "LIMIT_REACHED_PRIVATE",
    "LOAD_FAILED",
    "MAX_DRAFT_CHARS",
    "MODEL_INVALID",
    "SAMPLE_RATE",
    "LocalAsrEngine",
    "LocalTinyAsrBackend",
    "ModelInvalidError",
    "ModelLoadError",
    "TinyAsrStream",
]

logger = logging.getLogger("sayso.tiny_asr")

SAMPLE_RATE = 16000
FRAME_SAMPLES = 1280  # 80 ms @ 16 kHz mono PCM16
FRAME_BYTES = FRAME_SAMPLES * 2
FRAME_SECONDS = FRAME_SAMPLES / SAMPLE_RATE
BUFFER_FRAMES = int(5 / FRAME_SECONDS)  # 5 s kept while model loads
MAX_DRAFT_CHARS = 4000

LIMIT_REACHED = (
    "Reached the 5-minute local session limit. "
    "Any spoken words were kept; start again to continue."
)
LIMIT_REACHED_PRIVATE = (
    "Reached the 5-minute local session limit. Start again to continue."
)
LOAD_FAILED = (
    "Local speech model could not be loaded. "
    "Download it again or switch engines in Settings."
)
MODEL_INVALID = local_models.MISSING_OR_DAMAGED

_SAFE_MIC_ERRORS = frozenset(
    {
        "No microphone supporting 16 kHz mono PCM16 is available.",
        "No microphone supporting 24 kHz mono PCM16 is available.",
        "The microphone could not be opened.",
        "Microphone capture is closed.",
    }
)


class ModelInvalidError(Exception):
    """Cached model files are missing, unsafe, or failed integrity verification."""


class ModelLoadError(Exception):
    """Local TinyASR model could not be loaded or engine is already closed."""


def _open_model(model_path: Path, vad_path: Path):
    """Load TinyASR strictly from explicit local Paths with offline=True."""
    import tinyasr

    return tinyasr.Model(Path(model_path), vad=Path(vad_path), offline=True)


def _join_words(words) -> str:
    return "".join(
        (" " if i and not word.join else "") + word.text for i, word in enumerate(words)
    )


def _sanitize_text(text: str) -> str:
    # Strip C0 control chars except \n/\t, plus DEL (0x7F).
    return "".join(
        ch for ch in text if ch in ("\n", "\t") or (ord(ch) >= 0x20 and ord(ch) != 0x7F)
    )


def _format_partial(event) -> str:
    """Format a TinyASR ``Partial(open, tail)`` event as a bounded plain draft."""
    return _sanitize_text(_join_words((*event.open, *event.tail)))[:MAX_DRAFT_CHARS]


def _format_commit(event) -> str:
    """Format a TinyASR ``Commit(words)`` event with trailing space like Kyutai."""
    cleaned = _sanitize_text(_join_words(event.words)).strip()
    return cleaned + " " if cleaned else ""


def _is_commit(event) -> bool:
    return hasattr(event, "words")


def _is_partial(event) -> bool:
    return hasattr(event, "open") and hasattr(event, "tail")


def _is_stream_limit(error: BaseException) -> bool:
    if type(error).__name__ == "StreamLimitError":
        return True
    tinyasr = sys.modules.get("tinyasr")
    limit_cls = getattr(tinyasr, "StreamLimitError", None)
    return isinstance(limit_cls, type) and isinstance(error, limit_cls)


def _safe_mic_error(error: OSError) -> str:
    message = str(error)
    if message in _SAFE_MIC_ERRORS:
        return message
    logger.warning("Local microphone open failed: %s", type(error).__name__)
    return "The microphone could not be opened."


def _stat_fingerprints(
    paths: tuple[Path, ...],
) -> tuple[tuple[int, int, int, int], ...]:
    return tuple(
        local_models.validate_file(path, asset, verify_hash=False)
        for path, asset in zip(paths, local_models.ASSETS, strict=True)
    )


def _verify_fingerprints(
    paths: tuple[Path, ...],
) -> tuple[tuple[int, int, int, int], ...]:
    return tuple(
        local_models.validate_file(path, asset, verify_hash=True)
        for path, asset in zip(paths, local_models.ASSETS, strict=True)
    )


class LocalAsrEngine:
    """Holds one warm thread-safe TinyASR Model reused across dictations.

    Never holds ``_lock`` across SHA-256 hashing, native model loading, or
    inference so ``close()`` returns immediately during Quit.
    """

    def __init__(
        self,
        models: local_models.LocalModelManager,
        *,
        open_model: Callable[[Path, Path], object] = _open_model,
    ) -> None:
        self._models = models
        self._open_model = open_model
        self._lock = threading.Lock()
        self._cond = threading.Condition(self._lock)
        self._model: object | None = None
        self._fingerprints: tuple[tuple[int, int, int, int], ...] | None = None
        self._loading = False
        self._closed = False

    def ensure_loaded(self):
        """Return the warm model, re-verifying SHA-256 on first load or file swap."""
        while True:
            with self._cond:
                if self._closed:
                    raise ModelLoadError(LOAD_FAILED)
                if self._loading:
                    self._cond.wait()
                    continue
                if self._model is not None and self._matches_cached():
                    return self._model
                self._model = None
                self._fingerprints = None
                self._loading = True
                break
        return self._load_verified()

    def _matches_cached(self) -> bool:
        try:
            paths = self._models.cache_files()
            return _stat_fingerprints(paths) == self._fingerprints
        except (OSError, ValueError):
            return False

    def _load_verified(self):
        model = None
        fingerprints = None
        try:
            try:
                paths = self._models.cache_files()
                fingerprints = _verify_fingerprints(paths)
            except (OSError, ValueError) as error:
                logger.warning(
                    "Local model validation failed: %s", type(error).__name__
                )
                self._models.mark_invalid(MODEL_INVALID)
                raise ModelInvalidError(MODEL_INVALID) from None
            try:
                model = self._open_model(paths[0], paths[1])
            except Exception as error:
                logger.warning("Local model load failed: %s", type(error).__name__)
                raise ModelLoadError(LOAD_FAILED) from None
        except Exception:
            with self._cond:
                self._loading = False
                self._cond.notify_all()
            raise
        with self._cond:
            self._loading = False
            if self._closed:
                self._cond.notify_all()
                raise ModelLoadError(LOAD_FAILED)
            self._model = model
            self._fingerprints = fingerprints
            self._cond.notify_all()
            return model

    def close(self) -> None:
        """Mark closed and drop the model reference without blocking on loads."""
        with self._cond:
            self._closed = True
            self._model = None
            self._fingerprints = None
            self._cond.notify_all()


class TinyAsrStream(SpeechStream):
    """One stretch of local English CPU dictation matching ``StreamingSTT``."""

    engine_kind = speech_engine.LOCAL
    connecting_title = "Loading…"
    connecting_message = "Loading local speech model…"

    def __init__(
        self,
        engine: LocalAsrEngine,
        on_text: Callable[[str], None],
        *,
        on_partial: Callable[[str], None] | None = None,
        on_open: Callable[[], None] | None = None,
        on_close: Callable[[], None] | None = None,
        on_fail: Callable[[], None] | None = None,
        open_capture: Callable | None = None,
    ) -> None:
        super().__init__(
            on_text, on_partial, on_open, on_close, on_fail, open_capture, BUFFER_FRAMES
        )
        self._engine = engine
        self._ready = False
        self.limit_reached = False

    @property
    def connected(self) -> bool:
        """True once the local model is loaded and listening to the microphone."""
        return self._ready

    def error_for(self, *, private: bool = False) -> str | None:
        if private and self.limit_reached and self.last_error:
            return LIMIT_REACHED_PRIVATE
        return self.last_error

    def start(self) -> bool:
        """Open the 16 kHz microphone and begin loading/streaming off the UI thread."""
        try:
            if not self._begin_capture():
                return False
        except OSError as error:
            self.last_error = _safe_mic_error(error)
            return False
        self.words_confirmed = False
        self.limit_reached = False
        self._ready = False
        self.level = 0.0
        self._launch_workers()
        return True

    def _read_mic(self, capture) -> None:
        while chunk := capture.read(FRAME_BYTES):
            even = chunk[: len(chunk) // 2 * 2]
            if not even:
                continue
            self._frames.append(even)
            self.level = audio_level(pcm16_to_floats(even)) if self._ready else 0.0
            self._frame_ready.set()
        self._mark_mic_lost()

    def _run(self) -> None:
        stream = None
        finished = False
        try:
            model = self._load_for_session()
            if model is None:
                return
            if self._stop.is_set():
                self._frames.clear()
                return
            if self._mic_lost.is_set():
                self.last_error = MIC_LOST
                self._report_failure()
                return
            stream = self._open_stream(model)
            if stream is None:
                return
            self._ready = True
            self._feedback(self._on_open)
            finished = self._drive(stream)
        finally:
            self._ready = False
            self.level = 0.0
            if stream is not None and not finished:
                with contextlib.suppress(Exception):
                    stream.close()
            self._kill_capture()
            self.state = STATE_STOPPED

    def _load_for_session(self):
        try:
            return self._engine.ensure_loaded()
        except ModelInvalidError:
            self.last_error = MODEL_INVALID
            self._report_failure()
            return None
        except Exception as error:
            if not isinstance(error, ModelLoadError):
                logger.warning("Local model load failed: %s", type(error).__name__)
            self.last_error = LOAD_FAILED
            self._report_failure()
            return None

    def _open_stream(self, model):
        try:
            return model.stream(language="en")
        except Exception as error:
            logger.warning("Local stream open failed: %s", type(error).__name__)
            self.last_error = LOAD_FAILED
            self._report_failure()
            return None

    def _drive(self, stream) -> bool:
        try:
            while not self._stop.is_set():
                if self._frames:
                    chunk = self._frames.popleft()
                    self.level = audio_level(pcm16_to_floats(chunk))
                    self._emit_events(stream.push(chunk))
                elif self._mic_lost.is_set():
                    self.last_error = MIC_LOST
                    self._report_failure()
                    return False
                else:
                    self._frame_ready.wait(FRAME_SECONDS)
                    self._frame_ready.clear()
            while self._frames:
                self._emit_events(stream.push(self._frames.popleft()))
            self._flush_stream(stream)
            self._feedback(self._on_close)
            return True
        except Exception as error:
            if _is_stream_limit(error):
                self._handle_limit(stream)
                return True
            logger.warning("Local stream failed: %s", type(error).__name__)
            self.last_error = LOAD_FAILED
            self._emit_partial("")
            self._report_failure()
            return False

    def _handle_limit(self, stream) -> None:
        self.state = STATE_STOPPING
        self._stop.set()
        self._kill_capture()
        self.limit_reached = True
        self.last_error = LIMIT_REACHED
        try:
            self._flush_stream(stream)
        except Exception as error:
            logger.warning("Local limit flush failed: %s", type(error).__name__)
            self._emit_partial("")
        self._report_failure()

    def _flush_stream(self, stream) -> None:
        self._emit_events(stream.finish())
        self._emit_partial("")
        self.words_confirmed = True

    def _emit_events(self, events) -> None:
        for event in events:
            if _is_commit(event):
                # Clear draft BEFORE delivering finalized text so pending words
                # never duplicate alongside committed output.
                self._emit_partial("")
                if text := _format_commit(event):
                    self._on_text(text)
            elif _is_partial(event):
                self._emit_partial(_format_partial(event))


class LocalTinyAsrBackend(SpeechBackend):
    """Local 16 kHz CPU English TinyASR backend."""

    kind = speech_engine.LOCAL
    label = speech_engine.LABELS[speech_engine.LOCAL]
    connecting_title = TinyAsrStream.connecting_title
    connecting_message = TinyAsrStream.connecting_message

    def __init__(
        self,
        models: local_models.LocalModelManager | None,
        asr: LocalAsrEngine | None,
        default_on_text: Callable[[str], None],
        sounds,
        audio,
    ) -> None:
        self._models = models
        self._asr = asr
        self._default_on_text = default_on_text
        self._sounds = sounds
        self._audio = audio

    def setup_problem(self) -> str | None:
        if self._models is None:
            return None
        snap = self._models.snapshot()
        if snap.status == "error":
            return snap.error or local_models.MISSING_OR_DAMAGED
        return None

    def setup_notice(self) -> str | None:
        if self._models is None:
            return None
        if self._models.snapshot().status in ("uncached", "downloading"):
            return local_models.UNCACHED_NOTICE
        return None

    def recovered_error(self) -> str | None:
        if self._models is not None and self._models.snapshot().status == "ready":
            return local_models.MISSING_OR_DAMAGED
        return None

    def open_stream(
        self,
        on_text: Callable[[str], None] | None = None,
        *,
        on_partial: Callable[[str], None] | None = None,
    ) -> TinyAsrStream:
        if self._asr is None:
            raise RuntimeError("Local TinyASR engine is not initialized.")
        return TinyAsrStream(
            self._asr,
            on_text or self._default_on_text,
            on_partial=on_partial,
            on_open=lambda: self._sounds.play(READY),
            on_close=lambda: self._sounds.play(CLOSED),
            on_fail=lambda: self._sounds.play(FAILED),
            open_capture=lambda: self._audio.open_capture(sample_rate=SAMPLE_RATE),
        )

    def close(self) -> None:
        try:
            if self._models is not None:
                self._models.cancel()
        finally:
            if self._asr is not None:
                self._asr.close()
