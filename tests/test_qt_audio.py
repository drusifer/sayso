"""Audio adapter contracts with synthetic devices and QIODevice; no mic opens."""

# ruff: noqa: S101
import threading
from unittest.mock import MagicMock

import pytest
from PySide6.QtGui import QGuiApplication
from PySide6.QtMultimedia import QtAudio

from sayso.system.audio import AudioService


@pytest.fixture
def qt_app():
    return QGuiApplication.instance() or QGuiApplication([])


def device(name):
    result = MagicMock()
    result.id.return_value = name.encode()
    result.description.return_value = name
    result.isNull.return_value = not bool(name)
    result.isFormatSupported.return_value = True
    return result


def source():
    result = MagicMock()
    result.error.return_value = QtAudio.Error.NoError
    result.start.return_value.bytesAvailable.return_value = 0
    return result


def test_default_device_change_reopens_on_owner_thread_and_updates_name(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = device("headset")
    sources = []

    def factory(_device, _format):
        sources.append(source())
        return sources[-1]

    service = AudioService(devices=devices, source_factory=factory)
    capture = service.open_capture()
    assert service.name == "headset"
    devices.defaultAudioInput.return_value = device("laptop")
    service.refresh()
    assert service.name == "laptop"
    assert len(sources) == 2
    sources[0].stop.assert_called_once()
    capture.kill()
    service.close()


def test_worker_kill_unblocks_read_before_owner_processes_stop(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = device("mic")
    native = source()
    service = AudioService(devices=devices, source_factory=lambda *_: native)
    capture = service.open_capture()
    worker = threading.Thread(target=capture.kill)
    worker.start()
    worker.join(0.5)
    assert not worker.is_alive()
    assert capture.read(3840) == b""
    for _ in range(3):
        qt_app.processEvents()
    native.stop.assert_called_once()
    service.close()


def test_missing_default_device_fails_without_opening_hardware(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = device("")
    factory = MagicMock()
    service = AudioService(devices=devices, source_factory=factory)
    with pytest.raises(OSError, match="microphone"):
        service.open_capture()
    factory.assert_not_called()
    service.close()


def test_ready_read_copies_bounded_chunks_and_restart_discards_samples(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = device("mic")
    native = source()
    io = native.start.return_value
    available = [4, 0]
    io.bytesAvailable.side_effect = lambda: available.pop(0) if available else 0
    io.read.return_value = b"abcd"
    service = AudioService(devices=devices, source_factory=lambda *_: native)
    capture = service.open_capture()
    capture.drain()
    assert capture.read(3840) == b"abcd"
    capture.buffer.feed(b"stale")
    capture.kill()
    assert capture.read(3840) == b""
    service.close()


def test_worker_stop_closes_native_source_only_on_owner_thread(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = device("mic")
    native = source()
    stopped_on = []
    native.stop.side_effect = lambda: stopped_on.append(threading.get_ident())
    service = AudioService(devices=devices, source_factory=lambda *_: native)
    capture = service.open_capture()
    owner = threading.get_ident()
    worker = threading.Thread(target=capture.kill)
    worker.start()
    worker.join(0.5)
    assert not worker.is_alive()
    assert capture.read(3840) == b""
    assert stopped_on == []
    qt_app.processEvents()
    assert stopped_on == [owner]
    service.close()


def test_device_removed_mid_capture_closes_reader_and_old_source(qt_app):
    devices = MagicMock()
    devices.defaultAudioInput.return_value = device("mic")
    native = source()
    factory = MagicMock(return_value=native)
    service = AudioService(devices=devices, source_factory=factory)
    capture = service.open_capture()
    capture.buffer.feed(b"stale audio")
    devices.defaultAudioInput.return_value = device("")
    service.refresh()
    assert service.name == ""
    assert capture.read(3840) == b""
    native.stop.assert_called_once()
    assert factory.call_count == 1
    service.close()
