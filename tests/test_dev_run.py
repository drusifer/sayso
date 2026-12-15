"""Development-only graceful release against fake bus/IPC and a bounded clock."""

import pytest

pytest.importorskip("gi")  # Linux desktop bindings; absent on Windows

# ruff: noqa: S101
from collections import deque
from unittest.mock import MagicMock

import pytest
from gi.repository import Gio, GLib

from sayso.linux import dev_run
from sayso.startup_error import StartupError


class Bus:
    def __init__(self, present=False, *, sticky=False, disconnect=False):
        self.present, self.sticky, self.disconnect = present, sticky, disconnect
        self.calls = []

    def call_sync(self, *args):
        self.calls.append(args)
        method = args[3]
        if method == "NameHasOwner":
            return GLib.Variant("(b)", (self.present,))
        if method == "GetNameOwner":
            return GLib.Variant("(s)", (":1.20",))
        assert method == "Activate"
        self.present = self.sticky
        if self.disconnect:
            raise GLib.Error("owner disconnected")
        return GLib.Variant("()", ())


@pytest.fixture
def isolated(monkeypatch):
    send = MagicMock(return_value=None)
    monkeypatch.setattr(dev_run, "send_command", send)
    monkeypatch.setattr(dev_run, "owner_present", lambda **kw: False)
    clock = [10.0]
    monkeypatch.setattr(dev_run, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        dev_run, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)
    )
    return send


def test_absent_app_is_not_activated(isolated):
    bus = Bus()
    dev_run.stop_existing(bus)
    assert [call[3] for call in bus.calls] == ["NameHasOwner"]
    assert isolated.call_args.args[0].verb == "quit"
    assert all(call[6] == Gio.DBusCallFlags.NO_AUTO_START for call in bus.calls)


@pytest.mark.parametrize("disconnect", [False, True])
def test_existing_known_owner_gets_quit_at_unique_name_without_activation(
    isolated, disconnect
):
    bus = Bus(True, disconnect=disconnect)
    dev_run.stop_existing(bus)
    quit_call = next(call for call in bus.calls if call[3] == "Activate")
    assert quit_call[:4] == (
        ":1.20",
        "/io/github/drusifer/SaySo",
        "org.gtk.Actions",
        "Activate",
    )
    assert quit_call[4].unpack() == ("quit", [], {})
    assert all(call[6] == Gio.DBusCallFlags.NO_AUTO_START for call in bus.calls)
    assert all(0 < call[7] <= 1000 for call in bus.calls)


def test_current_qt_owner_is_asked_once_and_waited_for(isolated, monkeypatch):
    isolated.return_value = True
    checks = deque([True, False])
    monkeypatch.setattr(dev_run, "owner_present", lambda **kw: checks.popleft())
    dev_run.stop_existing(Bus())
    isolated.assert_called_once()
    assert checks == deque()


def test_unresponsive_owner_times_out_without_force_or_relaunch(isolated):
    bus = Bus(True, sticky=True)
    with pytest.raises(StartupError, match="shutting down"):
        dev_run.stop_existing(bus, timeout=0.1)
    assert len([call for call in bus.calls if call[3] == "Activate"]) == 1
    isolated.assert_called_once()


def test_qt_refusal_cancels_before_touching_legacy_owner(isolated):
    isolated.return_value = False
    bus = Bus(True)
    with pytest.raises(StartupError, match="refused"):
        dev_run.stop_existing(bus)
    assert bus.calls == []


def test_quit_ack_without_exit_times_out_without_force(isolated, monkeypatch):
    isolated.return_value = True
    monkeypatch.setattr(dev_run, "owner_present", lambda **kw: True)
    with pytest.raises(StartupError, match="shutting down"):
        dev_run.stop_existing(Bus(), timeout=0.1)
    isolated.assert_called_once()


def test_stale_lock_without_endpoint_is_left_for_normal_startup(tmp_path, monkeypatch):
    tmp_path.chmod(0o700)
    private = tmp_path / "sayso"
    private.mkdir(mode=0o700)
    lock = private / "lock"
    lock.write_text("stale lock fixture")
    lock.chmod(0o600)
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    clock = [10.0]
    monkeypatch.setattr(dev_run, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        dev_run, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)
    )
    dev_run.stop_existing(Bus(), timeout=0.1)
    assert lock.read_text() == "stale lock fixture"
    assert not (private / "ipc").exists()


def test_normal_entry_never_imports_development_runner():
    from pathlib import Path

    import sayso.main

    assert "dev_run" not in Path(sayso.main.__file__).read_text()
