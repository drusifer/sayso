"""The Windows key and text entry, with a stand-in for Win32."""

import ctypes
import unittest

import pytest

from sayso.cleanup import MAX_INPUT_CHARS
from sayso.system.win_hotkey import IDENT, WinHotkey
from sayso.win import keys
from sayso.win.host import filter_streams as filtered_streams
from sayso.win.native import MSG, WM_HOTKEY, Native, Window
from sayso.win.privacy import Focus
from sayso.win.text_entry import ADMINISTRATOR, NO_WINDOW, REFUSED, WinTextEntry, Word
from tests.quick_helpers import app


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

    def desktop_available(self):
        return True

    def foreground(self):
        return self.window

    def type_text(self, text):
        self.typed.append(text)
        return self.accepts


@pytest.fixture(scope="module", autouse=True)
def qt():
    return app()


class TestHotkey(unittest.TestCase):
    def setUp(self):
        self.native, self.events, self.problems = FakeNative(), [], []
        self.key = WinHotkey(
            lambda: self.events.append("toggle"), self.native, keys.CANDIDATES[0]
        )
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
        native = Native(
            user32=_Anything(),
            kernel32=_Anything(),
            advapi32=_Anything(),
            last_error=lambda: 0,  # `ctypes.get_last_error` exists only on Windows
        )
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
        self.privacy = FakePrivacy()
        self.entry = WinTextEntry(self.native, privacy=self.privacy)
        self.entry.on_problem = self.problems.append

    def test_words_are_typed_and_kept_without_control_characters(self):
        self.assertTrue(
            self.entry.commit_passage(self.entry.begin_passage(), "one\ntwo\t")
        )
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

    def test_only_known_private_words_are_suppressed(self):
        for password in (True, None):
            self.privacy.password = password
            token = self.entry.begin_passage()
            self.assertEqual(
                self.entry.commit_passage(token, "secret"), password is None
            )
            self.assertEqual(token.landed, "")
        self.assertEqual(len(self.problems), 1)

    def test_privacy_and_focus_revocation_stay_sticky(self):
        token = self.entry.begin_passage()
        self.privacy.password = True
        self.assertFalse(self.entry.commit_passage(token, "secret"))
        self.privacy.password = False
        self.assertFalse(self.entry.commit_passage(token, "still private"))
        self.assertTrue(token.sensitive)
        self.assertEqual(token.landed, "")
        token = self.entry.begin_passage()
        self.native.window = Window(2, elevated=False)
        self.assertFalse(self.entry.commit_passage(token, "away"))
        self.native.window = Window(1, elevated=False)
        self.assertFalse(self.entry.commit_passage(token, "back"))

    def test_released_and_changed_fields_do_not_receive_late_words(self):
        token = self.entry.begin_passage()
        self.entry.release_passage(token)
        self.assertFalse(self.entry.commit_passage(token, "late"))
        token = self.entry.begin_passage()
        self.privacy.element = object()
        self.assertFalse(self.entry.commit_passage(token, "other field"))
        self.assertEqual(self.native.typed, [])

    def test_secure_desktop_refuses_delivery(self):
        token = self.entry.begin_passage()
        self.native.desktop_available = lambda: False
        self.assertFalse(self.entry.commit_passage(token, "locked"))
        self.assertEqual(self.native.typed, [])

    def test_delivery_diagnostics_never_include_dictated_text(self):
        token = self.entry.begin_passage()
        with self.assertLogs("sayso.win.delivery", level="INFO") as captured:
            self.entry.commit_passage(token, "PRIVATE-DICTATION")
            self.entry.invalidate_passage(token)
            self.entry.commit_passage(token, "PRIVATE-DICTATION")
        messages = " ".join(captured.output)
        self.assertIn("SendInput accepted=True", messages)
        self.assertIn("passage abandoned", messages)
        self.assertNotIn("PRIVATE-DICTATION", messages)

    def test_expired_words_are_not_typed(self):
        word = Word("expired")
        word.arrived -= 6
        self.assertFalse(self.entry.commit_passage(self.entry.begin_passage(), word))
        self.assertEqual(self.native.typed, [])

    def test_public_local_focus_retains_without_uia_or_input(self):
        focus = Focus(("qt", 1, 2), False, False)
        self.entry._local_focus = lambda _window: focus
        self.privacy.focused = lambda: self.fail("own focus must not call UIA")
        token = self.entry.begin_passage()
        self.assertTrue(self.entry.commit_passage(token, "Output only"))
        self.assertEqual(token.landed, "")
        self.assertEqual(self.native.typed, [])
        self.entry._local_focus = lambda _window: Focus(("qt", 1, 3), False, False)
        self.assertIsNone(self.entry.commit_passage(token, "new target"))
        self.assertTrue(token.delivery_stopped)

    def test_public_noneditable_and_failed_input_allow_output_without_landed_text(self):
        self.privacy.focused = lambda: Focus(self.privacy.element, False, False)
        token = self.entry.begin_passage()
        self.assertTrue(self.entry.commit_passage(token, "public noneditable"))
        self.assertEqual(self.native.typed, [])
        self.assertEqual(token.landed, "")
        self.privacy.focused = lambda: Focus(self.privacy.element, False, True)
        self.native.accepts = False
        self.assertTrue(self.entry.commit_passage(token, "input refused"))
        self.assertEqual(token.landed, "")

    def test_local_private_and_unknown_withholding_is_explained(self):
        problems = []
        self.entry.on_problem = problems.append
        for password in (True, None):
            self.entry._local_focus = lambda _window, value=password: Focus(
                ("qt", 1, 2), value, False
            )
            token = self.entry.begin_passage()
            self.assertEqual(
                self.entry.commit_passage(token, "withheld"), password is None
            )
            if password is True:
                self.assertTrue(problems[-1])
            self.assertEqual(token.landed, "")
        self.assertEqual(self.native.typed, [])

    def test_live_privacy_changes_after_stop_without_another_chunk(self):
        token = self.entry.begin_passage()
        self.assertTrue(self.entry.commit_passage(token, "public"))
        self.assertEqual(token.landed, "public")
        self.entry.input_stopped(token)
        self.privacy.password = True
        self.assertTrue(self.entry.private_field)
        self.privacy.password = False
        self.assertTrue(self.entry.private_field)
        self.assertTrue(token.sensitive)
        self.assertEqual(token.landed, "")

    def test_landed_overflow_discards_buffer_without_starting_a_partial_tail(self):
        token = self.entry.begin_passage()
        for _ in range(MAX_INPUT_CHARS // 256):
            self.entry.commit_passage(token, "x" * 256)
        self.assertEqual(len(token.landed), MAX_INPUT_CHARS)
        self.entry.commit_passage(token, "overflow")
        self.assertTrue(token.overflow)
        self.assertEqual(token.landed, "")
        self.entry.commit_passage(token, "later")
        self.assertEqual(token.landed, "")

    def test_lock_poll_stops_capture_and_invalidates_passage(self):
        stopped = []
        token = self.entry.begin_passage()
        self.entry.monitor(lambda: stopped.append(True))
        self.addCleanup(self.entry.close)
        self.native.desktop_available = lambda: False
        self.entry._monitor.timeout.emit()
        self.assertTrue(token.abandoned)
        self.assertEqual(stopped, [True])

    def test_update_draft_is_explicit_noop_without_typing(self):
        token = self.entry.begin_passage()
        self.entry.update_draft(token, "intermediate words")
        self.assertEqual(self.native.typed, [])
        self.assertEqual(token.landed, "")


class FakePrivacy:
    password = False

    def __init__(self):
        self.element = object()

    def focused(self):
        return Focus(self.element, self.password)

    def edit_value(self, _identity):
        return None

    def before_caret(self, _count):
        return self.focused(), None  # a box whose text cannot be read

    def same(self, before, after):
        return before.element is after.element

    def close(self):
        pass


class TestStreams(unittest.TestCase):
    def test_words_are_filtered_before_output_text_sees_them(self):
        heard = []
        receive = filtered_streams(lambda on_text: on_text)(heard.append)
        receive("rm\n-rf\u202e ")
        self.assertEqual(heard, ["rm-rf "])

    def test_filter_streams_forwards_on_partial_only_when_provided(self):
        calls = []

        def factory(on_text, *, on_partial=None):
            calls.append((on_text, on_partial))
            return (on_text, on_partial)

        draft_cb = lambda _d: None  # noqa: E731
        wrapped_on_text, seen_partial = filtered_streams(factory)(
            lambda _w: None, on_partial=draft_cb
        )
        self.assertIsNotNone(wrapped_on_text)
        self.assertIs(seen_partial, draft_cb)
        # 1-arg factory remains supported when on_partial is None.
        self.assertIsNone(filtered_streams(lambda on_text: on_text)(None))
