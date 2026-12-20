"""One replacer decides for both platforms; each only reads its box and sends keys.

The Linux replacer runs here over a stand-in for `gi`, so it is checked on machines
without IBus. Its own tests still need Linux.
"""

# Pytest assertions express contract expectations, not runtime security gates.
# ruff: noqa: S101

import importlib
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import MagicMock

import pytest

from sayso.box_memory import BoxMemory
from sayso.fix_match import Edit
from sayso.replacement import Replacement, backspaces, ends_with, insertable
from sayso.win.replacer import WinReplacer
from tests.test_win_replace import spoken

SPOKEN = "um the cat "
FAMILY = "\N{MAN}\u200d\N{WOMAN}\u200d\N{GIRL}"


@pytest.mark.parametrize(
    ("text", "count"),
    [
        ("abc", 3),
        ("a\nb\tc", 5),
        ("a\r\nb", 3),
        ("\N{GRINNING FACE}!", 2),
        (FAMILY, 1),
        ("\N{THUMBS UP SIGN}\U0001f3fd", 1),
        ("\U0001f1fa\U0001f1f8\U0001f1ec\U0001f1e7", 2),
        ("\u2764\ufe0f", 1),
        ("e\u0301", 2),
    ],
)
def test_backspaces_for_multi_unit_characters(text, count):
    assert backspaces(text) == count


def test_inserted_text_keeps_new_lines_tabs_and_emoji():
    assert insertable("a\r\n\tb\x1b\u202e" + FAMILY) == "a\n\tb" + FAMILY
    assert ends_with("Mine.\N{NO-BREAK SPACE}a\N{NO-BREAK SPACE}", " a ")


def _windows(_monkeypatch):
    box, _privacy, entry, token = spoken(SPOKEN)

    def text():
        return box.text

    return WinReplacer(entry), token, text


def _linux(monkeypatch):
    class Engine:
        def __init_subclass__(cls, **_kwargs):
            return None

    repository = ModuleType("gi.repository")
    repository.GLib = MagicMock()
    repository.GLib.timeout_add.side_effect = lambda _ms, done: done()
    repository.IBus = MagicMock(Engine=Engine, KEY_Shift_L=1, KEY_Hyper_R=2)
    repository.IBus.ModifierType.SUPER_MASK = 1
    repository.IBus.ModifierType.MOD4_MASK = 2
    gi = ModuleType("gi")
    gi.require_version = lambda *_args: None
    gi.repository = repository
    monkeypatch.setitem(sys.modules, "gi", gi)
    monkeypatch.setitem(sys.modules, "gi.repository", repository)
    for name in ("sayso.linux.ibus_engine", "sayso.linux.field_replace"):
        monkeypatch.setitem(sys.modules, name, None)
        del sys.modules[name]
    module = importlib.import_module("sayso.linux.field_replace")

    memory, box = BoxMemory(), ["Mine. " + SPOKEN]
    engine = MagicMock()
    memory.committed(engine, box[0])

    def backspace(_key, _code, state):
        if not state:
            box[0] = box[0][:-1]

    def commit(text):
        box[0] += text
        memory.committed(engine, text)

    engine.forward_key_event.side_effect = backspace
    entry = SimpleNamespace(
        private_field=False,
        focused=lambda _engine: True,
        commit=commit,
        discard_passage=lambda _token: None,
    )
    token = SimpleNamespace(
        engine=engine,
        landed=SPOKEN,
        valid=False,
        preedit_active=False,
        sensitive=False,
    )
    return module.FieldReplacer(entry, memory), token, lambda: box[0]


@pytest.mark.parametrize("platform", [_windows, _linux])
def test_both_platforms_replace_dictated_words_with_no_preview(monkeypatch, platform):
    replacer, token, text = platform(monkeypatch)
    done = []
    replacer.replace_words(token, SPOKEN, "The cat \N{GRINNING FACE}", done.append)
    assert done == [Replacement.SENT]
    assert text() == "Mine. The cat \N{GRINNING FACE}"


def test_linux_replaces_from_the_match_for_fix(monkeypatch):
    replacer, token, text = _linux(monkeypatch)
    memory, command = replacer._memory, "fix smeshion to session "
    memory.disturbed()
    replacer._entry.commit("the smeshion ended. " + command)
    token.landed = command
    source = memory.source(command, command)
    before = text()
    done = []
    replacer.replace_box(token, source, Edit(4, 12, "session"), done.append)
    assert done == [Replacement.SENT]
    assert text() == before[: -len("smeshion ended. " + command)] + "session ended. "


@pytest.mark.parametrize("platform", [_windows, _linux])
@pytest.mark.parametrize("case", ["private", "no_words", "box_differs"])
def test_both_platforms_refuse_alike(monkeypatch, platform, case):
    replacer, token, text = platform(monkeypatch)
    before, original = text(), SPOKEN
    if case == "private":
        token.sensitive = True
    elif case == "no_words":
        token.landed = ""
    else:
        replacer._memory.disturbed()
        replacer._memory.reported("something else")
        if platform is _windows:
            before = replacer._entry._native.text = "something else"
    done = []
    replacer.replace_words(token, original, "The cat.", done.append)
    assert done == [Replacement.UNTOUCHED]
    assert text() == before
