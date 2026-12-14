"""Production Material controls fit real text at narrow/wide, large-font DPR2."""

# ruff: noqa: S101
import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    ("width", "points", "height"),
    [
        (420, 12, 1000),
        (1180, 12, 1000),
        (1180, 12, 840),
        (420, 18, 1000),
        (1180, 18, 1000),
        (1000, 12, 740),
        (1000, 18, 740),
        (840, 12, 640),
        (840, 18, 640),
    ],
)
def test_preferences_text_and_dropdown_fit(width, points, height):
    script = """
import sys
from types import SimpleNamespace
from PySide6.QtCore import QObject, QPointF, Qt
from PySide6.QtGui import QFont, QFontMetricsF, QGuiApplication
from PySide6.QtQml import QQmlExpression, QQmlProperty, qmlContext
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtTest import QTest
from sayso.ui.app import AppSession
from sayso.comparison import Result
from sayso.text_diff import SAME
from tests.quick_helpers import item
from tests.test_presentation import resources
app = QGuiApplication([])
core = resources()
core.talk_mode.hold = True
core.cleanup.said = core.cleanup.old_text = core.cleanup.unsent = ""
core.cleanup.result, core.cleanup.diff = "", ()
core.cleanup.status = ("No edits needed." + chr(10)
                       + "Jev picked Gemini, Claude, Codex.")
core.cleanup.models = ("Best (Jev)", "Claude")
core.cleanup.model = "Best (Jev)"
core.cleanup.comparison = SimpleNamespace(enabled=True, results=(
    Result("Gemini", "0.1s", ((SAME, "First answer"),)),
    Result("Claude", "0.3s", ((SAME, "A longer answer " * 30),)),
    Result("Codex", "0.2s", ((SAME, "Short answer"),)),
    Result("Inkling", "0.4s", ((SAME, "Another answer"),), picked=True),
))
session = AppSession(core, app)
window = session.window
weight = QFont.Normal if int(sys.argv[2]) == 12 else QFont.Bold
window.setProperty("font", QFont("Noto Sans", int(sys.argv[2]), weight))
window.setWidth(int(sys.argv[1]))
window.setHeight(int(sys.argv[3]))
session.show()
QTest.qWait(60)
assert QQuickStyle.name() == "Material"
assert window.devicePixelRatio() == 2
if int(sys.argv[2]) == 12 and int(sys.argv[1]) >= 1000:
    for name in ("mainScroll", "answerScroll"):
        pane = item(session, name)
        assert pane.property("contentHeight") <= pane.property("availableHeight") + 1, (
            name, pane.property("contentHeight"), pane.property("availableHeight"))
for name in ("holdDescription", "compareDescription", "status"):
    label = window.findChild(QObject, name)
    assert label.height() >= label.property("contentHeight") - 1, name
    assert label.width() >= label.property("contentWidth") - 1, name
combo = window.findChild(QObject, "modelChoice")
assert combo.property("count") == 2
content = combo.property("contentItem")
assert content.width() >= content.property("contentWidth") - 1, (
    combo.width(), combo.property("implicitWidth"), content.width(),
    content.property("contentWidth"), item(session, "modelRow").property("columns"))
combo.forceActiveFocus()
QTest.keyClick(window, Qt.Key_Space)
QTest.qWait(300)
assert QQmlProperty(combo, "popup.visible").read()
QTest.keyClick(window, Qt.Key_Home)
QTest.keyClick(window, Qt.Key_Down)
QTest.keyClick(window, Qt.Key_Return)
QTest.keyClick(window, Qt.Key_Escape)
QTest.qWait(300)
core.cleanup.set_model.assert_called_with("Claude")
assert not QQmlProperty(combo, "popup.visible").read()
hold = window.findChild(QObject, "holdSwitch")
hold.forceActiveFocus()
QTest.keyClick(window, Qt.Key_Space)
core.talk_mode.set_hold.assert_called_once_with(False)
scroll = window.findChild(QObject, "mainScroll")
assert QQmlProperty(scroll, "contentWidth").read() <= scroll.width()
names = ("Gemini", "Claude", "Codex", "Inkling")
cards = [item(session, "comparison-" + name) for name in names]
assert max(card.width() for card in cards) - min(card.width() for card in cards) <= 1
for left, right in zip(cards[::2], cards[1::2]):
    if int(sys.argv[1]) >= 900:
        assert abs(left.mapToScene(left.boundingRect().topLeft()).y()
                   - right.mapToScene(right.boundingRect().topLeft()).y()) <= 1
    assert left.width() <= scroll.width()
for card in cards:
    name = card.property("resultId")
    assert card.metaObject().indexOfProperty("title") == -1
    toggle = item(session, "modelToggle-" + name)
    label = item(session, "modelTitle-" + name)
    assert label.property("text").count(name) == 1
    metrics = QFontMetricsF(label.property("font"))
    assert metrics.horizontalAdvance(name) <= label.width()
    origin = card.mapToScene(card.boundingRect().topLeft())
    assert origin.x() >= 0 and origin.x() + card.width() <= window.width() + 1
if int(sys.argv[1]) >= 900:
    assert 360 <= item(session, "controlsColumn").width() <= 420
active = [item(session, "result-" + name) for name in ("Claude", "Codex", "Inkling")]
heights = [view.height() for view in active]
assert max(heights) - min(heights) <= 1
def check_label_border_gap(label, editor, header):
    background = editor.property("background")
    top = background.mapToScene(QPointF()).y()
    bottom = label.mapToScene(QPointF(0, label.height())).y()
    gap = top - bottom
    assert 4 <= gap <= 6, (gap, header.height(), label.height(),
                          editor.property("topInset"))
check_label_border_gap(item(session, "modelTitle-Claude"),
                       item(session, "result-ClaudeText"),
                       item(session, "modelHeader-Claude"))
output_header = item(session, "outputHeader")
output_label = next(child for child in output_header.childItems()
                    if child.property("text") == "Output text")
check_label_border_gap(output_label, item(session, "outputText"), output_header)
results = core.cleanup.comparison.results
core.cleanup.comparison.results = tuple(
    Result(row.name, "Waiting for dictation" if row.on else "Off", on=row.on)
    for row in results)
session.refresh()
for name in ("Claude", "Codex", "Inkling"):
    body = item(session, "result-" + name)
    assert body.property("visible") and abs(body.height() - heights[0]) <= 1
    assert item(session, "result-" + name + "Text").property("placeholderText")
check_label_border_gap(item(session, "modelTitle-Claude"),
                       item(session, "result-ClaudeText"),
                       item(session, "modelHeader-Claude"))
core.cleanup.comparison.results = results
core.cleanup.status = "Recovery notice: " + "Keep this correction safe. " * 20
core.cleanup.unsent = "Recovery correction"
session.refresh()
helper = item(session, "holdDescription")
helper_size = QFontMetricsF(helper.property("font")).height()
control_size = QFontMetricsF(hold.property("font")).height()
assert helper_size < control_size
status = item(session, "cleanupStatus")
copy = item(session, "copyCleaned")
output = item(session, "outputText")
assert status.mapToScene(QPointF()).y() < output.mapToScene(QPointF()).y()
assert copy.mapToScene(QPointF()).y() < output.mapToScene(QPointF()).y()
flick = scroll.property("contentItem")
assert scroll.property("contentHeight") >= item(session, "controlsColumn").height()
if scroll.property("contentHeight") > scroll.property("availableHeight"):
    assert QQmlExpression(qmlContext(scroll), scroll,
                         "ScrollBar.vertical.visible").evaluate()[0]
answer_y = cards[1].mapToScene(QPointF()).y()
origin = scroll.mapToScene(QPointF()).y()
target = copy.mapToScene(QPointF()).y() - origin - 20
flick.setProperty("contentY", max(0, min(target,
    flick.property("contentHeight") - flick.property("height"))))
app.processEvents()
y = copy.mapToScene(QPointF()).y()
assert origin <= y and y + copy.height() <= origin + scroll.height() + 1
assert cards[1].mapToScene(QPointF()).y() == answer_y
session.close()
window.close()
"""
    env = dict(
        os.environ,
        QT_QPA_PLATFORM="offscreen",
        QT_SCALE_FACTOR="2",
        QSG_RHI_BACKEND="software",
    )
    result = subprocess.run(
        [sys.executable, "-c", script, str(width), str(points), str(height)],
        capture_output=True,
        text=True,
        env=env,
        timeout=15,
    )
    assert result.returncode == 0, result.stderr
    for error in ("ReferenceError", "TypeError", "Binding loop", "Unable to assign"):
        assert error not in result.stderr
