"""The only Win32 code: type text, take and read a key, look at the front window.

Standard library only. Windows types are spelled with fixed widths, not
`ctypes.wintypes`, whose DWORD and LONG are 8 bytes on 64-bit Linux: this way the
tests there check the layouts Windows gets. The libraries load when `Native` is
made, so the module imports anywhere.
"""

import ctypes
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
        units = keys.units(text)
        if not units:
            return True
        events = (INPUT * (2 * len(units)))(
            *(
                INPUT(INPUT_KEYBOARD, _InputUnion(ki=KEYBDINPUT(wScan=unit, dwFlags=f)))
                for unit in units
                for f in (KEYEVENTF_UNICODE, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP)
            )
        )
        sent = self._user32.SendInput(len(events), events, sizeof(INPUT))
        return sent == len(events)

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
