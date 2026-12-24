"""Binds the talk hotkey to SaySo's toggle action in GNOME. Run by ``sayso setup``.

Usage: ``python3 -m sayso.linux.shortcut``. Safe to run repeatedly. Any other custom
shortcut holding the key is removed; its values are printed first.
"""

import ast
import os
import subprocess  # nosec B404
from collections.abc import Callable

from sayso import hotkey
from sayso.linux.former_name import OLD_SHORTCUT_PATH

LIST_SCHEMA = "org.gnome.settings-daemon.plugins.media-keys"
ITEM_SCHEMA = f"{LIST_SCHEMA}.custom-keybinding"
OUR_PATH = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/sayso/"
COMMAND = "sayso toggle"


def run_host(program: str, *args: str) -> str:
    """Runs a desktop tool on the host, even from inside a toolbox."""
    in_toolbox = os.path.exists("/run/.containerenv")
    command = ["flatpak-spawn", "--host"] if in_toolbox else []
    command += [program, *args]
    done = subprocess.run(command, check=True, capture_output=True, text=True)  # nosec
    return done.stdout.strip()


def run_gsettings(*args: str) -> str:
    return run_host("gsettings", *args)


def _value(text: str):
    return ast.literal_eval(text.removeprefix("@as "))


def _remove_if_holding_key(path: str, gsettings: Callable[..., str], key) -> bool:
    item = f"{ITEM_SCHEMA}:{path}"
    if _value(gsettings("get", item, "binding")) != key.gnome:
        return False
    name = _value(gsettings("get", item, "name"))
    command = _value(gsettings("get", item, "command"))
    print(f"Removing the shortcut on {key.label}: name={name!r} command={command!r}")
    gsettings("reset-recursively", item)
    return True


def set_enabled(enabled: bool, gsettings: Callable[..., str] = run_gsettings) -> None:
    """Gives the hotkey to, or takes it from, the installed toggle shortcut.

    Hold-to-talk takes it, because this kind of shortcut never reports a release.
    """
    if OUR_PATH not in _value(gsettings("get", LIST_SCHEMA, "custom-keybindings")):
        return
    binding = hotkey.load().gnome if enabled else ""
    gsettings("set", f"{ITEM_SCHEMA}:{OUR_PATH}", "binding", repr(binding))


def _kept_paths(paths, gsettings, key) -> list[str]:
    """Remove obsolete and conflicting bindings, preserving unrelated keys."""
    if OLD_SHORTCUT_PATH in paths:
        # Removed whatever its key: its command is gone, and hold mode unbinds it.
        print("Removing the old Nerd-Dock shortcut")
        gsettings("reset-recursively", f"{ITEM_SCHEMA}:{OLD_SHORTCUT_PATH}")
    return [
        p
        for p in paths
        if p == OUR_PATH
        or (p != OLD_SHORTCUT_PATH and not _remove_if_holding_key(p, gsettings, key))
    ]


def install(
    gsettings: Callable[..., str] = run_gsettings,
    *,
    command: str = COMMAND,
    enabled: bool = True,
) -> None:
    paths = _value(gsettings("get", LIST_SCHEMA, "custom-keybindings"))
    key = hotkey.load()
    kept = _kept_paths(paths, gsettings, key)
    ours = f"{ITEM_SCHEMA}:{OUR_PATH}"
    for field, value in (("name", "SaySo"), ("command", command)):
        gsettings("set", ours, field, repr(value))
    gsettings("set", ours, "binding", repr(key.gnome if enabled else ""))
    wanted = kept if OUR_PATH in kept else [*kept, OUR_PATH]
    if wanted != paths:
        gsettings("set", LIST_SCHEMA, "custom-keybindings", repr(wanted))
    print(
        f"{key.label} now runs: {command}"
        if enabled
        else f"{key.label} is reserved for hold to talk."
    )


if __name__ == "__main__":
    install()
