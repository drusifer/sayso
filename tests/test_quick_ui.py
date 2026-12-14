"""Production QML interactions use synthetic resources and temporary settings."""

# ruff: noqa: S101
from types import SimpleNamespace

import pytest
from PySide6.QtCore import QObject, QPointF, Qt
from PySide6.QtGui import QFont, QGuiApplication
from PySide6.QtTest import QTest

from sayso.comparison import Result
from sayso.text_diff import ADDED, REMOVED, SAME
from sayso.ui.app import AppSession
from sayso.ui.settings_editor import SettingsEditor
from tests.quick_helpers import item
from tests.test_presentation import resources


@pytest.fixture
def app():
    return QGuiApplication.instance() or QGuiApplication([])


def test_real_qml_load_binds_controller_and_keeps_meter_separate(app):
    core = resources()
    core.talk_mode.start = lambda: None
    session = AppSession(core, app)
    window = session.window
    assert window.findChild(QObject, "modelChoice").property("count") == 1
    assert window.findChild(QObject, "outputText").property("text") == "words"
    assert session.timer.interval() == 250
    polls = core.dictation.sync.call_count
    core.dictation.level = 1
    session.meter_timer.timeout.emit()
    assert session.presentation.meter["lit"] == 20
    assert core.dictation.sync.call_count == polls
    session.close()
    assert not session.timer.isActive()
    assert not session.meter_timer.isActive()
    core.close.assert_called_once()
    window.close()
    QTest.qWait(1)


def test_settings_editor_keeps_one_draft_and_cancel_writes_nothing(settings_files):
    editor = SettingsEditor()
    editor.open()
    editor.setRules("draft only")
    assert editor.fields["rules"] == "draft only"
    editor.cancel()
    assert list(settings_files.iterdir()) == []


def test_literal_diff_format_selection_and_keyboard_choice(app):
    core = resources()
    core.cleanup.diff = (
        (SAME, "<script>literal</script> "),
        (REMOVED, "old"),
        (ADDED, "new"),
    )
    session = AppSession(core, app)
    session.show()
    editor = item(session, "mainDiffText")
    document = editor.property("textDocument").textDocument()
    assert document.toPlainText() == "<script>literal</script> oldnew"
    cursor = document.find("old")
    assert cursor.charFormat().fontStrikeOut()
    editor.select(0, 7)
    selected = editor.property("selectedText")
    session.refresh()
    assert editor.property("selectedText") == selected
    editor.deselect()
    editor.forceActiveFocus()
    QTest.keyClick(session.window, Qt.Key_Return)
    core.cleanup.choose.assert_called_once_with("", "<script>literal</script> new")
    session.close()


def test_comparison_delegates_and_selection_survive_updates_and_reordering(app):
    core = resources()
    core.cleanup.comparison = SimpleNamespace(
        enabled=True,
        results=(
            Result("A", "0.1s", ((SAME, "first answer"),)),
            Result("B", "0.2s", ((SAME, "second answer"),)),
        ),
    )
    session = AppSession(core, app)
    session.show()
    editor = item(session, "result-AText")
    editor.select(0, 5)
    selected = editor.property("selectedText")
    core.cleanup.status = "Status changed"
    session.refresh()
    assert item(session, "result-AText") is editor
    assert editor.property("selectedText") == selected
    core.cleanup.comparison.results = tuple(reversed(core.cleanup.comparison.results))
    session.refresh()
    assert session.presentation.comparisons.rowCount() == 2
    assert item(session, "result-AText") is editor
    assert editor.property("selectedText") == selected
    session.close()


def test_load_failure_does_not_start_shortcuts_and_leaves_cleanup_to_owner(
    app, tmp_path
):
    core = resources()
    with pytest.raises(RuntimeError, match="interface"):
        AppSession(core, app, qml_path=tmp_path / "missing.qml")
    core.close.assert_not_called()
    core.talk_mode.start.assert_not_called()


def test_diff_drag_selects_without_choice_but_click_chooses(app):
    core = resources()
    core.cleanup.diff = ((SAME, "An answer with several words to select."),)
    session = AppSession(core, app)
    session.show()
    view = item(session, "mainDiff")
    editor = item(session, "mainDiffText")
    scroll = item(session, "mainScroll").property("contentItem")
    scroll.setProperty("contentY", max(0, view.mapToScene(QPointF(0, 0)).y() - 120))
    app.processEvents()
    start = editor.mapToScene(QPointF(16, 20)).toPoint()
    end = start + QPointF(130, 0).toPoint()
    QTest.mousePress(session.window, Qt.LeftButton, pos=start)
    QTest.mouseMove(session.window, end, delay=20)
    QTest.mouseRelease(session.window, Qt.LeftButton, pos=end)
    assert editor.property("selectedText")
    core.cleanup.choose.assert_not_called()
    editor.deselect()
    QTest.mouseClick(session.window, Qt.LeftButton, pos=start)
    core.cleanup.choose.assert_called_once()
    session.close()


