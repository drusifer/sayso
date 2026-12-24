"""The keys SaySo may take on Windows, and what it may type. Standard library only."""

import struct
import unicodedata
from dataclasses import dataclass

MOD_ALT, MOD_CONTROL, MOD_SHIFT = 0x0001, 0x0002, 0x0004  # RegisterHotKey's
VK_SHIFT, VK_CONTROL, VK_MENU, VK_PAUSE, VK_SPACE = 0x10, 0x11, 0x12, 0x13, 0x20
VK_LWIN, VK_RWIN, VK_F9 = 0x5B, 0x5C, 0x78
VK_BACK = 0x08
MOD_WIN = 0x0008

MODIFIERS = {
    "Ctrl": (VK_CONTROL,),
    "Alt": (VK_MENU,),
    "Shift": (VK_SHIFT,),
    "Win": (VK_LWIN, VK_RWIN),
}


@dataclass(frozen=True)
class Key:
    name: str
    vk: int
    modifiers: int = 0

    @property
    def held(self) -> tuple[int, ...]:
        """Virtual keys that must all stay down: any one coming up is a release."""
        flags = (
            (MOD_CONTROL, VK_CONTROL),
            (MOD_ALT, VK_MENU),
            (MOD_SHIFT, VK_SHIFT),
            (MOD_WIN, VK_LWIN),
        )
        return (*(vk for flag, vk in flags if self.modifiers & flag), self.vk)


_FLAGS = {"Ctrl": MOD_CONTROL, "Alt": MOD_ALT, "Shift": MOD_SHIFT, "Super": MOD_WIN}
_NAMED = {"Space": VK_SPACE, "Pause": VK_PAUSE}


def from_hotkey(hotkey) -> Key:
    """The Windows key for a parsed hotkey: letters and digits are their ASCII codes."""
    key = hotkey.key
    if key in _NAMED:
        vk = _NAMED[key]
    elif key[0] == "F" and len(key) > 1:
        vk = VK_F9 - 9 + int(key[1:])  # F1 is 0x70
    else:
        vk = ord(key)
    flags = 0
    for mod in hotkey.mods:
        flags |= _FLAGS[mod]
    return Key(hotkey.label, vk, flags)


# Trial candidates: a plain key, a rarely used one, and a chord that shows whether
# typing works with modifiers down.
CANDIDATES = (
    Key("F9", VK_F9),
    Key("Pause", VK_PAUSE),
    Key("Ctrl+Alt+Space", VK_SPACE, MOD_CONTROL | MOD_ALT),
)

# Control (Enter, Tab), format (bidirectional overrides), surrogate, private,
# unassigned, line and paragraph separators. The two joiners are real spelling.
_BANNED = frozenset({"Cc", "Cf", "Cs", "Co", "Cn", "Zl", "Zp"})
_JOINERS = "\u200c\u200d"
MAX_WORD = 256


def clean(text: str) -> str:
    """`text` with nothing that could press a key or hide text, cut at MAX_WORD.

    The words come from the server and are typed into other apps, terminals
    included, so this runs before anything is typed or shown (H1).
    """
    kept = (
        char
        for char in text
        if char in _JOINERS or unicodedata.category(char) not in _BANNED
    )
    return "".join(kept)[:MAX_WORD]


def units(text: str) -> list[int]:
    """The UTF-16 units Windows is given for `text`, filtered first."""
    data = clean(text).encode("utf-16-le")
    return list(struct.unpack(f"<{len(data) // 2}H", data))
