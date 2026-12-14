"""Start one background app, then deliver its initial command exactly once."""

import os
import subprocess  # nosec B404
import sys
import time

from sayso.system.instance import send_command


def installed_entry(argv0: str | None = None) -> str | None:
    """Keep a validated installed console path, including pipx's stable symlink."""
    candidate = sys.argv[0] if argv0 is None else argv0
    if (
        os.path.basename(candidate) == "sayso"
        and os.path.isfile(candidate)
        and os.access(candidate, os.X_OK)
    ):
        return os.path.abspath(candidate)
    return None


def launch(command, *, spawn=subprocess.Popen, send=send_command, timeout=3.0) -> None:
    entry = installed_entry()
    argv = (
        [entry, "--background"]
        if entry
        else [sys.executable, "-m", "sayso.main", "--background"]
    )
    child = spawn(
        argv,
        start_new_session=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    send_when_ready(command, child=child, send=send, timeout=timeout)


def send_when_ready(command, *, child=None, send=send_command, timeout=1.0) -> None:
    """Handle a startup race, retrying only before any endpoint accepted bytes."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = send(
            command,
            timeout_ms=max(1, min(500, int((deadline - time.monotonic()) * 1000))),
        )
        if result is not None:
            if not result:
                raise RuntimeError("SaySo refused the startup command.")
            return
        if child is not None and child.poll() is not None:
            raise RuntimeError("SaySo could not start.")
        time.sleep(0.02)
    raise TimeoutError("SaySo startup timed out.")
