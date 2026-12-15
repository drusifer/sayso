"""Source startup checks for an existing owner without activating/stopping it."""

import pytest

pytest.importorskip("gi")  # Linux desktop bindings; absent on Windows

# ruff: noqa: S101
from unittest.mock import MagicMock

import pytest
from gi.repository import Gio, GLib

from sayso.linux.startup import guard_owner
from sayso.startup_error import StartupError


@pytest.mark.parametrize("owned", [True, False])
def test_guard_is_read_only_and_never_activates_or_stops_owner(owned):
    bus = MagicMock()
    bus.call_sync.return_value = GLib.Variant("(b)", (owned,))
    if owned:
        with pytest.raises(StartupError, match="Quit the running SaySo"):
            guard_owner(bus)
    else:
        guard_owner(bus)
    bus.call_sync.assert_called_once()
    arguments = bus.call_sync.call_args.args
    assert arguments[3] == "NameHasOwner"
    assert arguments[6] == Gio.DBusCallFlags.NO_AUTO_START
    assert arguments[7] == 1000
