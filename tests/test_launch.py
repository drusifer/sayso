"""Background startup never opens a real app in these tests."""

# ruff: noqa: S101
import sys
from unittest.mock import MagicMock

import pytest

from sayso.command_protocol import Command
from sayso.system.launch import DETACHED, launch


def test_on_windows_the_app_starts_windowless_and_detached(monkeypatch):
    monkeypatch.setattr("sayso.system.launch.WINDOWS", True)
    monkeypatch.setattr(sys, "argv", ["main.py"])
    monkeypatch.setattr("sayso.system.launch.windowless_python", lambda: "pythonw")
    spawn = MagicMock()
    launch(Command("toggle"), spawn=spawn, send=lambda *a, **kw: True)
    assert spawn.call_args.args[0] == [
        "pythonw",
        "-P",
        "-m",
        "sayso.main",
        "--background",
    ]
    assert spawn.call_args.kwargs["creationflags"] == DETACHED
    assert "start_new_session" not in spawn.call_args.kwargs


@pytest.mark.parametrize("installed", [True, False])
def test_background_child_preserves_installed_identity_but_not_source(
    tmp_path, monkeypatch, installed
):
    monkeypatch.setattr("sayso.system.launch.WINDOWS", False)
    entry = tmp_path / ("sayso" if installed else "main.py")
    entry.write_text("fixture; never executed")
    entry.chmod(0o700)
    monkeypatch.setattr(sys, "argv", [str(entry), "toggle"])
    spawn = MagicMock()
    launch(Command("toggle"), spawn=spawn, send=lambda *a, **kw: True)
    expected = (
        [str(entry), "--background"]
        if installed
        else [sys.executable, "-m", "sayso.main", "--background"]
    )
    assert spawn.call_args.args[0] == expected


def test_launch_background_waits_then_delivers_exactly_once_after_owner_ready(
    monkeypatch,
):
    monkeypatch.setattr("sayso.system.launch.WINDOWS", False)
    child = MagicMock()
    child.poll.return_value = None
    spawn = MagicMock(return_value=child)
    send = MagicMock(side_effect=[None, True])
    command = Command("toggle")
    launch(command, spawn=spawn, send=send)
    assert spawn.call_args.args[0][-1] == "--background"
    assert "toggle" not in spawn.call_args.args[0]
    assert spawn.call_args.kwargs["start_new_session"] is True
    assert send.call_count == 2  # no command sent on the absent endpoint
    child.kill.assert_not_called()


def test_failed_child_and_unresponsive_start_are_reported_without_relaunch():
    child = MagicMock()
    child.poll.return_value = 1
    spawn = MagicMock(return_value=child)
    with pytest.raises(RuntimeError, match="could not start"):
        launch(Command("show"), spawn=spawn, send=lambda *a, **kw: None)
    spawn.assert_called_once()
    with pytest.raises(TimeoutError):
        launch(Command("toggle"), spawn=spawn, timeout=0)


def test_unknown_delivery_outcome_is_not_retried():
    send = MagicMock(side_effect=TimeoutError("reply lost"))
    with pytest.raises(TimeoutError):
        launch(Command("toggle"), spawn=MagicMock(), send=send)
    send.assert_called_once()
