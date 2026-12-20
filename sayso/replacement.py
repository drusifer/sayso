"""What replacing text means on every platform: outcomes and the rules on text.

Pure logic. `replacer` decides whether to replace; a platform only reads its target
and carries the replacement out.
"""

import unicodedata
from enum import Enum

# Embedding, override and isolate controls would hide what was inserted.
_BIDI = frozenset("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
_QUOTES = str.maketrans("\u2018\u2019\u201c\u201d", "''\"\"")


class Replacement(Enum):
    UNTOUCHED = "untouched"
    SENT = "sent"
    UNCERTAIN = "uncertain"


def plain(text: str) -> str:
    """`text` with the no-break spaces some boxes keep read as spaces, same length."""
    return text.replace("\N{NO-BREAK SPACE}", " ")


def ends_with(box: str, typed: str) -> bool:
    """Whether the box's text ends with what was typed into it."""
    return matching_text(box).endswith(matching_text(typed))


def matching_text(text: str) -> str:
    """Normalize editor substitutions without changing character offsets."""
    return plain(text).translate(_QUOTES)


def lines(text: str) -> str:
    """`text` with every line ending written the same way."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


def insertable(text: str) -> str:
    """`text` as it may be inserted: new lines and tabs stay, other controls go."""
    return "".join(
        char
        for char in lines(text)
        if char in "\n\t"
        or (char not in _BIDI and unicodedata.category(char) not in ("Cc", "Cs"))
    )


def backspaces(text: str) -> int:
    """How many BackSpaces take `text` out again.

    An emoji built from several code points (joined, toned, a flag) goes in one, as
    does a new line; a combining mark takes its own. Apps differ, so this is the
    common behaviour rather than a promise.
    """
    count, joined, flag = 0, False, False
    for char in lines(text):
        code = ord(char)
        if char == "\u200d":
            joined = True
        elif joined:
            joined = False
        elif (
            0xFE00 <= code <= 0xFE0F  # variation selector
            or 0x1F3FB <= code <= 0x1F3FF  # skin tone
            or code == 0x20E3  # keycap
            or 0xE0020 <= code <= 0xE007F  # tag, as in some flags
        ):
            continue
        elif 0x1F1E6 <= code <= 0x1F1FF:  # a flag is a pair of these
            count += not flag
            flag = not flag
            continue
        else:
            count += 1
        flag = False
    return count


class NoReplacement:
    """A host with nothing that can replace: the result is offered to copy."""

    busy = False
    holds_engine = False

    def abort(self) -> None:
        return None

    def replace_box(self, _token, _source, _edit, done) -> None:
        done(Replacement.UNTOUCHED)

    def replace_words(self, _token, _original, _cleaned, done) -> None:
        done(Replacement.UNTOUCHED)
