"""The only Win32 code: type text, take and read a key, look at the front window.

Standard library only. Windows types are spelled with fixed widths, not
`ctypes.wintypes`, whose DWORD and LONG are 8 bytes on 64-bit Linux: this way the
tests there check the layouts Windows gets. The libraries load when `Native` is
made, so the module imports anywhere.
"""

import ctypes
import struct
from collections.abc import Callable
from ctypes import POINTER, byref, c_int, c_size_t, c_ssize_t, c_void_p, sizeof
from dataclasses import dataclass

from sayso.win import keys

BOOL = ctypes.c_int32
DWORD = UINT = ctypes.c_uint32
LONG = ctypes.c_int32
SHORT = ctypes.c_int16
WORD = ctypes.c_uint16
HANDLE = HWND = c_void_p
ULONG_PTR = WPARAM = c_size_t
LPARAM = c_ssize_t

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP, KEYEVENTF_UNICODE = 0x0002, 0x0004
BACKSPACE_SCAN, VK_V = 0x0E, 0x56
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
PM_REMOVE = 0x0001
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
TOKEN_QUERY = 0x0008
TOKEN_ELEVATION_CLASS = 20  # TOKEN_INFORMATION_CLASS.TokenElevation


class MOUSEINPUT(ctypes.Structure):
    """Never sent, but the largest member of INPUT, so it sets the size."""

    _fields_ = (
        ("dx", LONG),
        ("dy", LONG),
        ("mouseData", DWORD),
        ("dwFlags", DWORD),
        ("time", DWORD),
        ("dwExtraInfo", ULONG_PTR),
    )


class KEYBDINPUT(ctypes.Structure):
    _fields_ = (
        ("wVk", WORD),
        ("wScan", WORD),
        ("dwFlags", DWORD),
        ("time", DWORD),
        ("dwExtraInfo", ULONG_PTR),
    )


class _InputUnion(ctypes.Union):
    _fields_ = (("mi", MOUSEINPUT), ("ki", KEYBDINPUT))


class INPUT(ctypes.Structure):
    _fields_ = (("type", DWORD), ("u", _InputUnion))


class MSG(ctypes.Structure):
    _fields_ = (
        ("hwnd", HWND),
        ("message", UINT),
        ("wParam", WPARAM),
        ("lParam", LPARAM),
        ("time", DWORD),
        ("pt_x", LONG),
        ("pt_y", LONG),
    )


class TokenElevation(ctypes.Structure):
    _fields_ = (("TokenIsElevated", DWORD),)


# name: (result, arguments). Without these ctypes passes handles as 32-bit ints.
_USER32 = {
    "SendInput": (UINT, (UINT, POINTER(INPUT), c_int)),
    "RegisterHotKey": (BOOL, (HWND, c_int, UINT, UINT)),
    "UnregisterHotKey": (BOOL, (HWND, c_int)),
    "PeekMessageW": (BOOL, (POINTER(MSG), HWND, UINT, UINT, UINT)),
    "GetAsyncKeyState": (SHORT, (c_int,)),
    "GetForegroundWindow": (HWND, ()),
    "GetWindowThreadProcessId": (DWORD, (HWND, POINTER(DWORD))),
    "OpenInputDesktop": (HANDLE, (DWORD, BOOL, DWORD)),
    "GetUserObjectInformationW": (
        BOOL,
        (HANDLE, c_int, c_void_p, DWORD, POINTER(DWORD)),
    ),
    "CloseDesktop": (BOOL, (HANDLE,)),
}
_KERNEL32 = {
    "OpenProcess": (HANDLE, (DWORD, BOOL, DWORD)),
    "CloseHandle": (BOOL, (HANDLE,)),
    "GetCurrentProcess": (HANDLE, ()),
}
_ADVAPI32 = {
    "OpenProcessToken": (BOOL, (HANDLE, DWORD, POINTER(HANDLE))),
    "GetTokenInformation": (BOOL, (HANDLE, c_int, c_void_p, DWORD, POINTER(DWORD))),
}


def _characters(units: list[int]) -> list:
    """Down and up for each UTF-16 unit, typed as a character rather than a key."""
    return [
        KEYBDINPUT(wScan=unit, dwFlags=flags)
        for unit in units
        for flags in (KEYEVENTF_UNICODE, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP)
    ]


def _presses(vk: int, scan: int = 0) -> list:
    """A virtual key down and up."""
    return [
        KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags) for flags in (0, KEYEVENTF_KEYUP)
    ]


def _declare(library, functions):
    for name, (result, arguments) in functions.items():
        function = getattr(library, name)
        function.restype = result
        function.argtypes = arguments
    return library


@dataclass(frozen=True)
class Window:
    handle: int
    elevated: bool  # running as administrator, or that could not be ruled out


