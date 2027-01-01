"""Parameterized sample-rate and frame-size audio capture checks (no hardware)."""

# ruff: noqa: S101
from unittest.mock import MagicMock

import pytest
from PySide6.QtGui import QGuiApplication
from PySide6.QtMultimedia import QAudioFormat, QtAudio

from sayso.system.audio import AudioCapture, AudioService, pcm_format


@pytest.fixture
def qt_app():
    return QGuiApplication.instance() or QGuiApplication([])


def _device(name="mic", *, supported=True):
    result = MagicMock()
    result.id.return_value = name.encode()
    result.description.return_value = name
    result.isNull.return_value = not bool(name)
    result.isFormatSupported.return_value = supported
    return result


def _source():
    result = MagicMock()
    result.error.return_value = QtAudio.Error.NoError
    result.start.return_value.bytesAvailable.return_value = 0
    return result


def test_pcm_format_defaults_to_24khz_and_supports_16khz():
    default = pcm_format()
    assert default.sampleRate() == 24000
    assert default.channelCount() == 1
    assert default.sampleFormat() == QAudioFormat.SampleFormat.Int16

    local = pcm_format(16000)
    assert local.sampleRate() == 16000
    assert local.channelCount() == 1
    assert local.sampleFormat() == QAudioFormat.SampleFormat.Int16


@pytest.mark.parametrize("rate", [0, -16000])
def test_pcm_format_rejects_non_positive_sample_rate(rate):
    with pytest.raises(ValueError, match="Sample rate"):
        pcm_format(rate)


def test_open_capture_supports_16khz_and_keeps_rate_across_device_change(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = _device("headset")
    formats = []

    def factory(_device, fmt):
        formats.append(fmt.sampleRate())
        return _source()

    service = AudioService(devices=devices, source_factory=factory)
    capture = service.open_capture(sample_rate=16000)
    assert formats == [16000]
    devices.defaultAudioInput.return_value = _device("laptop")
    service.refresh()
    assert formats == [16000, 16000]
    capture.kill()
    service.close()


def test_unsupported_16khz_format_raises_exact_error_message(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = _device("mic", supported=False)
    factory = MagicMock()
    service = AudioService(devices=devices, source_factory=factory)
    with pytest.raises(
        OSError, match=r"^No microphone supporting 16 kHz mono PCM16 is available\.$"
    ):
        service.open_capture(sample_rate=16000)
    factory.assert_not_called()
    service.close()


def test_null_microphone_raises_exact_16khz_error_message(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = _device("", supported=False)
    factory = MagicMock()
    service = AudioService(devices=devices, source_factory=factory)
    with pytest.raises(
        OSError, match=r"^No microphone supporting 16 kHz mono PCM16 is available\.$"
    ):
        service.open_capture(sample_rate=16000)
    factory.assert_not_called()
    service.close()


def test_unsupported_24khz_default_keeps_exact_24khz_error_message(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = _device("mic", supported=False)
    factory = MagicMock()
    service = AudioService(devices=devices, source_factory=factory)
    with pytest.raises(
        OSError, match=r"^No microphone supporting 24 kHz mono PCM16 is available\.$"
    ):
        service.open_capture()
    factory.assert_not_called()
    service.close()


def test_audio_capture_computes_80ms_frame_bytes_and_honors_override(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = _device("mic")
    native = _source()
    io = native.start.return_value
    requested = []
    available = [10000, 0]
    io.bytesAvailable.side_effect = lambda: available.pop(0) if available else 0

    def read(count):
        requested.append(count)
        return b"\x00" * count

    io.read.side_effect = read
    service = AudioService(devices=devices, source_factory=lambda *_: native)

    local = AudioCapture(service, sample_rate=16000)
    local.drain()
    assert requested == [2560]  # 80 ms @ 16 kHz PCM16
    local.kill()

    requested.clear()
    available[:] = [10000, 0]
    custom = AudioCapture(service, sample_rate=16000, frame_bytes=1024)
    custom.drain()
    assert requested == [1024]
    custom.kill()
    service.close()


def test_audio_capture_rejects_invalid_frame_bytes(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = _device("mic")
    service = AudioService(devices=devices, source_factory=lambda *_: _source())
    with pytest.raises(ValueError, match="Frame size"):
        AudioCapture(service, sample_rate=16000, frame_bytes=0)
    with pytest.raises(ValueError, match="Frame size"):
        AudioCapture(service, sample_rate=16000, frame_bytes=3)
    service.close()
