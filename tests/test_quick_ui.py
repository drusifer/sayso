"""Production QML interactions use synthetic resources and temporary settings."""

# ruff: noqa: S101
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QObject, QPointF, Qt
from PySide6.QtGui import QFont, QFontDatabase, QGuiApplication
from PySide6.QtQml import QQmlProperty
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtTest import QTest

from sayso.comparison import Comparison, Result
from sayso.controller import state_view
from sayso.presentation import AppPresentation
from sayso.text_diff import ADDED, REMOVED, SAME
from sayso.ui.app import AppSession
from sayso.ui.comparison_model import ROLES, ComparisonModel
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


def test_initial_comparison_labels_come_from_core_waiting_rows(app, tmp_path):
    core = resources()
    models = []
    for name in ("Gemini", "Claude", "Codex", "Inkling"):
        model = MagicMock(available=True)
        model.name = name
        models.append(model)
    comparison = Comparison(models, tmp_path / "compare", primary=lambda: "Gemini")
    comparison.set_enabled(True)
    core.cleanup.comparison = comparison
    session = AppSession(core, app)
    try:
        session.show()
        app.processEvents()
        for model in models:
            assert model.name in item(session, "timingLabel-" + model.name).property(
                "text"
            )
            assert item(session, "modelTitle-" + model.name).property("visible")
            model.clean.assert_not_called()
        assert session.window.property("font").pointSizeF() >= 12
        assert item(session, "timingLabel-Gemini").property("font").pointSizeF() >= 12
        comparison._results = (
            Result(
                "Gemini",
                "scored",
                ((SAME, "SECRET"),),
                score=0.9,
                seconds=2,
                picked=True,
                response_state="success",
            ),
        )
        session.refresh()
        assert item(session, "jevValue-Gemini").property("text") == "90%"
        core.cleanup.presentation_private = True
        session.refresh()
        for model in models:
            row = item(session, "summaryRow-" + model.name)
            assert item(session, "timingLabel-" + model.name).property("text") == (
                model.name
            )
            assert item(session, "timeValue-" + model.name).property("text") == (
                "Waiting"
            )
            assert item(session, "jevValue-" + model.name).property("text") == "—"
            assert "not timed" in row.property("detail")
            assert "not judged" in row.property("detail")
        for row in session.presentation.plain.state.cleanup.comparison.results:
            assert row.score is None
            assert row.seconds is None
            assert not row.diff
            assert not row.picked
    finally:
        session.close()


def test_microphone_states_use_bundled_icons_without_theme_dependency(app):
    core = resources()
    session = AppSession(core, app)
    try:
        for on, connected, error in (
            (False, False, None),
            (True, True, None),
            (True, False, None),
            (True, False, "offline"),
        ):
            core.dictation.mic_on = on
            core.dictation.connected = connected
            core.dictation.last_error = error
            session.refresh()
            icon = item(session, "microphoneIcon")
            assert QQmlProperty.read(icon, "icon.name") == ""
            name = state_view(on, error, connected, False).icon_name
            source = QQmlProperty.read(icon, "icon.source")
            expected = state_view(on, error, connected, False)
            assert expected.listening == (on and connected)
            assert source.toLocalFile().endswith(f"/{name}.svg")
            assert QSvgRenderer(source.toLocalFile()).isValid()
            color = QQmlProperty.read(icon, "icon.color")
            assert (color.red() > 2 * color.green()) is expected.listening
    finally:
        session.close()


def test_probability_roles_use_raw_boundaries_and_keep_timing(app):
    core = resources()
    values = (None, 0.29999, 0.3, 0.69999, 0.7)
    core.cleanup.comparison = SimpleNamespace(
        enabled=True,
        results=tuple(
            Result(
                str(i),
                "",
                score=score,
                seconds=0.5,
                response_state="success",
                timing_basis="race-start elapsed",
            )
            for i, score in enumerate(values)
        ),
    )
    model = ComparisonModel()
    model.update(AppPresentation(core).state)

    def role(row, name):
        return model.data(model.index(row), Qt.UserRole + ROLES.index(name))

    assert [role(i, "scoreTone") for i in range(5)] == [
        "neutral",
        "red",
        "amber",
        "amber",
        "green",
    ]
    assert [role(i, "score") for i in range(5)] == list(values)
    assert role(0, "seconds") == 0.5
    assert role(0, "timingBasis") == "race-start elapsed"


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
            Result(
                "A",
                "★ Jev 80% · 0.1s",
                ((SAME, "first answer"),),
                score=0.8,
                picked=True,
                seconds=0.1,
                response_state="success",
            ),
            Result(
                "B",
                "12.34s",
                ((SAME, "second answer"),),
                score=0.2,
                seconds=12.34,
                response_state="success",
            ),
        ),
    )
    session = AppSession(core, app)
    session.show()
    app.processEvents()

    def left(name):
        return item(session, name).mapToScene(QPointF()).x()

    normal = session.window.property("font")
    large = QFont(normal)
    large.setPointSize(18)
    for size, font in (((1180, 870), normal), ((420, 700), large)):
        session.window.setProperty("font", font)
        session.window.resize(*size)
        QTest.qWait(20)
        for name in ("timeValue-A", "timeValue-B", "jevValue-A"):
            value = item(session, name)
            assert value.property("implicitWidth") <= value.width()
        for column in ("timingLabel", "pick", "timeValue", "timingLane", "jevScore"):
            a, b = item(session, column + "-A"), item(session, column + "-B")
            if column != "pick":  # the star follows its own model name
                assert abs(left(column + "-A") - left(column + "-B")) <= 1
            assert abs(a.width() - b.width()) <= 1
        row = item(session, "summaryRow-A")
        for column in ("pick-A", "timeValue-A", "jevScore-A"):
            part = item(session, column)
            assert left(column) + part.width() <= left("summaryRow-A") + row.width()
        assert left("timeValue-A") < left("timingLane-A")
        assert left("jevValue-A") < left("jevScore-A")
    assert "0.1s" not in item(session, "modelTitle-A").property("text")
    assert "Jev" not in item(session, "modelTitle-A").property("text")
    assert item(session, "timeValue-A").property("text") == "0.10 s"
    assert item(session, "jevValue-A").property("text") == "80%"
    session.window.setProperty("font", normal)
    session.window.resize(1180, 870)
    QTest.qWait(20)
    editor = item(session, "result-AText")
    copy_icon = item(session, "copyModel-A")
    assert QQmlProperty.read(copy_icon, "icon.name") == ""
    copy_source = QQmlProperty.read(copy_icon, "icon.source").toLocalFile()
    assert copy_source.endswith("/edit-copy-symbolic.svg")
    assert QSvgRenderer(copy_source).isValid()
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
    core.cleanup.comparison.results = (
        Result("A", "0.1s", ((SAME, "Answer"),)),
        Result("B", "Off", on=False),  # the configured models stay listed
    )
    session.refresh()
    assert item(session, "result-A") is body
    assert body.height() == before
    assert body.mapToScene(QPointF()).y() == top
    assert editor.property("textDocument").textDocument().toPlainText() == "Answer"
    session.close()


