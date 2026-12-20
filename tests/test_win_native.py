"""The Win32 code against stand-in libraries (see `tests/fake_windows.py`)."""

import ctypes
import unittest
from unittest import mock

from sayso.win import keys, native
from tests.fake_windows import (
    LIBRARIES,
    OWN_PROCESS,
    PROTOTYPES,
    WM_HOTKEY,
    FakeWindows,
)

UNICODE, KEYUP = 0x0004, 0x0002
NOREPEAT = 0x4000


class NativeCase(unittest.TestCase):
    def setUp(self):
        self.windows = FakeWindows()
        self.native = native.Native(
            self.windows.user32,
            self.windows.kernel32,
            self.windows.advapi32,
            self.windows.last_error,
        )

    def called(self):
        return [call[0] for call in self.windows.calls]

    def test_desktop_probe_closes_handle_and_fails_closed(self):
        self.assertTrue(self.native.desktop_available())
        self.assertEqual(self.called()[-1], "CloseDesktop")
        self.windows.fail.add("GetUserObjectInformationW")
        self.assertFalse(self.native.desktop_available())
        self.assertEqual(self.called()[-1], "CloseDesktop")
        self.windows.fail.add("OpenInputDesktop")
        self.assertFalse(self.native.desktop_available())


@unittest.skipUnless(ctypes.sizeof(ctypes.c_void_p) == 8, "64-bit layouts")
class TestLayouts(unittest.TestCase):
    """Sizes and offsets of the 64-bit Windows structures."""

    def test_input(self):
        self.assertEqual(ctypes.sizeof(native.INPUT), 40)
        self.assertEqual(ctypes.sizeof(native.KEYBDINPUT), 24)
        self.assertEqual(ctypes.sizeof(native.MOUSEINPUT), 32)
        self.assertEqual(native.INPUT.u.offset, 8)
        self.assertEqual(native.KEYBDINPUT.wScan.offset, 2)
        self.assertEqual(native.KEYBDINPUT.dwFlags.offset, 4)
        self.assertEqual(native.KEYBDINPUT.dwExtraInfo.offset, 16)

    def test_message_and_elevation(self):
        self.assertEqual(ctypes.sizeof(native.MSG), 48)
        self.assertEqual(native.MSG.message.offset, 8)
        self.assertEqual(native.MSG.wParam.offset, 16)
        self.assertEqual(ctypes.sizeof(native.TokenElevation), 4)


class TestDeclarations(NativeCase):
    def test_every_function_has_argument_and_result_types_of_the_right_width(self):
        for library, names in LIBRARIES.items():
            for name in names:
                function = getattr(getattr(self.windows, library), name)
                result, *arguments = PROTOTYPES[name]
                self.assertIs(function.restype, result, name)
                declared = function.argtypes
                self.assertIsNotNone(declared, name)
                self.assertEqual(
                    [ctypes.sizeof(kind) for kind in declared],
                    [ctypes.sizeof(kind) for kind in arguments],
                    name,
                )


class TestLoading(unittest.TestCase):
    def test_the_real_libraries_are_loaded_so_errors_can_be_read(self):
        windows, loaded = FakeWindows(), []

        def load(name, use_last_error):
            loaded.append((name, use_last_error))
            return getattr(windows, name)

        windows.taken.add(0x78)
        with (
            mock.patch.object(ctypes, "WinDLL", load, create=True),
            mock.patch.object(
                ctypes, "get_last_error", windows.last_error, create=True
            ),
        ):
            error = native.Native().claim(1, keys.CANDIDATES[0])

        self.assertEqual(error, 1409)
        self.assertEqual(
            loaded, [("user32", True), ("kernel32", True), ("advapi32", True)]
        )


