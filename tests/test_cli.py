"""No-owner and running-owner routing without launching real applications."""

# ruff: noqa: S101
from unittest.mock import MagicMock

import pytest

from sayso.cli import parse_args, route
from sayso.command_protocol import Command


def test_help_and_invalid_verb_do_not_touch_application(capsys):
    with pytest.raises(SystemExit) as result:
        parse_args(["--help"])
    assert result.value.code == 0
    assert "accepted" in capsys.readouterr().out
    with pytest.raises(SystemExit) as result:
        parse_args(["execute"])
    assert result.value.code == 2


@pytest.mark.parametrize("verb", ["show", "toggle", "hold-to-talk", "quit"])
def test_existing_owner_receives_one_command_without_launch(verb):
    send, launch, run = MagicMock(return_value=True), MagicMock(), MagicMock()
    assert route(parse_args([verb]), "", send=send, launch=launch, run=run) == 0
    send.assert_called_once_with(Command(verb))
    launch.assert_not_called()
    run.assert_not_called()


def test_no_owner_toggle_launches_without_claiming_microphone_started():
    send, launch, run = MagicMock(return_value=None), MagicMock(), MagicMock()
    assert route(parse_args(["toggle"]), "", send=send, launch=launch, run=run) == 0
    launch.assert_called_once_with(Command("toggle"))
    run.assert_not_called()


def test_no_owner_quit_never_starts_app():
    launch, run = MagicMock(), MagicMock()
    assert (
        route(parse_args(["quit"]), "", send=lambda _: None, launch=launch, run=run)
        == 0
    )
    launch.assert_not_called()
    run.assert_not_called()


def test_no_arguments_start_foreground_and_background_no_command_does_not_show():
    launch, run = MagicMock(), MagicMock(return_value=0)
    assert (
        route(parse_args([]), "token", send=lambda _: None, launch=launch, run=run) == 0
    )
    run.assert_called_once_with(Command("show", "token"))
    run.reset_mock()
    assert (
        route(
            parse_args(["--background"]), "", send=MagicMock(), launch=launch, run=run
        )
        == 0
    )
    run.assert_called_once_with(None)


@pytest.mark.parametrize("error", [OSError, TimeoutError, ValueError])
def test_channel_failure_never_starts_duplicate_or_exposes_diagnostics(error, capsys):
    launch, run = MagicMock(), MagicMock()
    send = MagicMock(side_effect=error("secret token and private words"))
    assert route(parse_args(["toggle"]), "", send=send, launch=launch, run=run) == 1
    launch.assert_not_called()
    run.assert_not_called()
    assert "secret token" not in capsys.readouterr().err


def test_refusal_and_launch_failure_have_nonzero_exit(capsys):
    launch, run = MagicMock(side_effect=OSError("secret")), MagicMock()
    assert (
        route(parse_args(["toggle"]), "", send=lambda _: False, launch=launch, run=run)
        == 1
    )
    assert (
        route(parse_args(["toggle"]), "", send=lambda _: None, launch=launch, run=run)
        == 1
    )
    assert "secret" not in capsys.readouterr().err
