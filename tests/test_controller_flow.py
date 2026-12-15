"""Shared controller entry points preserve real dictation/cleanup privacy rules."""

import pytest

pytest.importorskip("gi")  # Linux desktop bindings; absent on Windows

# pytest assertions express expectations, not application validation.
# ruff: noqa: S101

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from sayso.controller import DictationController
from sayso.dictation import Dictation
from sayso.stt_stream import STATE_STOPPED
from tests.test_dictation import fake_stream
from tests.test_fix_uat import Desk


@pytest.fixture(autouse=True)
def no_native_processes(monkeypatch):
    """A failed flow assertion must not expose the owner's restoration helper."""

    def refuse(*args, **kwargs):
        pytest.fail("Controller flow fixtures must never spawn native processes")

    monkeypatch.setattr("sayso.linux.ibus_engine.subprocess.Popen", refuse)


def close_controller(controller):
    # The synthetic IBus factory is not an actual process-owned engine. Never
    # launch the restoration helper against the owner's real bus from a fixture.
    with patch("sayso.linux.ibus_engine.subprocess.Popen"):
        controller.shutdown()


def test_command_without_server_never_activates_input_or_capture():
    entry, capture = MagicMock(), MagicMock()
    dictation = Dictation(capture, entry, setup_problem=lambda: "Set STT_SERVER_URL.")
    changes = []
    controller = DictationController(
        dictation, SimpleNamespace(hold=False), lambda *args: changes.append(args)
    )
    controller.toggle()
    assert not dictation.mic_on
    entry.activate.assert_not_called()
    capture.assert_not_called()
    assert changes[-1][2] == "Set STT_SERVER_URL."


def test_shared_poll_waits_for_previous_stream_and_honors_cancelled_restart():
    streams = []
    entry = MagicMock()
    entry.activate.side_effect = lambda done: done(None)

    def capture():
        stream = fake_stream()
        streams.append(stream)
        return stream

    dictation = Dictation(capture, entry)
    controller = DictationController(
        dictation, SimpleNamespace(hold=False), lambda *a: None
    )
    controller.toggle()  # start
    controller.toggle()  # closing
    controller.toggle()  # queued restart
    controller.toggle()  # cancel while closing
    streams[0].state = STATE_STOPPED
    controller.refresh()
    assert len(streams) == 1
    assert not dictation.mic_on
    entry.restore.assert_called()


def test_private_words_drained_by_shared_poll_are_never_displayed_or_modeled(
    tmp_path, monkeypatch
):
    monkeypatch.setattr("tests.test_fix_uat.Stream.connected", True, raising=False)
    desk = Desk(tmp_path)
    controller = DictationController(
        desk.dictation, SimpleNamespace(hold=False), lambda *a: None
    )
    controller.toggle()
    desk.field._sensitive = True
    desk.stream.receive("secret password ")
    controller.refresh()
    controller.toggle()
    controller.refresh()
    assert desk.control.transcript.text == ""
    assert desk.jobs == []
    desk.cleaner.clean.assert_not_called()
    assert "secret password " in desk.entered  # typed, never retained
    close_controller(controller)


def test_late_model_answer_after_quit_never_returns_to_ui_or_field(
    tmp_path, monkeypatch
):
    monkeypatch.setattr("tests.test_fix_uat.Stream.connected", True, raising=False)
    desk = Desk(tmp_path)
    controller = DictationController(
        desk.dictation, SimpleNamespace(hold=False), lambda *a: None
    )
    controller.toggle()
    desk.stream.receive("hello ")
    controller.toggle()
    assert len(desk.jobs) == 1
    desk.cleaner.clean.return_value = "Late answer."
    close_controller(controller)
    desk.jobs.pop()()
    assert not controller.refresh()
    assert "Late answer." not in desk.entered
    assert desk.control.result == ""
