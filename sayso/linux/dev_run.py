"""Gracefully release known SaySo owners for the explicit make run target only."""

import sys
from time import monotonic, sleep

from gi.repository import Gio, GLib

from sayso import APP_ID
from sayso.command_protocol import Command
from sayso.linux.startup import name_owned
from sayso.startup_error import StartupError
from sayso.system.instance import owner_present, send_command

APP_PATH = "/" + APP_ID.replace(".", "/")


def _remaining(deadline: float) -> int:
    seconds = deadline - monotonic()
    if seconds <= 0:
        raise StartupError(
            "SaySo did not finish shutting down; development launch cancelled."
        )
    return max(1, min(1000, int(seconds * 1000)))


def _wait_absent(present, deadline: float) -> None:
    while present():
        _remaining(deadline)
        sleep(min(0.05, max(0, deadline - monotonic())))


def _stop_qt(deadline: float) -> None:
    result = send_command(Command("quit"), timeout_ms=_remaining(deadline))
    if result is None:
        return  # no reachable owner; normal startup owns stale-lock recovery
    if result is False:
        raise StartupError("SaySo refused to quit; development launch cancelled.")
    _wait_absent(
        lambda: owner_present(timeout_ms=min(100, _remaining(deadline))), deadline
    )


def _stop_legacy(bus, deadline: float) -> None:
    if not name_owned(bus, timeout_ms=_remaining(deadline)):
        return
    try:
        reply = bus.call_sync(
            "org.freedesktop.DBus",
            "/org/freedesktop/DBus",
            "org.freedesktop.DBus",
            "GetNameOwner",
            GLib.Variant("(s)", (APP_ID,)),
            None,
            Gio.DBusCallFlags.NO_AUTO_START,
            _remaining(deadline),
            None,
        )
        unique = reply.unpack()[0]
        if not unique.startswith(":"):
            raise StartupError("Could not identify the existing SaySo owner.")
        bus.call_sync(
            unique,
            APP_PATH,
            "org.gtk.Actions",
            "Activate",
            GLib.Variant("(sava{sv})", ("quit", [], {})),
            None,
            Gio.DBusCallFlags.NO_AUTO_START,
            _remaining(deadline),
            None,
        )
    except GLib.Error:
        if not name_owned(bus, timeout_ms=_remaining(deadline)):
            return  # it exited between lookup and the Quit reply
        raise
    _wait_absent(
        lambda: name_owned(bus, unique, timeout_ms=_remaining(deadline)), deadline
    )
    if name_owned(bus, timeout_ms=_remaining(deadline)):
        raise StartupError("Another SaySo started; development launch cancelled.")


def stop_existing(bus=None, timeout: float = 5.0) -> None:
    """Ask only existing SaySo owners to quit; never activate, kill or launch one."""
    deadline = monotonic() + timeout
    _stop_qt(deadline)
    bus = bus if bus is not None else Gio.bus_get_sync(Gio.BusType.SESSION, None)
    _stop_legacy(bus, deadline)


def main() -> int:
    try:
        stop_existing()
    except StartupError as error:
        print(str(error), file=sys.stderr)
        return 1
    except Exception as error:
        print(
            f"Could not release existing SaySo ({type(error).__name__}); "
            "development launch cancelled.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
