"""Shared meter scale and production Quick cadence/theme contracts."""

# ruff: noqa: S101
import pytest
from PySide6.QtQml import QQmlExpression, qmlContext

from sayso.audio_level import meter_state
from sayso.ui.app import AppSession
from tests.quick_helpers import app, item
from tests.test_presentation import resources


@pytest.mark.parametrize(
    ("value", "rating"), [(0, "quiet"), (0.28, "low"), (0.52, "good")]
)
def test_meter_thresholds_and_one_quiet_segment(value, rating):
    shown, lit, actual = meter_state(value, 0)
    assert shown == value
    assert actual == rating
    assert lit == max(1, round(value * 20))


def test_meter_fall_off_and_separate_eighty_ms_cadence():
    core = resources()
    core.dictation.level = 1
    session = AppSession(core, app())
    session.show()
    assert session.presentation.meter["lit"] == 20
    assert item(session, "meterSegment19").property("value") == 1
    polls = core.dictation.sync.call_count
    core.dictation.level = 0
    session.meter_timer.timeout.emit()
    assert session.presentation.meter["shown"] == pytest.approx(0.96)
    assert session.presentation.meter["lit"] == 19
    assert core.dictation.sync.call_count == polls
    assert session.timer.interval() == 250
    assert session.meter_timer.interval() == 80
    core.dictation.level = None
    session.meter_timer.timeout.emit()
    assert session.presentation.meter["lit"] == 0
    assert item(session, "meterLabel").property("text") == "Mic level"
    # Offscreen has no system color-scheme override; exercise both stock themes.
    for name in ("Dark", "Light"):
        QQmlExpression(
            qmlContext(session.window),
            session.window,
            f"Material.theme = Material.{name}",
        ).evaluate()
        expression = QQmlExpression(
            qmlContext(session.window),
            session.window,
            f"Material.theme === Material.{name}",
        )
        assert expression.evaluate()[0]
        header = item(session, "appHeader")
        background = QQmlExpression(
            qmlContext(header), header, "Material.background"
        ).evaluate()[0]
        foreground = QQmlExpression(
            qmlContext(header), header, "Material.foreground"
        ).evaluate()[0]
        window_background = QQmlExpression(
            qmlContext(session.window), session.window, "Material.background"
        ).evaluate()[0]
        assert background == window_background
        assert abs(background.lightnessF() - foreground.lightnessF()) > 0.45
        helper = item(session, "holdDescription")
        assert (
            abs(background.lightnessF() - helper.property("color").lightnessF()) > 0.45
        )
    session.close()
    assert not session.meter_timer.isActive()


def test_unreachable_server_meter_and_default_microphone_update():
    core = resources()
    core.dictation.mic_on, core.dictation.connected = True, False
    core.dictation.level = 0.7
    session = AppSession(core, app())
    assert item(session, "meterLabel").property("text") == "Good level"
    core.audio.name = "Default microphone changed"
    session.refresh()
    assert item(session, "microphoneName").property("text") == core.audio.name
    session.close()
