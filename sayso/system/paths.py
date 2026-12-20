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


def _history_file(info) -> None:
    """Require a single ordinary private file; Windows ACLs remain host-managed."""
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_nlink != 1
        or getattr(info, "st_file_attributes", 0) & 0x400
    ):
        raise ValueError("Unsafe comparison history file.")
    if os.name == "posix" and (
        info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600
    ):
        raise ValueError("Comparison history must be private.")


def append_private(path: Path, data: bytes) -> None:
    """Append without replacing history or following planted special files."""
    private_directory(path.parent)
    exists = owned_file(path)
    checked = path.lstat() if exists else None
    if checked is not None:
        _history_file(checked)
    flags = os.O_WRONLY | os.O_APPEND
    flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    flags |= getattr(os, "O_BINARY", 0)
    if not exists:
        flags |= os.O_CREAT | os.O_EXCL
    descriptor = os.open(path, flags, 0o600)
    try:
        opened = os.fstat(descriptor)
        _history_file(opened)
        current = path.lstat()
        _history_file(current)
        private_directory(path.parent)
        for previous in (checked, current):
            if previous is not None and not os.path.samestat(previous, opened):
                raise ValueError("Comparison history changed during open.")
        if os.write(descriptor, data) != len(data):
            raise OSError("Incomplete comparison history write.")
    finally:
        os.close(descriptor)
