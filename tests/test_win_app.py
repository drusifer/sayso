"""The Windows key and text entry, with a stand-in for Win32."""

import ctypes
import unittest

import pytest
from PySide6.QtCore import QCoreApplication

from sayso.system.win_hotkey import IDENT, WinHotkey
from sayso.win.native import MSG, WM_HOTKEY, Native, Window
from sayso.win.runtime import filtered_streams
from sayso.win.text_entry import ADMINISTRATOR, NO_WINDOW, REFUSED, WinTextEntry


class FakeNative:
    def __init__(self):
        self.claims, self.typed, self.down = [], [], True
        self.refuse_claim = False
        self.window = Window(1, elevated=False)
        self.accepts = True

    def claim(self, ident, key):
        if self.refuse_claim:
            return 1409
        self.claims.append(ident)
        return 0

    def unclaim(self, ident):
        self.claims.remove(ident)

    def hotkey(self, message):
        return message

    def is_down(self, _vk):
        return self.down

    def self_elevated(self):
        return False

    def foreground(self):
        return self.window

    def type_text(self, text):
        self.typed.append(text)
        return self.accepts


@pytest.fixture(scope="module", autouse=True)
def qt():
    return QCoreApplication.instance() or QCoreApplication([])


class TestHotkey(unittest.TestCase):
    def setUp(self):
        self.native, self.events, self.problems = FakeNative(), [], []
        self.key = WinHotkey(lambda: self.events.append("toggle"), self.native)
        self.key.on_problem = self.problems.append
        self.addCleanup(self.key.close)

    def bind(self):
        self.key.bind(
            lambda: self.events.append("press"),
            lambda: self.events.append("release"),
            self.problems.append,
        )

    def test_each_press_toggles_until_the_key_is_let_go(self):
        self.key.set_toggle(True)
        self.key.message(IDENT)
        self.key.message(IDENT)
        self.key.set_toggle(False)
        self.key.message(IDENT)
        self.assertEqual(self.events, ["toggle", "toggle"])
        self.assertEqual(self.native.claims, [])

    def test_hold_releases_once_when_the_key_comes_up(self):
        self.bind()
        self.key.message(IDENT)
        self.key.poll()
        self.native.down = False
        self.key.poll()
        self.key.poll()
        self.assertEqual(self.events, ["press", "release"])

    def test_letting_the_key_go_while_held_releases(self):
        self.bind()
        self.key.message(IDENT)
        self.key.close()
        self.assertEqual(self.events, ["press", "release"])

    def test_a_taken_key_is_said_in_both_modes(self):
        self.native.refuse_claim = True
        self.key.set_toggle(True)
        self.bind()
        self.assertEqual(self.problems, ["Another app already uses F9."] * 2)

    def test_the_key_is_read_from_a_real_message(self):
        native = Native(user32=_Anything(), kernel32=_Anything(), advapi32=_Anything())
        message = MSG(message=WM_HOTKEY, wParam=IDENT)
        self.assertEqual(native.hotkey(ctypes.addressof(message)), IDENT)
        message.message = 0
        self.assertIsNone(native.hotkey(ctypes.addressof(message)))


class _Anything:
    """A library whose functions only need to accept their declarations."""

    def __getattr__(self, name):
        def function():
            return 0

        setattr(self, name, function)
        return function


class TestTextEntry(unittest.TestCase):
    def setUp(self):
        self.native, self.problems = FakeNative(), []
        self.entry = WinTextEntry(self.native)
        self.entry.on_problem = self.problems.append

    def test_words_are_typed_and_kept_without_control_characters(self):
        self.assertTrue(self.entry.commit_passage(None, "one\ntwo\t"))
        self.assertEqual(self.native.typed, ["onetwo"])

    def test_nothing_is_typed_into_an_administrator_window(self):
        self.native.window = Window(1, elevated=True)
        self.entry.commit("word")
        self.assertEqual((self.native.typed, self.problems), ([], [ADMINISTRATOR]))

    def test_no_window_and_refusal_are_said(self):
        self.native.window = None
        self.entry.commit("word")
        self.native.window, self.native.accepts = Window(1, elevated=False), False
        self.entry.commit("word")
        self.assertEqual(self.problems, [NO_WINDOW, REFUSED])


class TestStreams(unittest.TestCase):
    def test_words_are_filtered_before_output_text_sees_them(self):
        heard = []
        receive = filtered_streams(lambda on_text: on_text)(heard.append)
        receive("rm\n-rf\u202e ")
        self.assertEqual(heard, ["rm-rf "])