def test_enabled_waiting_box_keeps_body_and_selection_when_answer_arrives(app):
    core = resources()
    core.cleanup.comparison = SimpleNamespace(
        enabled=True,
        results=(Result("A", "Waiting for dictation"), Result("B", "Off", on=False)),
    )
    session = AppSession(core, app)
    session.show()
    body = item(session, "result-A")
    editor = item(session, "result-AText")
    assert body.property("visible")
    assert editor.property("placeholderText") == "Waiting for dictation"
    before = body.height()
    top = body.mapToScene(QPointF()).y()
    assert not item(session, "result-B").property("visible")
    core.cleanup.comparison.results = (Result("A", "0.1s", ((SAME, "Answer"),)),)
    session.refresh()
    assert item(session, "result-A") is body
    assert body.height() == before
    assert body.mapToScene(QPointF()).y() == top
    assert editor.property("textDocument").textDocument().toPlainText() == "Answer"
    session.close()


def test_native_font_is_used_by_main_diff_and_settings(app, settings_files):
    core = resources()
    sample = "All right, let's keep this open and try it with the desktop font."
    core.talk_mode.hold = True
    core.cleanup.said = core.cleanup.old_text = core.cleanup.unsent = ""
    core.cleanup.result = ""
    core.cleanup.diff = ()
    core.cleanup.transcript.text = sample
    core.cleanup.models = ("Best (Jev)", "Claude", "Codex")
    core.cleanup.model = "Best (Jev)"
    core.cleanup.comparison = SimpleNamespace(
        enabled=True,
        results=(
            Result("Gemini", "0.3s", ((SAME, sample),)),
            Result("Claude", "0.4s", ((SAME, sample),)),
        ),
    )
    core.cleanup.status = "Cleanup applied."
    core.cleanup.unsent = "A correction kept for recovery."
    preferences = (
        {
            "family": "Noto Sans",
            "size": 12,
            "absolute": False,
            "weight": 700,
            "italic": False,
            "oblique": False,
            "variations": "wght=700,wdth=95",
        },
        "#c88800",
    )
    session = AppSession(core, app, preferences=preferences)
    session.window.setWidth(1000)
    session.window.setHeight(740)
    session.show()
    QTest.qWait(80)
    for name in ("holdSwitch", "modelChoice", "outputText", "mainDiffText"):
        font = item(session, name).property("font")
        assert font.family() == "Noto Sans"
        assert font.pointSizeF() == 12
        assert font.weight() == 400
    base = session.window.property("font")
    assert not base.isVariableAxisSet(QFont.Tag.fromString("wght"))
    assert base.variableAxisValue(QFont.Tag.fromString("wdth")) == 95
    assert item(session, "status").property("font").weight() == 400
    assert item(session, "modelTitle-Gemini").property("font").weight() == 400
    document = item(session, "mainDiffText").property("textDocument").textDocument()
    assert document.defaultFont().family() == "Noto Sans"
    assert document.defaultFont().weight() == 400
    helper = item(session, "holdDescription").property("font")
    assert helper.family() == "Noto Sans"
    assert helper.weight() == 400
    header = item(session, "microphoneHeader")
    icon, title = item(session, "microphoneIcon"), item(session, "status")
    assert abs(icon.mapToScene(QPointF()).y() - title.mapToScene(QPointF()).y()) < 20
    assert header.width() < item(session, "controlsColumn").width()
    session.settings.open()
    item(session, "settingsDialog").open()
    QTest.qWait(300)
    font = item(session, "serverAddress").property("font")
    assert font.family() == "Noto Sans"
    assert font.weight() == 400
    session.close()


def test_native_preferences_use_pango_and_missing_schema_falls_back(monkeypatch):
    from unittest.mock import MagicMock

    from sayso.linux import startup

    source = MagicMock()
    schema = source.lookup.return_value
    settings = MagicMock()
    settings.get_string.side_effect = lambda key: {
        "font-name": "Noto Sans Bold 12 @wght=700",
        "accent-color": "yellow",
    }[key]
    monkeypatch.setattr(startup.Gio.SettingsSchemaSource, "get_default", lambda: source)
    monkeypatch.setattr(startup.Gio.Settings, "new_full", lambda *_args: settings)
    font, color = startup.desktop_preferences()
    assert (font["family"], font["size"], font["weight"]) == ("Noto Sans", 12, 700)
    assert font["variations"] == "wght=700"
    assert color == startup.ACCENTS["yellow"]
    schema.has_key.assert_called_once_with("accent-color")
    source.lookup.return_value = None
    settings.reset_mock()
    assert startup.desktop_preferences() is None
    settings.get_string.assert_not_called()
