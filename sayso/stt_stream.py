"""Streaming speech-to-text against a Kyutai moshi-server (``/api/asr-streaming``).

Each word arrives about half a second after it is spoken and is never revised, so words
are typed while you talk. Protocol (kyutai-labs/delayed-streams-modeling):

* client -> server: msgpack ``{"type": "Audio", "pcm": [float32, ...]}``, 24 kHz mono,
  1920 samples (80 ms) per message; ``{"type": "Marker", "id": n}`` to flush.
* server -> client: ``Word{text,start_time}``, ``EndWord``, ``Step`` (VAD), ``Ready``,
  and the ``Marker`` echoed once all audio sent before it has been transcribed.
* auth: header ``kyutai-api-key: <key>``.

No GTK imports, so it is testable without a display.
"""

import logging
import threading
import time
from collections.abc import Callable

import msgpack

from sayso import server_config, speech_engine
from sayso.audio_level import level
from sayso.sound_cues import CLOSED, FAILED, READY
from sayso.speech_stream import (
    MIC_LOST,
    STATE_RECORDING,
    STATE_STOPPED,
    STATE_STOPPING,
    SpeechBackend,
    SpeechStream,
    pcm16_to_floats,
)

__all__ = [
    "ASR_PATH",
    "BUFFER_FRAMES",
    "FLUSH_TAIL_S",
    "FLUSH_TIMEOUT",
    "FRAME_BYTES",
    "FRAME_SAMPLES",
    "FRAME_SECONDS",
    "MAX_BACKOFF",
    "MIC_LOST",
    "NOT_SENT",
    "SAMPLE_RATE",
    "SILENCE",
    "STATE_RECORDING",
    "STATE_STOPPED",
    "STATE_STOPPING",
    "MicrophoneLostError",
    "RemoteKyutaiBackend",
    "StreamingSTT",
    "asr_url",
    "audio_message",
    "pcm16_to_floats",
]

logger = logging.getLogger("sayso.stt")

SAMPLE_RATE = 24000
FRAME_SAMPLES = 1920  # 80 ms, the model's frame
FRAME_BYTES = FRAME_SAMPLES * 2  # PCM16 from the capture tool
FRAME_SECONDS = FRAME_SAMPLES / SAMPLE_RATE
SILENCE = [0.0] * FRAME_SAMPLES
FLUSH_TIMEOUT = 5.0  # stop: max wait for the marker echo
FLUSH_TAIL_S = 1.5  # stop: silence before the marker so the last word completes
MAX_BACKOFF = 15.0
BUFFER_FRAMES = int(5 / FRAME_SECONDS)  # speech kept while (re)connecting
NOT_SENT = "Stopped before the speech server was connected. Nothing was sent."
ASR_PATH = "/api/asr-streaming"


def asr_url(base_url: str) -> str:
    """``http(s)://host:port`` or a ws(s) URL -> the streaming ASR endpoint."""
    url = base_url.rstrip("/")
    url = url.replace("https://", "wss://", 1).replace("http://", "ws://", 1)
    return url if url.endswith(ASR_PATH) else url + ASR_PATH


class MicrophoneLostError(Exception):
    """The capture tool ended while the mic was meant to be on."""


def audio_message(samples: list[float]) -> bytes:
    """One msgpack Audio message (float32 on the wire)."""
    return msgpack.packb(
        {"type": "Audio", "pcm": samples}, use_bin_type=True, use_single_float=True
    )


