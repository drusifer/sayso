"""F9 on Windows: start and stop, or hold to talk.

Stands in for both the GNOME shortcut (`set_toggle`) and the desktop portal
(`bind`, `close`) that `TalkMode` drives. The key is taken from every app while
SaySo holds it. Only that key is ever read: there is no keyboard hook.
"""

from collections.abc import Callable

from PySide6.QtCore import QAbstractNativeEventFilter, QCoreApplication, QTimer

from sayso import hotkey
from sayso.win import keys
from sayso.win.native import Native

IDENT = 1
RELEASE_POLL_MS = 30
TAKEN = "Another app already uses {name}."


def repeat(callback, interval):
    """Keep native desktop monitoring scheduled on the owning Qt thread."""
    timer = QTimer()
    timer.setInterval(interval)
    timer.timeout.connect(callback)
    timer.start()
    return timer


class _Messages(QAbstractNativeEventFilter):
    """Qt owns the message loop, so the key is noticed on its way through."""

    def __init__(self, handle: Callable[[int], None]) -> None:
        super().__init__()
        self._handle = handle

    def nativeEventFilter(self, event_type, message):  # noqa: N802,V105 - Qt callback
        if bytes(event_type) == b"windows_generic_MSG":
            self._handle(int(message))
        return False, 0


class WinHotkey:
    """One claimed key. Create and use on the Qt main thread."""

    def __init__(
        self,
        on_toggle: Callable[[], None],
        native: Native | None = None,
        key: keys.Key | None = None,
    ) -> None:
        self._on_toggle = on_toggle
        self._native = native or Native()
        self._fixed = key
        self._key = key or keys.from_hotkey(hotkey.load())
        self._claimed = False
        self._press: Callable[[], None] | None = None
        self._release: Callable[[], None] | None = None
        self.on_problem: Callable[[str], None] = lambda _reason: None
        self._timer = QTimer()
        self._timer.setInterval(RELEASE_POLL_MS)
        self._timer.timeout.connect(self.poll)
        self._filter = _Messages(self.message)
        QCoreApplication.instance().installNativeEventFilter(self._filter)

    def set_toggle(self, enabled: bool) -> None:
        """Start and stop on each press, or let the key go."""
        self.close()
        if not enabled:
            return
        if self._claim():
            self._press = self._on_toggle
        else:
            self.on_problem(TAKEN.format(name=self._key.name))

    def bind(self, on_press, on_release, on_refused) -> None:
        """Hold to talk: `on_press` when the key goes down, `on_release` when up."""
        self.close()
        if self._claim():
            self._press, self._release = on_press, on_release
        else:
            on_refused(TAKEN.format(name=self._key.name))

    def close(self) -> None:
        self._finish_hold()
        self._press = self._release = None
        if self._claimed:
            self._native.unclaim(IDENT)
            self._claimed = False

    def message(self, address: int) -> None:
        if self._native.hotkey(address) != IDENT or self._press is None:
            return
        if self._timer.isActive():
            return
        self._press()
        if self._release is not None:
            self._timer.start()

    def poll(self) -> None:
        if not all(self._native.is_down(vk) for vk in self._key.held):
            self._finish_hold()

    def _finish_hold(self) -> None:
        if not self._timer.isActive():
            return
        self._timer.stop()
        if self._release is not None:
            self._release()

    def _claim(self) -> bool:
        self._key = self._fixed or keys.from_hotkey(hotkey.load())
        self._claimed = self._native.claim(IDENT, self._key) == 0
        return self._claimed
