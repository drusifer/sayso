"""``sayso setup``: what a desktop needs that installing a package cannot do.

Writes the Qt desktop entry/icon and shortcut, removes obsolete activation, and
repairs login startup for the saved talk mode. Only explicit setup changes these.
"""

import os
import shutil
import subprocess  # nosec B404
from collections.abc import Callable
from importlib import resources
from pathlib import Path

from sayso import APP_ID, hotkey
from sayso.linux import former_name, shortcut
from sayso.linux.startup import guard_owner
from sayso.system.instance import owner_present
from sayso.system.launch import installed_entry
from sayso.system.paths import config_dir
from sayso.talk_mode import saved_hold

DATA = resources.files("sayso") / "data"
# Data file, and where it goes under the user's data directory.
FILES = (
    (f"{APP_ID}.desktop", "applications"),
    (f"{APP_ID}.svg", "icons/hicolor/scalable/apps"),
)
PLACEHOLDER = "@EXEC@"
UNQUOTABLE = '"\\$`%\n'  # cannot be written plainly in an Exec line


def installed_executable(argv0: str | None = None) -> str | None:
    """The ``sayso`` command being run, else the one on PATH.

    Symlinks are kept: pipx's link survives an upgrade.
    """
    return installed_entry(argv0) or shutil.which("sayso")


def _exec_word(path: str) -> str | None:
    if any(c in UNQUOTABLE or ord(c) < 32 or ord(c) == 127 for c in path):
        return None
    return f'"{path}"' if any(c in " '<>~|&;*?#()" for c in path) else path


def set_autostart(
    hold: bool, *, autostart: Path | None = None, executable: str | None = None
) -> None:
    """Use the Qt background command for the saved hold choice; no activation bus."""
    target = autostart or config_dir().parent / "autostart" / f"{APP_ID}.desktop"
    if not hold:
        target.unlink(missing_ok=True)
        return
    executable = executable or installed_executable()
    command = _exec_word(executable) if executable else None
    if not command:
        raise OSError("No usable installed SaySo executable for login startup.")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "[Desktop Entry]\nType=Application\nName=SaySo (hold to talk)\n"
        f"Exec={command} --background\nNoDisplay=true\n",
        encoding="utf-8",
    )


def _owner_ready(check_owner: Callable[[], None]) -> bool:
    try:
        check_owner()
    except RuntimeError as error:
        print(str(error))
        return False
    except Exception:
        print("Could not check running SaySo; desktop setup was not changed.")
        return False
    return True


def guard_setup_owner() -> None:
    """Refuse current Qt and old D-Bus owners without activation or takeover."""
    if owner_present():
        raise RuntimeError(
            "Quit the running SaySo before desktop setup. Setup never removes an "
            "existing instance lock, even when it may be stale."
        )
    guard_owner()


def _install_files(data_home: Path, command: str) -> None:
    for name, folder in FILES:
        target = data_home / folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        text = (DATA / name).read_text(encoding="utf-8")
        target.write_text(text.replace(PLACEHOLDER, command), encoding="utf-8")
        print(f"Wrote {target}")


def _remove_former(data_home: Path) -> None:
    removed = former_name.remove_files(data_home)
    for path in removed:
        print(f"Removed {path} (Nerd-Dock, this app's old name)")
    if removed:
        print(
            "Quit Nerd-Dock if it is running, and remove its package with "
            f"'pipx uninstall {former_name.OLD_NAME}'."
        )


def run(
    data_home: Path | None = None,
    executable: str | None = None,
    gsettings: Callable[..., str] = shortcut.run_gsettings,
    check_owner: Callable[[], None] = guard_setup_owner,
    *,
    config_home: Path | None = None,
) -> int:
    """Installs the desktop parts, saying what changed. Returns the exit status."""
    executable = executable or installed_executable()
    command = _exec_word(executable) if executable else None
    if not command:
        print(
            "No usable sayso executable. Install with "
            "'pipx install sayso --system-site-packages' and run 'sayso setup'."
        )
        return 1
    if not _owner_ready(check_owner):
        return 1
    data_home = data_home or Path(
        os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    )
    config_home = config_home or config_dir().parent
    try:
        former_name.copy_config()
        _install_files(data_home, command)
        obsolete = data_home / "dbus-1/services" / f"{APP_ID}.service"
        obsolete.unlink(missing_ok=True)
        _remove_former(data_home)
    except OSError as e:
        print(f"Not installed: {e}")
        return 1
    key = hotkey.load().label
    print(f"Binding {key}: any other custom shortcut on {key} is removed.")
    try:
        hold = saved_hold(config_home / "sayso/talk-mode")
        shortcut.install(gsettings, command=f"{command} toggle", enabled=not hold)
        set_autostart(
            hold,
            autostart=config_home / "autostart" / f"{APP_ID}.desktop",
            executable=executable,
        )
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"{key} was not bound ({e}). It needs a GNOME session.")
        return 1
    return 0
