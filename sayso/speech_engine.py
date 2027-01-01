"""Which speech-to-text engine SaySo uses: Local TinyASR or Remote Kyutai.

Engine selection lives in its own ``speech-engine`` file so switching to Local
TinyASR never rewrites ``stt.env`` or legacy ``~/.config/pi-patch/stt.env``.
Reads and writes go through ``sayso.text_file``, which follows symlinks
intentionally (no ``O_NOFOLLOW`` claim is made on ``speech-engine``).
"""

import os

from sayso import server_config
from sayso.system.paths import config_file
from sayso.text_file import read_limited, write_private

__all__ = [
    "CONFIG_FILE",
    "ENGINES",
    "LABELS",
    "LOCAL",
    "REMOTE",
    "check",
    "label",
    "load",
    "save",
]

LOCAL = "local"
REMOTE = "remote"
ENGINES = (LOCAL, REMOTE)
LABELS = {
    LOCAL: "English (Local TinyASR)",
    REMOTE: "Remote Kyutai server",
}
CONFIG_FILE = config_file("speech-engine")
MAX_CHARS = 64


def _rejected(reason: str) -> ValueError:
    return ValueError(f"Speech engine setting {reason}.")


def check(engine: str) -> str:
    """Validate an engine ID against the strict ``local``/``remote`` allowlist."""
    if not isinstance(engine, str):
        raise _rejected("must be 'local' or 'remote'")
    value = engine.strip()
    if value not in ENGINES:
        raise _rejected("must be 'local' or 'remote'")
    return value


def label(engine: str) -> str:
    """Return the user-facing label for a validated engine ID."""
    return LABELS[check(engine)]


def load(
    path: str | None = None,
    *,
    server_file: str | None = None,
    legacy_file: str | None = None,
) -> str:
    """Read the selected engine, failing loud on corrupt or unreadable files."""
    target = path or CONFIG_FILE
    content = read_limited(target, MAX_CHARS, _rejected)
    if content is not None:
        return check(content)
    own = server_file if server_file is not None else server_config.CONFIG_FILE
    legacy = legacy_file if legacy_file is not None else server_config.LEGACY_FILE
    if os.path.isfile(os.path.expanduser(own)) or os.path.isfile(
        os.path.expanduser(legacy)
    ):
        return REMOTE
    return LOCAL


def save(engine: str, path: str | None = None) -> None:
    """Write only ``speech-engine`` atomically without touching ``stt.env``."""
    value = check(engine)
    write_private(path or CONFIG_FILE, f"{value}\n")
