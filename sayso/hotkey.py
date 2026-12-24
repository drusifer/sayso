"""The talk hotkey: one saved text such as "Super+Z", read by every platform.

Linux turns it into a GNOME accelerator, a portal trigger and IBus key values;
Windows into a virtual key. The file is read once; `save` replaces what is read.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from sayso.system.paths import config_file

HOTKEY_FILE = Path(config_file("hotkey"))
DEFAULT = "Super+Z"  # the desktop host sets its own when SaySo starts
_current: "Hotkey | None" = None
MODIFIERS = ("Ctrl", "Alt", "Shift", "Super")
_ALIASES = {"control": "Ctrl", "win": "Super", "windows": "Super", "meta": "Super"}
_ALONE = re.compile(r"F([1-9]|1\d|2[0-4])|Pause")  # safe without a modifier
_KEY = re.compile(r"[A-Z0-9]|Space|" + _ALONE.pattern)
_GNOME = {"Ctrl": "Control", "Alt": "Alt", "Shift": "Shift", "Super": "Super"}
_PORTAL = {"Ctrl": "CTRL", "Alt": "ALT", "Shift": "SHIFT", "Super": "LOGO"}
HELP = (
    "Examples: Super+Z, Ctrl+Alt+Space, F9. "
    "Letters and digits need Ctrl, Alt, Shift or Super."
)


@dataclass(frozen=True)
class Hotkey:
    mods: tuple[str, ...]
    key: str

    @property
    def label(self) -> str:
        return "+".join((*self.mods, self.key))

    @property
    def keysym(self) -> str:
        """The key's X11 name: letters lower case, as GNOME and the portal write it."""
        single = len(self.key) == 1 or self.key == "Space"
        return self.key.lower() if single else self.key

    @property
    def gnome(self) -> str:
        return "".join(f"<{_GNOME[m]}>" for m in self.mods) + self.keysym

    @property
    def portal(self) -> str:
        return "+".join((*(_PORTAL[m] for m in self.mods), self.keysym))


def parse(text: str) -> Hotkey:
    words = [w for w in re.split(r"\s*\+\s*", text.strip()) if w]
    if not words:
        raise ValueError(f"Enter a hotkey. {HELP}")
    mods, key = set(), None
    for word in words:
        name = _ALIASES.get(word.lower()) or word.capitalize()
        if name in MODIFIERS:
            mods.add(name)
        elif key is None and _KEY.fullmatch(name):
            key = name
        else:
            raise ValueError(f"“{word}” is not a usable hotkey part. {HELP}")
    if key is None or not (mods or _ALONE.fullmatch(key)):
        raise ValueError(f"“{text.strip()}” is not a usable hotkey. {HELP}")
    return Hotkey(tuple(m for m in MODIFIERS if m in mods), key)


def load() -> Hotkey:
    """The saved hotkey, or the default when none is saved or the file is unusable."""
    global _current
    if _current is None:
        try:
            _current = parse(HOTKEY_FILE.read_text())
        except (OSError, UnicodeError, ValueError):
            _current = parse(DEFAULT)
    return _current


def check(text: str) -> None:
    parse(text)


def save(text: str) -> None:
    global _current
    chosen = parse(text)
    HOTKEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    HOTKEY_FILE.write_text(chosen.label + "\n")
    _current = chosen
