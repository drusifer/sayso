"""The terminal UI session: the Qt window's AppSession without the window, and no Qt."""

import asyncio

from sayso.command_protocol import dispatch
from sayso.presentation import AppPresentation
from sayso.system.signals import QuitSignals


class TuiSession:
    """Own the app and signals; the Qt window's AppSession, minus the window."""

    def __init__(self, runtime) -> None:
        from sayso.tui.app import SaySoTui

        self.runtime = runtime
        self.presentation = AppPresentation(runtime, self._copy_intent)
        self.app = SaySoTui(self.presentation)
        self._signals = QuitSignals()
        self._closed = False
        runtime.talk_mode.on_error = runtime.notifications.notify

    def _copy_intent(self, intent) -> None:
        from sayso.tui.clipboard import copy

        copy(intent.text, self.app.copy_to_clipboard)

    async def run(self) -> None:
        loop = asyncio.get_running_loop()
        self._signals.install(lambda: loop.call_soon_threadsafe(self.app.exit))
        self.runtime.talk_mode.start()
        await self.app.run_async()

    # Command-channel host: Super+Z runs `sayso toggle` against this process.
    def command(self, command) -> bool:
        return not self._closed and dispatch(command, self)

    def show(self, _token) -> None:
        self.app.bell()

    def toggle_mic(self) -> bool:
        return not self.presentation.toggle_mic().error

    def toggle_hold(self) -> None:
        self.presentation.set_hold(not self.presentation.state.hold)

    def quit_soon(self) -> None:
        self.app.exit()

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            self.presentation.close()
        finally:
            self._signals.restore()
