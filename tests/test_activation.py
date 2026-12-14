"""Qt receives opaque tokens during activation only; no live window is used."""

# ruff: noqa: S101
import os
from unittest.mock import MagicMock

from sayso.system.activation import show_window


def test_token_is_not_executed_or_left_in_process_environment(monkeypatch):
    previous = "previous"
    monkeypatch.setenv("XDG_ACTIVATION_TOKEN", previous)
    window = MagicMock()
    opaque = "opaque;$(not a command)"
    seen = []
    window.requestActivate.side_effect = lambda: seen.append(
        os.environ["XDG_ACTIVATION_TOKEN"]
    )
    show_window(window, opaque)
    assert seen == [opaque]
    window.requestActivate.assert_called_once()
    assert os.environ["XDG_ACTIVATION_TOKEN"] == previous
