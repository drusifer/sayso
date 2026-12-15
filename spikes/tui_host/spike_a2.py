"""Phase 0, option A, part 2: real Qt audio/sounds objects + AppPresentation, polled by Textual.

No mic capture is opened and no sound is played; the core is the test suite's fake.
Run: QT_QPA_PLATFORM=offscreen PYTHONPATH=. venv/bin/python3 spikes/tui_host/spike_a2.py
"""
import asyncio
import sys

from PySide6 import QtAsyncio
from PySide6.QtCore import QCoreApplication
from textual.app import App, ComposeResult
from textual.widgets import Static

sys.path.insert(0, "tests")
from test_presentation import resources  # noqa: E402

from sayso.presentation import AppPresentation  # noqa: E402
from sayso.system.audio import AudioService  # noqa: E402
from sayso.system.sounds import Sounds  # noqa: E402


class Panel(App):
    def __init__(self, presentation):
        super().__init__()
        self.p = presentation
        self.renders = 0

    def compose(self) -> ComposeResult:
        yield Static("", id="status")
        yield Static("", id="out")

    def on_mount(self) -> None:
        self.set_interval(0.25, self.poll)
        self.poll()

    def poll(self) -> None:
        s = self.p.refresh()
        self.query_one("#status", Static).update(f"{s.microphone.title} | {s.microphone_name}")
        self.query_one("#out", Static).update(s.transcript)
        self.renders += 1


async def main() -> None:
    print("app class:", type(QCoreApplication.instance()).__name__)
    audio = AudioService()          # real QMediaDevices; no capture opened
    sounds = Sounds()               # real QMediaPlayer/QAudioOutput; nothing played
    print("default input:", repr(audio.name))
    core = resources()
    core.audio = audio
    core.sounds = sounds
    presentation = AppPresentation(core)
    app = Panel(presentation)
    async with app.run_test() as pilot:
        await asyncio.sleep(0.8)
        status = str(app.query_one("#status", Static).render())
        out = str(app.query_one("#out", Static).render())
        await pilot.press("x")
    print("status:", status, "| out:", out, "| renders:", app.renders)
    ok = app.renders >= 3 and "Mic off" in status and out == "words"
    audio.close(); sounds.close()
    print("RESULT:", "PASS" if ok else "FAIL")
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    QtAsyncio.run(main(), keep_running=False)
