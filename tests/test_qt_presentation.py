"""The thin QObject contract binds QML without running an app or services."""

# ruff: noqa: S101
import subprocess
import sys

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlComponent, QQmlEngine
from PySide6.QtTest import QSignalSpy

from sayso.ui.presentation import QtAppPresentation
from tests.test_presentation import resources


def test_neutral_presenter_import_has_no_qt_or_gi_dependency():
    script = """
import builtins
original = builtins.__import__
def guarded(name, *args, **kwargs):
    if name.split('.')[0] in ('PySide6', 'gi'):
        raise AssertionError(name)
    return original(name, *args, **kwargs)
builtins.__import__ = guarded
from sayso.presentation import AppPresentation
"""
    result = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, timeout=5
    )
    assert result.returncode == 0, result.stderr.decode()


def test_qml_binding_notifies_only_for_changed_state_and_slots_use_plain_actions():
    app = QGuiApplication.instance() or QGuiApplication([])
    core = resources()
    adapter = QtAppPresentation(core)
    spy = QSignalSpy(adapter.stateChanged)
    engine = QQmlEngine()
    engine.rootContext().setContextProperty("presentation", adapter)
    component = QQmlComponent(engine)
    component.setData(
        b"""import QtQml
QtObject {
    property string title: presentation.state.microphone.title
    property string transcript: presentation.state.transcript
    function hold() { presentation.setHold(true) }
}""",
        "",
    )
    view = component.create()
    assert view is not None, [error.toString() for error in component.errors()]
    adapter.refresh()
    assert spy.count() == 1
    assert adapter.state["cleanup"]["models"] == ["A"]
    assert adapter.state["cleanup"]["diff"] == [["+", "answer"]]
    adapter.refresh()
    assert spy.count() == 1
    core.dictation.mic_on = True
    core.dictation.connected = True
    adapter.refresh()
    assert view.property("title") == "Mic on"
    assert spy.count() == 2
    view.hold()
    core.talk_mode.set_hold.assert_called_once_with(True)
    adapter.copyResult("", adapter.plain.state.revision)
    assert app.clipboard().text() == "answer"
    core.cleanup.presentation_key = 2
    app.clipboard().setText("unchanged")
    adapter.copyResult("", adapter.plain.state.revision)
    assert app.clipboard().text() == "unchanged"
    core.cleanup.presentation_private = True
    adapter.copyRecovery("old", adapter.plain.state.revision)
    assert view.property("transcript") == ""
    assert adapter.state["cleanup"]["copy_text"] == ""
    adapter.chooseResult("", adapter.plain.state.revision)
    assert app.clipboard().text() == "unchanged"
    core.cleanup.presentation_private = False
    core.cleanup.presentation_key = 3
    adapter.refresh()
    assert view.property("transcript") == "words"
    assert adapter.timer.interval() == 250
    assert adapter.meter_timer.interval() == 80
    adapter.close()
    assert adapter.state["transcript"] == ""
    assert not adapter.timer.isActive()
    assert not adapter.meter_timer.isActive()
    adapter.toggleMic()
    adapter.copyResult("", adapter.plain.state.revision)
    adapter.copyRecovery("output", adapter.plain.state.revision)
    adapter.chooseResult("", adapter.plain.state.revision)
    core.cleanup.on_correction("late private correction")
    assert view.property("transcript") == ""
    assert app.clipboard().text() == "unchanged"
    core.cleanup.choose.assert_not_called()
    core.dictation.toggle.assert_not_called()
    core.close.assert_called_once()
    view.deleteLater()