class StreamingSTT(SpeechStream):
    """One stretch of dictation: the microphone and a server connection of its own.

    stop() releases the microphone at once, then sends a Marker and silence until the
    server echoes it, so the last words still arrive before the connection closes.
    """

    engine_kind = speech_engine.REMOTE
    connecting_title = "Connecting…"
    connecting_message = "Connecting to the speech server…"

    def __init__(
        self,
        url: str,
        api_key: str | None,
        type_text: Callable[[str], None],
        on_open: Callable[[], None] | None = None,
        on_close: Callable[[], None] | None = None,
        on_fail: Callable[[], None] | None = None,
        open_capture: Callable | None = None,
        on_partial: Callable[[str], None] | None = None,
    ) -> None:
        super().__init__(
            type_text,
            on_partial,
            on_open,
            on_close,
            on_fail,
            open_capture,
            BUFFER_FRAMES,
        )
        self.url = asr_url(url)
        self._api_key = api_key
        self._marker_seen = threading.Event()
        self._marker_ack = False
        self._ws = None

    # Public control surface -------------------------------------------------

    @property
    def connected(self) -> bool:
        """True while the speech server is receiving the microphone."""
        return self._ws is not None

    def start(self) -> bool:
        """Opens the microphone and begins streaming. False if it cannot start."""
        try:
            if not self._begin_capture():
                return False
        except OSError as e:
            self.last_error = f"Cannot start microphone capture: {e}"
            logger.error(self.last_error)
            return False
        self.words_confirmed = False
        self._launch_workers()
        return True

    # Internals --------------------------------------------------------------

    def _read_mic(self, capture) -> None:
        """Reads the mic whether or not the server is there, so the level is true."""
        while chunk := capture.read(FRAME_BYTES):
            samples = pcm16_to_floats(chunk)
            self.level = level(samples)
            self._frames.append(samples)
            self._frame_ready.set()
        self._mark_mic_lost()

    def _send(self, data: bytes) -> None:
        ws = self._ws
        if ws is None:
            return
        try:
            ws.send(data)
        except Exception as e:
            logger.debug("STT send failed: %s", e)

    def _run(self) -> None:
        """Connect/stream loop; reconnects with backoff until stopped."""
        backoff = 1.0
        while not self._stop.is_set():
            if self._mic_lost.is_set():
                self.last_error = MIC_LOST
                logger.error(MIC_LOST)
                self._report_failure()
                break
            try:
                self._session()
                backoff = 1.0
            except MicrophoneLostError:
                continue  # reported at the top of the loop
            except PermissionError as e:
                self.last_error = str(e)
                logger.error("STT: %s", e)
                self._report_failure()
                break
            except Exception as e:
                server = self.url.split("/")[2]
                self.last_error = f"No connection to speech server {server}: {e}"
                logger.warning("%s; retrying in %.0fs", self.last_error, backoff)
                self._report_failure()
                self._stop.wait(backoff)
                backoff = min(backoff * 2, MAX_BACKOFF)
        self._kill_capture()
        self.state = STATE_STOPPED

    def _session(self) -> None:
        from websockets.exceptions import InvalidStatus
        from websockets.sync.client import connect

        headers = {"kyutai-api-key": self._api_key} if self._api_key else {}
        self._marker_seen.clear()
        self._marker_ack = False
        try:
            ws = connect(
                self.url, additional_headers=headers, open_timeout=10, max_size=None
            )
        except InvalidStatus as e:
            code = e.response.status_code
            if code in (401, 403):
                raise PermissionError(
                    f"STT server rejected the API key (HTTP {code})."
                ) from e
            raise
        with ws:
            if self._stop.is_set():
                # Released while connecting: never say "ready" with the mic off,
                # and say that nothing spoken was sent.
                self.last_error = NOT_SENT
                self._report_failure()
                return
            self._ws = ws
            self._failure_reported = False
            self._feedback(self._on_open)
            self.last_error = None  # connected: drop any earlier failure
            receiver = threading.Thread(target=self._receive, args=(ws,), daemon=True)
            receiver.start()
            confirmed = False
            try:
                self._stream_audio(receiver)
                confirmed = self._flush(receiver)
                self.words_confirmed = confirmed
                if not confirmed:
                    self.last_error = "Final transcription could not be confirmed."
            finally:
                self._ws = None
                try:
                    ws.close()
                finally:
                    receiver.join()  # STOPPED follows the last word callback
                    if confirmed:
                        self._feedback(self._on_close)
                    else:
                        self._report_failure()

    def _stream_audio(self, receiver: threading.Thread) -> None:
        while not self._stop.is_set() and receiver.is_alive():
            if self._frames:
                self._send(audio_message(self._frames.popleft()))
            elif self._mic_lost.is_set():
                raise MicrophoneLostError
            else:
                self._frame_ready.wait(FRAME_SECONDS)
                self._frame_ready.clear()
        if not self._stop.is_set():
            raise ConnectionError("server closed the connection")

    def _flush(self, receiver: threading.Thread) -> bool:
        """Trailing silence (so the last word completes), a Marker, then silence until
        the server echoes it. Without the tail the last word is lost (verified live).
        The tail goes at once: pacing it in real time only delayed the stop cue."""
        started = time.monotonic()
        silence = audio_message(SILENCE)
        for _ in range(int(FLUSH_TAIL_S / FRAME_SECONDS)):
            if not receiver.is_alive():
                return False
            self._send(silence)
        self._send(msgpack.packb({"type": "Marker", "id": 0}))
        end = time.monotonic() + FLUSH_TIMEOUT
        while receiver.is_alive() and time.monotonic() < end:
            if self._marker_seen.wait(FRAME_SECONDS):
                logger.info("Final words flushed in %.2fs", time.monotonic() - started)
                return self._marker_ack
            self._send(silence)
        logger.debug("Flush: no marker echo within %.0fs", FLUSH_TIMEOUT)
        return False

    def _receive(self, ws) -> None:
        try:
            for raw in ws:
                if isinstance(raw, bytes):
                    self._handle_event(msgpack.unpackb(raw, raw=False))
        except Exception as e:
            logger.debug("STT receiver ended: %s", e)
        finally:
            self._marker_seen.set()

    def _handle_event(self, event: dict) -> None:
        kind = event.get("type")
        if kind == "Word":
            text = (event.get("text") or "").strip()
            if text:
                logger.info("STT word event received")
                self._on_text(text + " ")
        elif kind == "Marker":
            self._marker_ack = True
            self._marker_seen.set()
        elif kind == "Error":
            logger.warning("STT server error: %s", event.get("message", event))


class RemoteKyutaiBackend(SpeechBackend):
    """Remote 24 kHz Kyutai speech-server backend."""

    kind = speech_engine.REMOTE
    label = speech_engine.LABELS[speech_engine.REMOTE]
    connecting_title = StreamingSTT.connecting_title
    connecting_message = StreamingSTT.connecting_message

    def __init__(self, default_on_text: Callable[[str], None], sounds, audio) -> None:
        self._default_on_text = default_on_text
        self._sounds = sounds
        self._audio = audio

    def setup_problem(self) -> str | None:
        return server_config.load().problem

    def log_startup(self) -> None:
        server = server_config.load()
        if server.problem:
            logger.warning(server.problem)
        else:
            logger.info("Dictation server: %s", asr_url(server.url))

    def open_stream(
        self,
        on_text: Callable[[str], None] | None = None,
        *,
        on_partial: Callable[[str], None] | None = None,
    ) -> StreamingSTT:
        server = server_config.load()
        return StreamingSTT(
            server.url,
            server.api_key,
            on_text or self._default_on_text,
            on_open=lambda: self._sounds.play(READY),
            on_close=lambda: self._sounds.play(CLOSED),
            on_fail=lambda: self._sounds.play(FAILED),
            open_capture=self._audio.open_capture,
            on_partial=on_partial,
        )
