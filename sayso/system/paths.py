"""One path policy for config files and private local-command resources."""

import os
import stat
import sys
from pathlib import Path

from platformdirs import user_cache_dir, user_config_dir, user_log_dir, user_runtime_dir

__all__ = ["cache_dir", "check_private_file"]  # public API for local_models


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


def _require_basename(name: str, kind: str) -> str:
    if (
        name in ("", ".", "..")
        or Path(name).name != name
        or "/" in name
        or "\\" in name
    ):
        raise ValueError(f"SaySo {kind} filename must be a basename.")
    return name


def config_file(name: str) -> str:
    return str(config_dir() / _require_basename(name, "config"))


def _check_private_dir(path: Path, kind: str, *, mode_mask: int = 0o077) -> None:
    if not path.is_absolute() or path.resolve() != path:
        raise ValueError(f"Unsafe SaySo {kind} directory.")
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError(f"Unsafe SaySo {kind} directory.")
    if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & mode_mask):
        raise ValueError(f"SaySo {kind} directory must be private to this user.")


def _ensure_private_dir(
    path: Path, kind: str, *, create: bool, mode_mask: int = 0o077
) -> None:
    if os.path.lexists(path):
        _check_private_dir(path, kind, mode_mask=mode_mask)
        return
    if not create:
        return
    try:
        path.mkdir(mode=0o700)
    except FileExistsError:
        pass
    _check_private_dir(path, kind, mode_mask=mode_mask)


def cache_dir(name: str, *, create: bool = False) -> Path:
    """Return a private cache subdirectory without following leaf symlinks.

    Allows a symlinked OS home prefix (e.g., ``/home -> /var/home``) and an
    existing owner-only-writable ``app_dir`` (e.g., ``0o755`` created by Qt for
    ``qmlcache``/shader caches), while keeping the ``name`` leaf strictly
    ``0o700``. Never ``chmod``s an existing directory.
    """
    _require_basename(name, "cache")
    raw_app = Path(user_cache_dir("sayso", appauthor=False))
    if not raw_app.is_absolute():
        raise ValueError("SaySo cache directory must be absolute.")
    base = raw_app.parent
    if os.path.lexists(base) and not stat.S_ISDIR(base.lstat().st_mode):
        raise ValueError("Unsafe SaySo cache directory.")
    resolved_base = base.resolve()
    if create and not os.path.lexists(resolved_base):
        resolved_base.mkdir(parents=True, exist_ok=True)
        if not stat.S_ISDIR(resolved_base.lstat().st_mode):
            raise ValueError("Unsafe SaySo cache directory.")
    app_dir = resolved_base / raw_app.name
    leaf_dir = app_dir / name
    _ensure_private_dir(app_dir, "cache", create=create, mode_mask=0o022)
    _ensure_private_dir(leaf_dir, "cache", create=create)
    return leaf_dir


def private_directory(path: Path) -> None:
    _check_private_dir(path, "runtime")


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


def check_private_file(info: os.stat_result, kind: str) -> None:
    """Require a single ordinary owner-writable-only file without reparse flags."""
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_nlink != 1
        or getattr(info, "st_file_attributes", 0) & 0x400
    ):
        raise ValueError(f"Unsafe {kind} file.")
    if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o022):
        raise ValueError(f"Unsafe {kind} file permissions.")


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
