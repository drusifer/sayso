"""Phase 0, option A: can Textual run on Qt's event loop (QtAsyncio) next to GLib?

Run:  QT_QPA_PLATFORM=offscreen venv/bin/python3 spikes/tui_host/spike_a.py [headless|pty]
Throwaway; the winner is rebuilt in sayso/tui/ in Phase 1.
"""

import asyncio
import sys

from gi.repository import GLib
from PySide6 import QtAsyncio
from PySide6.QtCore import QCoreApplication, QTimer
from textual.app import App, ComposeResult
from textual.widgets import Static

from sayso.ui.application import StartupError  # noqa: F401  (import check only)

seen = {"glib_idle": 0, "qtimer": 0, "textual_timer": 0, "key": None, "loop": None}


class Spike(App):
    def compose(self) -> ComposeResult:
        yield Static("spike", id="s")

    def on_mount(self) -> None:
        self.set_interval(0.05, self._tick)

    def _tick(self) -> None:
        seen["textual_timer"] += 1

    def on_key(self, event) -> None:
        seen["key"] = event.key
        if event.key == "q":
            self.exit()


def _glib_tick() -> bool:
    seen["glib_idle"] += 1
    return True


async def main_headless() -> None:
    seen["loop"] = type(asyncio.get_running_loop()).__name__
    GLib.timeout_add(20, _glib_tick)
    qtimer = QTimer()
    qtimer.timeout.connect(lambda: seen.__setitem__("qtimer", seen["qtimer"] + 1))
    qtimer.start(20)
    app = Spike()
    async with app.run_test() as pilot:
        await pilot.press("x")
        await asyncio.sleep(0.5)
    print(seen)
    print("dispatcher:", QCoreApplication.instance().eventDispatcher().__class__.__name__)
    ok = (
        seen["glib_idle"] > 3
        and seen["qtimer"] > 3
        and seen["textual_timer"] > 3
        and seen["key"] == "x"
    )
    print("RESULT:", "PASS" if ok else "FAIL")
    if not ok:
        raise SystemExit(1)


async def main_real() -> None:
    """Real driver: needs a tty. The pty harness sends 'q' to quit."""
    seen["loop"] = type(asyncio.get_running_loop()).__name__
    GLib.timeout_add(20, _glib_tick)
    await Spike().run_async()
    sys.stderr.write(f"REAL {seen}\n")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "headless"
    QtAsyncio.run(main_headless() if mode == "headless" else main_real(), keep_running=False)
