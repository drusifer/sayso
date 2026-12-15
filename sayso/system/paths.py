"""One path policy for config files and private local-command resources."""

import os
import stat
import sys
from pathlib import Path

from platformdirs import user_config_dir, user_log_dir, user_runtime_dir


def config_dir() -> Path:
    path = Path(user_config_dir("sayso", appauthor=False))
    if not path.is_absolute():
        raise ValueError("SaySo config directory must be absolute.")
    return path


def log_file(name: str) -> Path:
    """A log file for a host that owns the terminal and cannot print."""
    path = Path(user_log_dir("sayso", appauthor=False))
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    return path / name


def config_file(name: str) -> str:
    if name in ("", ".", "..") or Path(name).name != name:
        raise ValueError("SaySo config filename must be a basename.")
    return str(config_dir() / name)


def private_directory(path: Path) -> None:
    if not path.is_absolute() or path.resolve() != path:
        raise ValueError("Unsafe SaySo runtime directory.")
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError("Unsafe SaySo runtime directory.")
    if os.name == "posix":
        if info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError("SaySo runtime directory must be private to this user.")


def runtime_dir(*, create=False) -> Path:
    if sys.platform.startswith("linux"):
        raw = os.environ.get("XDG_RUNTIME_DIR")
        if not raw:
            raise ValueError("SaySo requires a private XDG runtime directory.")
        base = Path(raw)
        private_directory(base)
        path = base / "sayso"
    else:
        path = Path(user_runtime_dir("sayso", appauthor=False))
        if not path.is_absolute():
            raise ValueError("SaySo runtime directory must be absolute.")
    if create:
        path.mkdir(mode=0o700, exist_ok=True)
    if os.path.lexists(path):
        private_directory(path)
    return path


def owned_file(path: Path, *, socket=False) -> bool:
    """Validate an existing endpoint without following a planted symlink."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    expected = stat.S_ISSOCK(info.st_mode) if socket else stat.S_ISREG(info.st_mode)
    if not expected or info.st_nlink != 1:
        raise ValueError("Unsafe SaySo command resource.")
    if os.name == "posix" and (
        info.st_uid != os.getuid() or info.st_mode & (0o077 if socket else 0o022)
    ):
        raise ValueError("Unsafe SaySo command resource permissions.")
    return True