class Native:
    """Windows, as far as SaySo's key and typing need it. Tests pass stand-ins."""

    def __init__(
        self,
        user32=None,
        kernel32=None,
        advapi32=None,
        last_error: Callable[[], int] | None = None,
    ) -> None:
        def load(name):
            return ctypes.WinDLL(name, use_last_error=True)

        self._user32 = _declare(user32 or load("user32"), _USER32)
        self._kernel32 = _declare(kernel32 or load("kernel32"), _KERNEL32)
        self._advapi32 = _declare(advapi32 or load("advapi32"), _ADVAPI32)
        self._last_error = last_error or ctypes.get_last_error

    def type_text(self, text: str) -> bool:
        """Type `text` as characters in one call; False if Windows took less.

        Characters, not keys: whatever the keyboard layout, and nothing in `text`
        can be Enter or Tab. An administrator window swallows them with no error.
        """
        inputs = _characters(keys.units(text))
        return not inputs or self._send(inputs) == len(inputs)

    def replace_text(self, erase: int, text: str, *, paste=False) -> bool | None:
        """`erase` BackSpaces, then `text` or Ctrl+V, in one call nothing can split.

        True if all were taken, False if none, None if only some. The caller sends
        any new line or tab by pasting, never here.
        """
        inputs = _presses(keys.VK_BACK, BACKSPACE_SCAN) * erase
        data = text.encode("utf-16-le")  # not `keys.units`: that cuts at one word
        inputs += _characters([unit for (unit,) in struct.iter_unpack("<H", data)])
        if paste:
            control, v = _presses(keys.VK_CONTROL), _presses(VK_V)
            inputs += [control[0], *v, control[1]]
        if any(self.is_down(vk) for group in keys.MODIFIERS.values() for vk in group):
            return False  # a held modifier can turn BackSpace into a command
        sent = self._send(inputs) if inputs else 0
        if sent == len(inputs):
            return True
        return None if sent else False

    def _send(self, inputs: list) -> int:
        events = (INPUT * len(inputs))(
            *(INPUT(INPUT_KEYBOARD, _InputUnion(ki=each)) for each in inputs)
        )
        return self._user32.SendInput(len(events), events, sizeof(INPUT))

    def claim(self, ident: int, key: keys.Key) -> int:
        """Take `key` from every app. 0, or the Windows error that stopped it."""
        flags = key.modifiers | MOD_NOREPEAT
        if self._user32.RegisterHotKey(None, ident, flags, key.vk):
            return 0
        return self._last_error() or -1

    def unclaim(self, ident: int) -> None:
        self._user32.UnregisterHotKey(None, ident)

    def pressed(self) -> int | None:
        """The ident of a claimed key pressed since the last call, without waiting.

        Only claimed keys arrive; must be called on the thread that claimed them.
        """
        message = MSG()
        got = self._user32.PeekMessageW(
            byref(message), None, WM_HOTKEY, WM_HOTKEY, PM_REMOVE
        )
        return message.wParam if got and message.message == WM_HOTKEY else None

    def hotkey(self, message: int) -> int | None:
        """The ident of a claimed key, if the MSG at `message` says one was pressed.

        For Qt, which owns the message loop and hands each message to a filter.
        """
        msg = MSG.from_address(message)
        return msg.wParam if msg.message == WM_HOTKEY else None

    def is_down(self, vk: int) -> bool:
        return bool(self._user32.GetAsyncKeyState(vk) & 0x8000)

    def foreground(self) -> Window | None:
        handle = self._user32.GetForegroundWindow()
        if not handle:
            return None
        return Window(handle, self._window_elevated(handle))

    def self_elevated(self) -> bool:
        return self._elevated(self._kernel32.GetCurrentProcess())

    def desktop_available(self) -> bool:
        """Only the ordinary input desktop permits dictation; never switch it."""
        desktop = self._user32.OpenInputDesktop(0, False, 0x0001)
        if not desktop:
            return False
        try:
            name = ctypes.create_unicode_buffer(256)
            needed = DWORD()
            read = self._user32.GetUserObjectInformationW(
                desktop, 2, name, sizeof(name), byref(needed)
            )
            return bool(read) and name.value.casefold() == "default"
        finally:
            self._user32.CloseDesktop(desktop)

    def _window_elevated(self, handle: int) -> bool:
        pid = DWORD(0)
        self._user32.GetWindowThreadProcessId(handle, byref(pid))
        if not pid.value:
            return True
        process = self._kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value
        )
        if not process:
            return True
        try:
            return self._elevated(process)
        finally:
            self._kernel32.CloseHandle(process)

    def _elevated(self, process: int) -> bool:
        """Whether `process` runs as administrator; True if it cannot be told (H6)."""
        token = HANDLE()
        if not self._advapi32.OpenProcessToken(process, TOKEN_QUERY, byref(token)):
            return True
        try:
            info, size = TokenElevation(), DWORD()
            read = self._advapi32.GetTokenInformation(
                token,
                TOKEN_ELEVATION_CLASS,
                byref(info),
                sizeof(info),
                byref(size),
            )
            return not read or bool(info.TokenIsElevated)
        finally:
            self._kernel32.CloseHandle(token)
