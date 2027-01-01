"""Shared speech stream, backend, and dynamic engine-choice contracts.

Pure stdlib plus ``sayso.speech_engine`` so dictation, controller, presentation,
and tests share one boundary with zero toolkit or platform imports.
"""

import array
import logging
import sys
import threading
from collections import deque
from collections.abc import Callable

from sayso import speech_engine

__all__ = [
    "MIC_LOST",
    "STATE_RECORDING",
    "STATE_STOPPED",
    "STATE_STOPPING",
    "SpeechBackend",
    "SpeechChoice",
    "SpeechStream",
    "pcm16_to_floats",
]

logger = logging.getLogger("sayso.speech_stream")

STATE_STOPPED = "STOPPED"
STATE_RECORDING = "RECORDING"
STATE_STOPPING = "STOPPING"  # flushing the last words
MIC_LOST = "The microphone stopped sending audio."
DEFAULT_BUFFER_FRAMES = 62  # ~5 s at 80 ms frames


def pcm16_to_floats(chunk: bytes) -> list[float]:
    """Little-endian PCM16 bytes -> floats in [-1, 1)."""
    samples = array.array("h")
    samples.frombytes(chunk[: len(chunk) // 2 * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    return [s / 32768.0 for s in samples]


class SpeechStream:
    """Shared microphone lifecycle, draft delivery, and feedback guards."""

    engine_kind: str = speech_engine.REMOTE
    connecting_title: str = "Connecting…"
    connecting_message: str = "Connecting to the speech server…"

    def __init__(
        self,
        on_text: Callable[[str], None],
        on_partial: Callable[[str], None] | None = None,
        on_open: Callable[[], None] | None = None,
        on_close: Callable[[], None] | None = None,
        on_fail: Callable[[], None] | None = None,
        open_capture: Callable | None = None,
        buffer_frames: int = DEFAULT_BUFFER_FRAMES,
    ) -> None:
        self._on_text = on_text
        self.on_partial = on_partial
        self._open_capture = open_capture
        self._on_open = on_open
        self._on_close = on_close
        self._on_fail = on_fail
        self._failure_reported = False  # once per outage, not once per retry
        self.state: str = STATE_STOPPED
        self.last_error: str | None = None
        self.words_confirmed = False
        self.level = 0.0  # loudness of the latest microphone frame, 0 to 1
        self._frames = deque(maxlen=buffer_frames)
        self._frame_ready = threading.Event()
        self._mic_lost = threading.Event()
        self._stop = threading.Event()
        self._capture = None

    @property
    def connected(self) -> bool:
        """True while the active engine is receiving microphone audio."""
        raise NotImplementedError

    def start(self) -> bool:
        """Open microphone capture and start streaming."""
        raise NotImplementedError

    def error_for(self, *, private: bool = False) -> str | None:
        """Return the safe status error for this stream in the given privacy mode."""
        del private
        return self.last_error

    def _begin_capture(self) -> bool:
        if self.state != STATE_STOPPED:
            return False
        if self._open_capture is None:
            raise OSError("Microphone capture is not configured.")
        self._capture = self._open_capture()
        return True

    def _launch_workers(self) -> None:
        self.last_error = None
        self._failure_reported = False
        self._stop.clear()
        self._mic_lost.clear()
        self._frame_ready.clear()
        self._frames.clear()
        self.state = STATE_RECORDING
        threading.Thread(
            target=self._read_mic, args=(self._capture,), daemon=True
        ).start()
        threading.Thread(target=self._run, daemon=True).start()

    def stop(self) -> bool:
        """Close the microphone; words still in flight are flushed and delivered."""
        if self.state != STATE_RECORDING:
            return False
        self.state = STATE_STOPPING
        self._stop.set()
        self._frame_ready.set()
        self._kill_capture()
        # Non-blocking: the stream thread flushes, then reports STOPPED itself.
        return True

    def _kill_capture(self) -> None:
        proc, self._capture = self._capture, None
        if proc is not None:
            proc.kill()
            proc.wait()

    def _mark_mic_lost(self) -> None:
        if not self._stop.is_set():
            self.level = 0.0
            self._mic_lost.set()
            self._frame_ready.set()

    def _report_failure(self) -> None:
        if not self._failure_reported:
            self._failure_reported = True
            self._feedback(self._on_fail)

    def _emit_partial(self, draft: str) -> None:
        callback = self.on_partial
        if callback is None:
            return
        try:
            callback(draft)
        except Exception as error:
            logger.debug("Partial draft callback failed: %s", type(error).__name__)

    @staticmethod
    def _feedback(callback: Callable[[], None] | None) -> None:
        if callback is not None:
            try:
                callback()
            except Exception as error:
                logger.debug(
                    "Stream audio feedback unavailable: %s", type(error).__name__
                )


class SpeechBackend:
    """Backend contract for one selectable speech engine (mirroring cleaners)."""

    kind: str = speech_engine.REMOTE
    label: str = ""
    connecting_title: str = SpeechStream.connecting_title
    connecting_message: str = SpeechStream.connecting_message

    def setup_problem(self) -> str | None:
        return None

    def setup_notice(self) -> str | None:
        return None

    def recovered_error(self) -> str | None:
        return None

    def log_startup(self) -> None:
        return None

    def open_stream(
        self,
        on_text: Callable[[str], None] | None = None,
        *,
        on_partial: Callable[[str], None] | None = None,
    ) -> SpeechStream:
        raise NotImplementedError

    def close(self) -> None:
        return None


class SpeechChoice:
    """Dynamic engine router forwarding to the active ``SpeechBackend``."""

    def __init__(
        self,
        backends,
        *,
        load_engine: Callable[[], str] | None = None,
        filter_stream: Callable = lambda factory: factory,
    ) -> None:
        self.backends = {backend.kind: backend for backend in backends}
        self._load_engine = load_engine
        self._filtered = filter_stream(self._open_active)

    def _selected(self) -> SpeechBackend:
        loader = (
            self._load_engine if self._load_engine is not None else speech_engine.load
        )
        kind = loader()
        if kind not in self.backends:
            raise ValueError("Speech engine setting must be 'local' or 'remote'.")
        return self.backends[kind]

    @property
    def kind(self) -> str:
        try:
            return self._selected().kind
        except ValueError:
            return speech_engine.LOCAL

    @property
    def connecting_title(self) -> str:
        try:
            return self._selected().connecting_title
        except ValueError:
            return SpeechStream.connecting_title

    @property
    def connecting_message(self) -> str:
        try:
            return self._selected().connecting_message
        except ValueError:
            return SpeechStream.connecting_message

    def setup_problem(self) -> str | None:
        try:
            return self._selected().setup_problem()
        except ValueError as error:
            return str(error)

    def setup_notice(self) -> str | None:
        try:
            return self._selected().setup_notice()
        except ValueError:
            return None

    def recovered_error(self) -> str | None:
        try:
            return self._selected().recovered_error()
        except ValueError:
            return None

    def log_startup(self) -> None:
        try:
            backend = self._selected()
        except ValueError as error:
            logger.warning("%s", error)
            return
        backend.log_startup()

    def _open_active(
        self,
        on_text: Callable[[str], None] | None = None,
        *,
        on_partial: Callable[[str], None] | None = None,
    ) -> SpeechStream:
        return self._selected().open_stream(on_text, on_partial=on_partial)

    def open_stream(
        self,
        on_text: Callable[[str], None] | None = None,
        *,
        on_partial: Callable[[str], None] | None = None,
    ) -> SpeechStream:
        if on_partial is None:
            return self._filtered(on_text)
        return self._filtered(on_text, on_partial=on_partial)

    def close(self) -> None:
        first_error: BaseException | None = None
        for backend in self.backends.values():
            try:
                backend.close()
            except BaseException as error:
                if first_error is None:
                    first_error = error
        if first_error is not None:
            raise first_error