def test_long_answer_starts_at_top_and_keeps_place_until_new_passage(app):
    long = ((SAME, "line\n" * 60), (ADDED, "late change"))
    first = Result("A", "", long)
    core = resources()
    core.cleanup.comparison = SimpleNamespace(
        enabled=True, results=(first, Result("B", "Waiting"))
    )
    session = AppSession(core, app)
    try:
        session.show()
        QTest.qWait(60)
        editor = item(session, "result-AText")
        flick = item(session, "result-A").property("contentItem")
        assert editor.property("cursorPosition") == 0
        assert flick.property("contentY") == 0
        editor.select(0, 4)
        flick.setProperty("contentY", 100)
        core.cleanup.comparison.results = (first, Result("B", "", ((SAME, "done"),)))
        session.refresh()
        assert flick.property("contentY") == 100
        assert editor.property("selectedText") == "line"
        core.cleanup.presentation_key = 2  # the same words, in a new dictation
        session.refresh()
        assert flick.property("contentY") == 0
        assert not editor.property("selectedText")
    finally:
        session.close()


def test_bundled_font_is_used_by_main_diff_and_settings(app, settings_files):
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
        assert font.family() == "Arimo"
        assert font.pointSizeF() == 12
        assert font.weight() == 400
    base = session.window.property("font")
    assert not base.isVariableAxisSet(QFont.Tag.fromString("wght"))
    assert base.variableAxisValue(QFont.Tag.fromString("wdth")) == 95
    assert item(session, "status").property("font").weight() == 400
    assert item(session, "modelTitle-Gemini").property("font").weight() == 400
    document = item(session, "mainDiffText").property("textDocument").textDocument()
    assert document.defaultFont().family() == "Arimo"
    assert document.defaultFont().weight() == 400
    helper = item(session, "holdDescription").property("font")
    assert helper.family() == "Arimo"
    assert helper.weight() == 400
    header = item(session, "microphoneHeader")
    icon, title = item(session, "microphoneIcon"), item(session, "status")
    assert abs(icon.mapToScene(QPointF()).y() - title.mapToScene(QPointF()).y()) < 20
    assert header.width() < item(session, "controlsColumn").width()
    session.settings.open()
    item(session, "settingsDialog").open()
    QTest.qWait(300)
    font = item(session, "serverAddress").property("font")
    assert font.family() == "Arimo"
    assert font.weight() == 400
    session.close()


def test_arimo_faces_keep_large_size_and_safe_load_fallback(app, monkeypatch):
    from sayso.ui import app as ui_app

    original = app.font()
    try:
        large = QFont(original)
        large.setPointSizeF(18)
        app.setFont(large)
        font, _ = ui_app._appearance(app, None)
        assert font.family() == "Arimo"
        assert font.pointSizeF() == 18
        assert any("Italic" in style for style in QFontDatabase.styles("Arimo"))
        monkeypatch.setattr(QFontDatabase, "addApplicationFont", lambda _path: -1)
        assert ui_app._arimo_family.__wrapped__() is None
        monkeypatch.setattr(ui_app, "_arimo_family", lambda: None)
        fallback, _ = ui_app._appearance(app, None)
        assert fallback.family() == large.family()
        assert fallback.pointSizeF() == 18
    finally:
        app.setFont(original)


def test_native_preferences_use_pango_and_missing_schema_falls_back(monkeypatch):
    pytest.importorskip("gi", reason="Linux Pango/Gio preference adapter")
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
