"""Thin offscreen Qt bindings; all native/service boundaries are synthetic."""

import pytest

pytest.importorskip("gi")  # Linux desktop bindings; absent on Windows

# ruff: noqa: S101
import os
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QObject
from PySide6.QtGui import QGuiApplication

from sayso.command_protocol import Command
from sayso.dictation import Dictation
from sayso.runtime import Runtime
from sayso.startup_error import StartupError
from sayso.ui.app import AppSession
from sayso.ui.application import prepare_environment, run_application


@pytest.fixture
def qt_app():
    return QGuiApplication.instance() or QGuiApplication([])


@pytest.fixture(autouse=True)
def no_real_owner_check(monkeypatch):
    monkeypatch.setattr("sayso.linux.startup.guard_owner", lambda: None)
    monkeypatch.setattr("sayso.linux.startup.desktop_preferences", lambda: None)
    instance = MagicMock()
    instance.acquire.return_value = True
    monkeypatch.setattr("sayso.system.instance.CommandServer", lambda: instance)


def runtime(hold=False):
    result = Runtime(
        dictation=MagicMock(mic_on=False, last_error=None, connected=False, level=None),
        talk_mode=MagicMock(hold=hold),
        cleanup=MagicMock(
            command_heard=False,
            error=None,
            quit_warning="",
            processing=False,
            status="",
            mode="cleanup",
            said="",
            old_text="",
            unsent="",
            enabled=False,
            models=(),
            model="",
            result="",
            diff=(),
            chosen="",
            comparison=None,
            presentation_key=1,
            presentation_private=False,
            can_choose=True,
        ),
        sounds=MagicMock(),
        audio=MagicMock(),
        notifications=MagicMock(),
    )
    result.audio.name = ""
    result.cleanup.transcript.text = ""
    result.cleanup.transcript.streamed = True
    return result


def test_output_is_plain_readonly_copyable_and_italic_flag_tracks_command(qt_app):
    resources = runtime()
    resources.cleanup.transcript.text = "<b>literal</b>"
    resources.cleanup.command_heard = True
    session = AppSession(resources, qt_app)
    window = session.window
    output = window.findChild(QObject, "outputText")
    assert output.property("readOnly")
    assert output.property("text") == "<b>literal</b>"
    assert output.property("font").italic()
    window.findChild(QObject, "copyOutput").clicked.emit()
    assert qt_app.clipboard().text() == "<b>literal</b>"
    resources.cleanup.command_heard = False
    resources.cleanup.transcript.text = ""
    session.refresh()
    assert not output.property("font").italic()
    assert not window.findChild(QObject, "copyOutput").property("visible")
    window.close()


def test_hold_button_never_opens_mic_and_shutdown_is_idempotent(qt_app):
    resources = runtime(hold=True)
    session = AppSession(resources, qt_app)
    assert not session.window.findChild(QObject, "toggleButton").property("visible")
    session.presentation.toggleMic()
    resources.dictation.stop.assert_called_once()
    resources.dictation.toggle.assert_not_called()
    session.close()
    session.close()
    resources.dictation.shutdown.assert_called_once()
    resources.talk_mode.shutdown.assert_called_once()
    resources.sounds.close.assert_called_once()
    resources.audio.close.assert_called_once()
    resources.notifications.close.assert_called_once()
    assert not session.timer.isActive()


def test_ibus_environment_removed_before_any_qt_application():
    with patch.dict(os.environ, {"QT_IM_MODULE": "ibus", "QT_IM_MODULES": "ibus"}):
        prepare_environment()
        assert "QT_IM_MODULE" not in os.environ
        assert "QT_IM_MODULES" not in os.environ


def test_existing_owner_refusal_precedes_opening_runtime(qt_app):
    factory = MagicMock()
    with (
        patch(
            "sayso.linux.startup.guard_owner",
            side_effect=RuntimeError("Quit existing app"),
        ),
        pytest.raises(RuntimeError, match="Quit existing app"),
    ):
        run_application(qt_app, factory)
    factory.assert_not_called()


def test_non_glib_dispatcher_rejected_before_desktop_actions():
    app = MagicMock()
    app.eventDispatcher().metaObject().className.return_value = "OtherDispatcher"
    factory = MagicMock()
    with pytest.raises(RuntimeError, match="GLib"):
        run_application(app, factory)
    factory.assert_not_called()


def test_window_construction_failure_releases_runtime(qt_app):
    resources = runtime()
    factory = MagicMock(return_value=resources)
    with (
        patch("sayso.ui.app.AppSession", side_effect=RuntimeError("view failed")),
        pytest.raises(RuntimeError, match="view failed"),
    ):
        run_application(qt_app, factory)
    factory.assert_called_once_with()
    resources.dictation.shutdown.assert_called_once()
    resources.talk_mode.shutdown.assert_called_once()
    resources.sounds.close.assert_called_once()
    resources.audio.close.assert_called_once()
    resources.notifications.close.assert_called_once()


def test_actual_qml_load_failure_releases_runtime_once_before_shortcuts(qt_app):
    resources = runtime()
    with (
        patch("sayso.ui.app.QQmlApplicationEngine.load", lambda *_args: None),
        pytest.raises(StartupError, match="interface"),
    ):
        run_application(qt_app, MagicMock(return_value=resources))
    resources.dictation.shutdown.assert_called_once()
    resources.talk_mode.start.assert_not_called()
    resources.audio.close.assert_called_once()


