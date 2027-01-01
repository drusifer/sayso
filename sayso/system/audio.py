"""Qt microphone capture; hardware calls stay on the owning main thread."""

from PySide6.QtCore import QObject, QTimer, Signal, Slot
from PySide6.QtMultimedia import QAudioFormat, QAudioSource, QMediaDevices, QtAudio

from sayso.capture_buffer import CAPACITY, CaptureBuffer
from sayso.stt_stream import SAMPLE_RATE


def _check_sample_rate(sample_rate: int) -> int:
    if sample_rate <= 0:
        raise ValueError("Sample rate must be positive.")
    return sample_rate


def _default_frame_bytes(sample_rate: int) -> int:
    # 80 ms PCM16 chunk matching StreamingSTT framing at 24 kHz (3840 bytes)
    # and 16 kHz (2560 bytes).
    return max(2, (sample_rate * 80 // 1000) * 2)


def _unsupported_mic_message(sample_rate: int) -> str:
    rate = (
        f"{sample_rate // 1000}"
        if sample_rate % 1000 == 0
        else f"{sample_rate / 1000:g}"
    )
    return f"No microphone supporting {rate} kHz mono PCM16 is available."


def pcm_format(sample_rate: int = SAMPLE_RATE) -> QAudioFormat:
    rate = _check_sample_rate(sample_rate)
    format_ = QAudioFormat()
    format_.setSampleRate(rate)
    format_.setChannelCount(1)
    format_.setSampleFormat(QAudioFormat.SampleFormat.Int16)
    return format_


class AudioCapture(QObject):
    """Popen-shaped reader for speech streams; kill never waits on the UI thread."""

    stop_requested = Signal()

    def __init__(
        self,
        service,
        sample_rate: int = SAMPLE_RATE,
        frame_bytes: int | None = None,
    ) -> None:
        super().__init__(service)
        self._sample_rate = _check_sample_rate(sample_rate)
        resolved = (
            _default_frame_bytes(self._sample_rate)
            if frame_bytes is None
            else frame_bytes
        )
        if resolved <= 0 or resolved % 2 != 0:
            raise ValueError("Frame size must be a positive even byte count.")
        self._frame_bytes = resolved
        self.buffer = CaptureBuffer()
        self._service = service
        self._source = self._io = None
        self.stop_requested.connect(self.stop_source)
        self.change_device(service.device)

    def change_device(self, device) -> None:
        self.stop_source()
        self.buffer.clear()
        if self.buffer.closed:
            return
        format_ = pcm_format(self._sample_rate)
        if device.isNull() or not device.isFormatSupported(format_):
            self.buffer.close()
            raise OSError(_unsupported_mic_message(self._sample_rate))
        self._source = self._service.source_factory(device, format_)
        self._source.setBufferSize(CAPACITY)
        self._io = self._source.start()
        if self._io is None or self._source.error() != QtAudio.Error.NoError:
            self.buffer.close()
            self.stop_source()
            raise OSError("The microphone could not be opened.")
        self._io.readyRead.connect(self.drain)

    @Slot()
    def drain(self) -> None:
        # Bound each allocation and callback; let Qt process Quit/device changes
        # even when a backend reports a much larger burst of available audio.
        for _ in range(32):
            if self._io is None or self.buffer.closed:
                return
            count = min(self._frame_bytes, self._io.bytesAvailable())
            if count <= 0:
                return
            data = bytes(self._io.read(count))
            if not data:
                return
            self.buffer.feed(data)
        QTimer.singleShot(0, self.drain)

    def check(self) -> None:
        """End a capture whose source failed.

        Polled: PySide cannot pass `stateChanged`'s argument to Python.
        """
        if self._source and self._source.error() != QtAudio.Error.NoError:
            self.kill()

    def read(self, size: int) -> bytes:
        return self.buffer.read(size)

    def kill(self) -> None:
        self.buffer.close()
        self.stop_requested.emit()

    def wait(self) -> int:
        # A closed buffer already unblocks stream readers. Waiting for a queued
        # owner-thread stop here would deadlock Quit on that same thread.
        return 0

    @Slot()
    def stop_source(self) -> None:
        source, self._source = self._source, None
        self._io = None
        if source is not None:
            source.stop()
            source.deleteLater()


class AudioService(QObject):
    """Track the system default input and reopen active sources on a change."""

    def __init__(self, *, devices=None, source_factory=None) -> None:
        super().__init__()
        self.devices = devices if devices is not None else QMediaDevices(self)
        self.source_factory = source_factory or (
            lambda device, format_: QAudioSource(device, format_, self)
        )
        self.device = self.devices.defaultAudioInput()
        self.name = self.device.description() if not self.device.isNull() else ""
        self._captures = []
        self._closed = False
        self.devices.audioInputsChanged.connect(self.refresh)
        self._timer = QTimer(self)
        self._timer.setInterval(2000)
        self._timer.timeout.connect(self.refresh)
        self._timer.start()

    def open_capture(self, sample_rate: int = SAMPLE_RATE) -> AudioCapture:
        if self._closed:
            raise OSError("Microphone capture is closed.")
        self.refresh()
        capture = AudioCapture(self, sample_rate=sample_rate)
        self._captures.append(capture)
        return capture

    def refresh(self) -> None:
        if self._closed:
            return
        device = self.devices.defaultAudioInput()
        changed = device.id() != self.device.id()
        self.device = device
        self.name = device.description() if not device.isNull() else ""
        live = []
        for capture in self._captures:
            capture.check()
            if capture.buffer.closed:
                capture.stop_source()
                capture.deleteLater()
                continue
            live.append(capture)
            if changed:
                try:
                    capture.change_device(device)
                except OSError:
                    capture.kill()
        self._captures = live

    def close(self) -> None:
        self._closed = True
        self._timer.stop()
        for capture in self._captures:
            capture.kill()
        self._captures.clear()
