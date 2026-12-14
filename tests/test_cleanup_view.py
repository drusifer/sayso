"""Cleanup presentation contracts retained below Qt widget bindings."""

# ruff: noqa: S101
from types import SimpleNamespace

from sayso.cleanup_view import cleanup_view


def cleanup(**changes):
    values = {
        "error": None,
        "processing": False,
        "status": "",
        "settings_error": None,
        "mode": "cleanup",
        "said": "",
        "old_text": "",
        "unsent": "",
    }
    return SimpleNamespace(**(values | changes))


def test_warning_precedes_status_without_duplicate_lines():
    state = cleanup(status="Cleanup applied.", settings_error="Cannot save settings.")
    assert cleanup_view(state).message == "Cannot save settings.\nCleanup applied."
    state.status = state.settings_error
    assert cleanup_view(state).message == "Cannot save settings."


def test_mode_command_and_recovery_fields_reach_view_unchanged():
    state = cleanup(mode="fix", said="fix x to y", old_text="x", unsent="y")
    view = cleanup_view(state)
    assert (view.mode, view.said, view.old_text, view.unsent) == (
        "fix",
        "fix x to y",
        "x",
        "y",
    )


def test_error_wins_over_working_status_and_empty_work_gets_default():
    state = cleanup(processing=True)
    assert cleanup_view(state).message == "Cleaning text…"
    state.error = "Cleanup failed."
    assert cleanup_view(state).message == "Cleanup failed."
