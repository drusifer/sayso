"""Toolkit-free action/state contracts shared by the GTK and Qt shells."""

# pytest assertions express expectations, not application validation.
# ruff: noqa: S101

from unittest.mock import MagicMock

from sayso.controller import DictationController, state_view


def test_hold_toggle_can_stop_but_never_open_the_mic():
    dictation = MagicMock(mic_on=False, connected=False, last_error=None)
    mode = MagicMock(hold=True)
    controller = DictationController(dictation, mode, lambda *args: None)
    assert not controller.toggle_enabled
    controller.toggle()
    dictation.stop.assert_called_once()
    dictation.toggle.assert_not_called()


def test_refresh_drains_final_words_and_only_reports_state_changes():
    dictation = MagicMock(mic_on=False, connected=False, last_error=None)
    changes = []
    controller = DictationController(
        dictation, MagicMock(hold=False), lambda *args: changes.append(args)
    )
    controller.refresh()
    controller.refresh()
    dictation.mic_on = True
    controller.refresh()
    assert changes == [(None, False, None, False), (False, True, None, False)]
    assert dictation.sync.call_count == 3


def test_state_never_claims_mic_on_before_server_is_receiving():
    view = state_view(True, None, False, False)
    assert view.title == "Connecting…"
    view = state_view(True, "Server unavailable", False, True)
    assert view.title == "Not connected"
    assert view.hint == "Your words are not being typed. Retrying…"
    assert view.toggle_visible
    assert not state_view(False, None, False, True).toggle_visible


def test_shutdown_releases_shortcut_even_when_dictation_raises():
    dictation = MagicMock()
    mode = MagicMock()
    dictation.shutdown.side_effect = RuntimeError("private diagnostics")
    controller = DictationController(dictation, mode, lambda *args: None)
    controller.shutdown()
    controller.shutdown()
    dictation.shutdown.assert_called_once()
    mode.shutdown.assert_called_once()
    assert not controller.refresh()