def test_cleanup_failure_still_closes_services_and_restores_signals(qt_app):
    resources = runtime()
    session = AppSession(resources, qt_app)
    with patch("sayso.system.signals.signal.signal") as register:
        session.start(show=False)
        resources.sounds.close.side_effect = RuntimeError("playback unavailable")
        with pytest.raises(RuntimeError, match="playback unavailable"):
            session.close()
        assert len(register.call_args_list) == 6
    resources.audio.close.assert_called_once()
    resources.notifications.close.assert_called_once()
    assert not session.timer.isActive()
    session.window.close()


def test_signal_and_window_quit_share_teardown(qt_app):
    resources = runtime()
    session = AppSession(resources, qt_app)
    with patch("sayso.system.signals.signal.signal") as register:
        session.start()
        callback = register.call_args_list[0].args[1]
        callback(None, None)
        session.window.close()
    resources.dictation.shutdown.assert_called_once()
    resources.talk_mode.shutdown.assert_called_once()
    assert len(register.call_args_list) == 6


def test_cleanup_notices_reset_per_passage_and_settings_warning_is_once(qt_app):
    resources = runtime()
    session = AppSession(resources, qt_app)
    resources.notifications.reset_mock()
    resources.cleanup.error = "cleanup failed"
    resources.cleanup.settings_error = "settings warning"
    session.refresh()
    resources.notifications.notify.assert_any_call("cleanup failed", "cleanup")
    resources.notifications.notify.assert_any_call(
        "settings warning", "settings", once=True
    )
    resources.cleanup.error = None
    session.refresh()
    resources.notifications.withdraw.assert_any_call("cleanup")
    resources.cleanup.command_heard = True
    resources.cleanup.transcript.text = "prompt hi"
    session.refresh()
    output = session.window.findChild(QObject, "outputText")
    assert output.property("font").italic()
    assert output.property("text") == "prompt hi"
    session.close()


def test_correction_clipboard_callback_stops_after_quit(qt_app):
    resources = runtime()
    session = AppSession(resources, qt_app)
    resources.cleanup.on_correction("  correction \n")
    assert qt_app.clipboard().text() == "  correction \n"
    session.close()
    resources.cleanup.on_correction("late")
    assert qt_app.clipboard().text() == "  correction \n"


def test_each_changed_problem_reaches_status_only_notifier(qt_app):
    resources = runtime()
    session = AppSession(resources, qt_app)
    resources.notifications.reset_mock()
    resources.dictation.last_error = "server unavailable"
    session.refresh()
    resources.dictation.last_error = "server rejected API key"
    session.refresh()
    assert resources.notifications.notify.call_count == 2
    session.close()


def test_toggle_after_a_past_problem_reports_success(qt_app):
    resources = runtime()
    session = AppSession(resources, qt_app)
    resources.dictation.last_error = "server unavailable"
    session.refresh()
    assert session.toggle_mic() is False
    resources.dictation.last_error = None
    assert session.toggle_mic() is True
    assert session.presentation.plain.state.retained_notice
    session.close()


def test_socket_commands_use_hold_and_missing_config_guards(qt_app):
    resources = runtime(hold=True)
    entry = MagicMock()
    resources.dictation = Dictation(
        MagicMock(), entry, setup_problem=lambda: "Server not set up."
    )
    session = AppSession(resources, qt_app)
    session.command(Command("toggle"))
    entry.activate.assert_not_called()
    resources.talk_mode.hold = False
    assert not session.command(Command("toggle"))
    entry.activate.assert_not_called()
    session.close()


def test_second_app_forwards_after_startup_race_without_opening_runtime(qt_app):
    instance, factory = MagicMock(), MagicMock()
    instance.acquire.return_value = False
    command = Command("show", "token")
    with patch("sayso.system.launch.send_when_ready") as forward:
        assert run_application(qt_app, factory, initial=command, instance=instance) == 0
    forward.assert_called_once_with(command)
    factory.assert_not_called()
    instance.serve.assert_not_called()
    instance.close.assert_called_once()


def test_known_startup_refusal_is_reported_instead_of_hidden(caplog):
    from sayso.ui.application import run

    message = "Quit the running SaySo before starting the source app."
    with (
        patch("PySide6.QtGui.QGuiApplication"),
        patch("sayso.ui.application.prepare_environment"),
        patch(
            "sayso.ui.application.run_application", side_effect=StartupError(message)
        ),
    ):
        assert run() == 1
    assert message in caplog.text


def test_unexpected_startup_error_reports_type_without_sensitive_body(caplog):
    from sayso.ui.application import run

    with (
        patch("PySide6.QtGui.QGuiApplication"),
        patch("sayso.ui.application.prepare_environment"),
        patch(
            "sayso.ui.application.run_application",
            side_effect=RuntimeError("secret-key and private dictation"),
        ),
    ):
        assert run() == 1
    assert "RuntimeError" in caplog.text
    assert "secret-key" not in caplog.text
    assert "private dictation" not in caplog.text
