"""The microphone switch: on or off.

Each time the mic opens, a new speech stream is made, after the previous stream
has closed its connection. Words go through the input method.
"""

import logging
from collections.abc import Callable

from sayso.speech_stream import STATE_RECORDING, STATE_STOPPED, SpeechStream

logger = logging.getLogger("sayso.dictation")


class Dictation:
    """Opens the input method before the microphone, and restores it afterwards."""

    def __init__(
        self,
        new_stream: Callable,
        text_entry,
        cleanup=None,
        setup_problem: Callable[[], str | None] = lambda: None,
        *,
        setup_notice: Callable[[], str | None] = lambda: None,
        engine_kind: Callable[[], str] = lambda: SpeechStream.engine_kind,
        speech=None,
    ) -> None:
        self._speech = speech
        if speech is not None:
            self._setup_problem = speech.setup_problem
            self._setup_notice = speech.setup_notice
            self._engine_kind = lambda: speech.kind
        else:
            self._setup_problem = setup_problem  # why no stream can be made, or None
            self._setup_notice = setup_notice  # calm non-error setup prompt, or None
            self._engine_kind = engine_kind
        self._new_stream = new_stream
        self._text_entry = text_entry
        self._cleanup = cleanup
        self._passages: dict = {}
        self._stream = None  # the stream the microphone is feeding
        self._closing: list = []  # streams still delivering their last words
        self._starting = False
        self._queued = False
        self._wanted = False  # False: the key was released before the mic opened
        self._error: str | None = self._setup_problem()  # said as soon as app starts
        self.on_error: Callable[[str], None] = lambda _reason: None
        self.on_failed: Callable[[], None] = lambda: None  # audible cue

    @property
    def mic_on(self) -> bool:
        return self._stream is not None and self._stream.state == STATE_RECORDING

    @property
    def level(self) -> float | None:
        """Microphone loudness from 0 to 1, or None while it is off."""
        return self._stream.level if self.mic_on else None

    @property
    def connected(self) -> bool:
        """True while the microphone is on and the speech server is receiving it."""
        return self.mic_on and self._stream.connected

    @property
    def loading(self) -> bool:
        """True while the mic is on but the engine is still loading or connecting."""
        return self.mic_on and not self._stream.connected

    @property
    def engine_kind(self) -> str:
        """Active stream engine when running, otherwise configured engine."""
        if self._stream is not None:
            return getattr(self._stream, "engine_kind", SpeechStream.engine_kind)
        return self._engine_kind()

    @property
    def connecting_title(self) -> str:
        if self._stream is not None:
            if isinstance(self._stream, SpeechStream):
                return self._stream.connecting_title
            title = getattr(self._stream, "connecting_title", None)
            if isinstance(title, str):
                return title
        if self._speech is not None:
            return self._speech.connecting_title
        return SpeechStream.connecting_title

    @property
    def connecting_message(self) -> str:
        if self._stream is not None:
            if isinstance(self._stream, SpeechStream):
                return self._stream.connecting_message
            message = getattr(self._stream, "connecting_message", None)
            if isinstance(message, str):
                return message
        if self._speech is not None:
            return self._speech.connecting_message
        return SpeechStream.connecting_message

    def clear_error_if(self, expected: str | None) -> None:
        """Clear a stale setup error only when it matches ``expected``."""
        if expected is not None and self._error == expected:
            self._error = None

    @property
    def last_error(self) -> str | None:
        return self._error or (self._stream.last_error if self._stream else None)

    def toggle(self) -> None:
        """Turns the microphone off if it is on, otherwise on."""
        if self._starting:
            return
        if self.mic_on or self._queued:
            self.stop()
        else:
            self.start()

    def start(self) -> None:
        """Turns the microphone on, if it is not already.

        Turning on finishes later; a failure is reported through on_error.
        """
        self._wanted = True
        if self.mic_on or self._starting:
            return
        if self._closing:
            self._queued = True
            return
        self._queued = False
        if problem := self._setup_problem():
            self._failed(problem)
            return
        if self._setup_notice():
            self._error = None
            return
        self._starting = True
        self._error = None
        self._text_entry.activate(self._activated)

    def stop(self) -> None:
        """Turns the microphone off, also while it is still opening."""
        self._wanted = False
        self._queued = False
        if self._stream:
            self._close()

    def sync(self) -> None:
        """Notices streams that ended and releases the input method. Poll this."""
        self._sync_cleanup()
        for stream in [s for s in self._closing if self._ended(s)]:
            self._closing.remove(stream)
            if not self._stream:
                self._error = self._stream_error(stream)
        if self._stream and self._ended(self._stream):
            self._error = self._stream_error(self._stream)
            self._stream = None
        if self._queued and not self._closing:
            self.start()
        if not self._needs_input_method():
            self._text_entry.restore()

    def _needs_input_method(self) -> bool:
        if self._stream or self._closing or self._starting:
            return True
        if not self._cleanup:
            return False
        # `is True`: holding is opt-in, and off while replacement is off.
        return self._cleanup.processing or self._cleanup.holding_engine is True

    def _ended(self, stream) -> bool:
        """Stopped, and cleanup has its words: only then may the preview be let go.

        A stream can stop between two looks in one poll.
        """
        return stream.state == STATE_STOPPED and stream not in self._passages

    def _sync_cleanup(self) -> None:
        """Deliver final words before notifying cleanup of stream completion."""
        if not self._cleanup:
            return
        for stream, session in list(self._passages.items()):
            self._cleanup.drain(session)
            if stream.state == STATE_STOPPED:
                failed = bool(stream.last_error) and stream.words_confirmed is not True
                self._cleanup.finish(session, failed=failed)
                del self._passages[stream]
        self._cleanup.sync()

    def shutdown(self) -> None:
        """Releases the microphone and the input method."""
        try:
            if self._cleanup:
                self._cleanup.shutdown()
        finally:
            try:
                self.stop()
            finally:
                self._text_entry.close()

    def _close(self) -> None:
        self._stream.stop()
        session = self._passages.get(self._stream)
        if session:
            self._cleanup.release(session)
        self._closing.append(self._stream)
        self._error = self._stream_error(self._stream)  # stays on screen after release
        self._stream = None

    def _stream_error(self, stream) -> str | None:
        if isinstance(stream, SpeechStream):
            private = (
                self._cleanup is not None
                and getattr(self._cleanup, "presentation_private", False) is True
            )
            return stream.error_for(private=private)
        return stream.last_error

    def _activated(self, error: str | None) -> None:
        self._starting = False
        if not (error or self._wanted):
            return  # released while opening; sync() restores the input method
        if not error:
            session = self._cleanup.begin() if self._cleanup else None
            stream = (
                self._new_stream(session.receive) if session else self._new_stream()
            )
            if session is not None:
                stream.on_partial = session.set_draft
            if stream.start():
                self._stream = stream
                if session:
                    self._passages[stream] = session
                return
            if session:
                self._cleanup.finish(session, failed=True)
            error = stream.last_error or "The microphone did not open."
            self._text_entry.restore()
        self._failed(error)

    def _failed(self, error: str) -> None:
        self._error = error
        logger.error("Mic not turned on: %s", error)
        self.on_failed()
        self.on_error(error)