class TestTyping(NativeCase):
    def test_one_word_is_one_call_with_each_unit_down_then_up(self):
        self.assertTrue(self.native.type_text("a\u201c\U0001f600 "))

        self.assertEqual(self.called(), ["SendInput"])
        self.assertEqual(self.windows.sizes, [40])
        (events,) = self.windows.events
        expected = []
        for unit in (0x61, 0x201C, 0xD83D, 0xDE00, 0x20):
            expected.append((1, 0, unit, UNICODE, 0, 0))
            expected.append((1, 0, unit, UNICODE | KEYUP, 0, 0))
        self.assertEqual(events, expected)

    def test_a_newline_or_tab_is_never_sent(self):
        self.native.type_text("rm\r\n\tx")

        (events,) = self.windows.events
        self.assertEqual([e[2] for e in events[::2]], keys.units("rmx"))
        self.assertTrue(all(e[1] == 0 and e[3] & UNICODE for e in events))

    def test_nothing_left_to_type_makes_no_call(self):
        self.assertTrue(self.native.type_text("\n"))
        self.assertEqual(self.called(), [])

    def test_events_windows_did_not_take_are_reported(self):
        self.windows.accept = 1
        self.assertFalse(self.native.type_text("ab"))


class TestKeys(NativeCase):
    def test_a_key_is_claimed_without_repeats_and_given_back(self):
        chord = keys.CANDIDATES[2]
        self.assertEqual(self.native.claim(3, chord), 0)
        self.assertEqual(self.windows.registered, {3: (0x0003 | NOREPEAT, 0x20)})
        self.assertIsNone(self.windows.calls[0][1])  # no window: this thread

        self.native.unclaim(3)
        self.assertEqual(self.windows.registered, {})

    def test_a_taken_key_gives_the_windows_error(self):
        self.windows.taken.add(0x78)
        self.assertEqual(self.native.claim(1, keys.CANDIDATES[0]), 1409)

    def test_a_failure_without_an_error_code_is_still_a_failure(self):
        self.windows.taken.add(0x78)
        self.native = native.Native(
            self.windows.user32,
            self.windows.kernel32,
            self.windows.advapi32,
            lambda: 0,
        )
        self.assertNotEqual(self.native.claim(1, keys.CANDIDATES[0]), 0)

    def test_reading_a_hot_key_message(self):
        self.assertIsNone(self.native.pressed())
        self.windows.queue.append((WM_HOTKEY, 2))
        self.assertEqual(self.native.pressed(), 2)

        _, _, window, low, high, remove = self.windows.calls[-1]
        self.assertEqual((window, low, high, remove), (None, WM_HOTKEY, WM_HOTKEY, 1))

    def test_another_message_is_not_a_key(self):
        self.windows.queue.append((0x0012, 2))  # WM_QUIT passes any filter
        self.assertIsNone(self.native.pressed())

    def test_is_down_reads_only_the_high_bit(self):
        self.windows.down.add(0x11)
        self.assertTrue(self.native.is_down(0x11))
        self.assertFalse(self.native.is_down(0x12))


class TestForeground(NativeCase):
    def test_an_ordinary_window(self):
        self.assertEqual(self.native.foreground(), native.Window(100, False))
        self.assertEqual(self.windows.open, set())  # nothing left open

    def test_an_administrator_window(self):
        self.windows.elevated[7] = 1
        self.assertEqual(self.native.foreground(), native.Window(100, True))

    def test_no_window_in_front(self):
        self.windows.window = None
        self.assertIsNone(self.native.foreground())

    def test_any_failed_check_means_administrator(self):
        for call in (
            "GetWindowThreadProcessId",
            "OpenProcess",
            "OpenProcessToken",
            "GetTokenInformation",
        ):
            self.windows.fail = {call}
            self.assertEqual(self.native.foreground(), native.Window(100, True), call)
            self.assertEqual(self.windows.open, set(), call)

    def test_it_asks_for_no_more_access_than_it_needs(self):
        self.native.foreground()
        access = {call[0]: call[1:] for call in self.windows.calls}
        self.assertEqual(access["OpenProcess"], (0x1000, 0, 7))
        self.assertEqual(access["OpenProcessToken"][1], 0x0008)  # TOKEN_QUERY

    def test_whether_saysos_own_process_is_administrator(self):
        self.assertFalse(self.native.self_elevated())
        self.windows.elevated[OWN_PROCESS] = 1
        self.assertTrue(self.native.self_elevated())
        self.assertEqual(self.windows.open, set())


if __name__ == "__main__":
    unittest.main()
