"""Stand-ins for user32, kernel32 and advapi32.

Each function is a real C function pointer whose prototype is written here from
Microsoft's documentation, not from `sayso.win.native`. Calls therefore go through
ctypes' marshalling, and memory is read back by byte offset, so a wrong structure
layout or argument type in the module shows up on Linux. Windows itself is not
imitated: this says nothing about what a real call does.
"""

# ruff: noqa: N802 - methods are named after the Win32 functions they stand in for

import ctypes
import struct
from types import SimpleNamespace

DWORD = UINT = ctypes.c_uint32
BOOL = INT = ctypes.c_int32
SHORT = ctypes.c_int16
HANDLE = PTR = ctypes.c_void_p

PROTOTYPES = {
    "OpenInputDesktop": (HANDLE, DWORD, BOOL, DWORD),
    "GetUserObjectInformationW": (BOOL, HANDLE, INT, PTR, DWORD, PTR),
    "CloseDesktop": (BOOL, HANDLE),
    "SendInput": (UINT, UINT, PTR, INT),
    "RegisterHotKey": (BOOL, HANDLE, INT, UINT, UINT),
    "UnregisterHotKey": (BOOL, HANDLE, INT),
    "PeekMessageW": (BOOL, PTR, HANDLE, UINT, UINT, UINT),
    "GetAsyncKeyState": (SHORT, INT),
    "GetForegroundWindow": (HANDLE,),
    "GetWindowThreadProcessId": (DWORD, HANDLE, PTR),
    "OpenProcess": (HANDLE, DWORD, BOOL, DWORD),
    "CloseHandle": (BOOL, HANDLE),
    "GetCurrentProcess": (HANDLE,),
    "OpenProcessToken": (BOOL, HANDLE, DWORD, PTR),
    "GetTokenInformation": (BOOL, HANDLE, INT, PTR, DWORD, PTR),
}
LIBRARIES = {
    "user32": (
        "OpenInputDesktop",
        "GetUserObjectInformationW",
        "CloseDesktop",
        "SendInput",
        "RegisterHotKey",
        "UnregisterHotKey",
        "PeekMessageW",
        "GetAsyncKeyState",
        "GetForegroundWindow",
        "GetWindowThreadProcessId",
    ),
    "kernel32": ("OpenProcess", "CloseHandle", "GetCurrentProcess"),
    "advapi32": ("OpenProcessToken", "GetTokenInformation"),
}

# 64-bit INPUT holding a KEYBDINPUT: type, pad, wVk, wScan, dwFlags, time, pad,
# dwExtraInfo, then the rest of the union (MOUSEINPUT is the larger member).
KEYBOARD_INPUT = struct.Struct("<I4xHHII4xQ8x")
MSG_SIZE = 48
OWN_PROCESS = 0xFFFFFFFFFFFFFFFF
WM_HOTKEY = 0x0312


class FakeWindows:
    def _OpenInputDesktop(self, flags, inherit, access):
        return 0 if "OpenInputDesktop" in self.fail else 123

    def _GetUserObjectInformationW(self, handle, index, buffer, size, needed):
        if "GetUserObjectInformationW" in self.fail:
            return 0
        name = ctypes.create_unicode_buffer("Default")
        ctypes.memmove(buffer, name, ctypes.sizeof(name))
        return 1

    def _CloseDesktop(self, handle):
        return 1

    def __init__(self):
        self.calls: list[tuple] = []
        self.events: list[list[tuple]] = []
        self.sizes: list[int] = []
        self.accept: int | None = None  # how many events SendInput takes
        self.taken: set[int] = set()  # virtual keys another program holds
        self.registered: dict[int, tuple[int, int]] = {}
        self.queue: list[tuple[int, int]] = []  # (message, wParam)
        self.down: set[int] = set()
        self.window: int | None = 100
        self.pid = 7
        self.elevated = {7: 0, OWN_PROCESS: 0}
        self.fail: set[str] = set()
        self.open: set[int] = set()  # handles not yet closed
        self.error = 0
        self._tokens: dict[int, int] = {}
        for library, names in LIBRARIES.items():
            functions = {name: self._function(name) for name in names}
            setattr(self, library, SimpleNamespace(**functions))

    def last_error(self):
        return self.error

    def _function(self, name):
        method = getattr(self, f"_{name}")

        def call(*args):
            self.calls.append((name, *args))
            return method(*args)

        return ctypes.CFUNCTYPE(*PROTOTYPES[name])(call)

    def _SendInput(self, count, inputs, size):
        self.sizes.append(size)
        raw = ctypes.string_at(inputs, count * size)
        self.events.append(
            [
                KEYBOARD_INPUT.unpack_from(raw, i * KEYBOARD_INPUT.size)
                for i in range(count)
            ]
        )
        return count if self.accept is None else self.accept

    def _RegisterHotKey(self, window, ident, modifiers, vk):
        if vk in self.taken:
            self.error = 1409  # ERROR_HOTKEY_ALREADY_REGISTERED
            return 0
        self.registered[ident] = (modifiers, vk)
        return 1

    def _UnregisterHotKey(self, window, ident):
        return int(self.registered.pop(ident, None) is not None)

    def _PeekMessageW(self, message, window, low, high, remove):
        if not self.queue:
            return 0
        kind, wparam = self.queue.pop(0)
        data = struct.pack("<8xI4xQ", kind, wparam).ljust(MSG_SIZE, b"\0")
        ctypes.memmove(message, data, MSG_SIZE)
        return 1

    def _GetAsyncKeyState(self, vk):
        return -32768 if vk in self.down else 1  # low bit: "pressed since"

    def _GetForegroundWindow(self):
        return self.window

    def _GetWindowThreadProcessId(self, window, pid):
        if "GetWindowThreadProcessId" in self.fail:
            return 0
        ctypes.c_uint32.from_address(pid).value = self.pid
        return 1

    def _OpenProcess(self, access, inherit, pid):
        if "OpenProcess" in self.fail:
            return None
        handle = 1000 + pid
        self.open.add(handle)
        return handle

    def _CloseHandle(self, handle):
        self.open.discard(handle)
        return 1

    def _GetCurrentProcess(self):
        return OWN_PROCESS  # a pseudo handle, never closed

    def _OpenProcessToken(self, process, access, token):
        if "OpenProcessToken" in self.fail:
            return 0
        handle = 2000 + len(self._tokens)
        self._tokens[handle] = process if process == OWN_PROCESS else process - 1000
        self.open.add(handle)
        ctypes.c_void_p.from_address(token).value = handle
        return 1

    def _GetTokenInformation(self, token, kind, info, size, returned):
        if "GetTokenInformation" in self.fail or kind != 20 or size != 4:
            return 0
        ctypes.c_uint32.from_address(info).value = self.elevated[self._tokens[token]]
        ctypes.c_uint32.from_address(returned).value = 4
        return 1
