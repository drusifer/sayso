"""Toolkit-free microphone commands and the state shared by every app shell."""

import logging
from collections.abc import Callable
from dataclasses import dataclass

logger = logging.getLogger("sayso.controller")
POLL_MS = 250
LOOK = {
    True: ("Mic on", "Stop", "audio-input-microphone-symbolic"),
    False: ("Mic off", "Start", "microphone-disabled-symbolic"),
}
CONNECTING = ("Connecting…", "Stop", "content-loading-symbolic")
OFFLINE = ("Not connected", "Stop", "network-offline-symbolic")
OFFLINE_HINT = "Your words are not being typed. Retrying…"
KEY_NAME = "Super+Z"
HINT = {
    False: f"Press {KEY_NAME} to start or stop.",
    True: f"Hold {KEY_NAME} while you speak.",
}
HOLD_LABEL = "Hold to talk"
HOLD_SUBTITLE = f"Hold {KEY_NAME} instead of toggling."
COMPARE_SUBTITLE = "Also run the other models, side by side."


@dataclass(frozen=True)
class StateView:
    """Decisions are shared; widgets only render their values."""

    title: str  # noqa: V107 - Main.qml status binding
    toggle_label: str  # noqa: V107 - Main.qml Start/Stop button
    hint: str
    toggle_visible: bool  # noqa: V107 - Main.qml Start/Stop visibility
    icon_name: str  # noqa: V107 - Main.qml bundled symbolic microphone asset
    listening: bool = False


def state_view(
    mic_on: bool,
    error: str | None,
    connected: bool,
    hold: bool,
    shortcut: str = "Super+Z",
    connecting_title: str = CONNECTING[0],
) -> StateView:
    look = LOOK[mic_on]
    if mic_on and not connected:
        look = OFFLINE if error else (connecting_title, CONNECTING[1], CONNECTING[2])
    hint = HINT[hold].replace(KEY_NAME, shortcut)
    if mic_on and not connected and error:
        hint = OFFLINE_HINT
    return StateView(
        look[0], look[1], hint, not hold or mic_on, look[2], mic_on and connected
    )


def notice(
    was_on: bool | None,
    mic_on: bool,
    error: str | None,
    hold: bool = False,
    had_error: bool = False,
) -> str | None:
    """Errors are said once; hold-to-talk does not notify on every key press."""
    if error:
        return None if had_error else error
    if was_on is None or was_on == mic_on or hold:
        return None
    return LOOK[mic_on][0]


class DictationController:
    """Own action rules independently of a GUI or an event-loop scheduler."""

    def __init__(self, dictation, talk_mode, on_change: Callable) -> None:
        self._dictation = dictation
        self._talk_mode = talk_mode
        self._on_change = on_change
        self._shown = None
        self._closed = False

    @property
    def toggle_enabled(self) -> bool:
        return not self._talk_mode.hold or self._dictation.mic_on

    def toggle(self) -> None:
        if self._closed:
            return
        if self._talk_mode.hold:
            self._dictation.stop()
        else:
            self._dictation.toggle()
        self.refresh()

    def refresh(self) -> bool:
        """Called by each shell's injected timer, always on its main thread."""
        if self._closed:
            return False
        self._dictation.sync()
        current = (
            self._dictation.mic_on,
            self._dictation.last_error,
            self._dictation.connected,
        )
        if current != self._shown:
            was_on = self._shown[0] if self._shown else None
            self._shown = current
            self._on_change(was_on, *current)
        return True

    def shutdown(self) -> None:
        if self._closed:
            return
        self._closed = True
        release_resources(self._dictation, self._talk_mode)


def release_resources(dictation, talk_mode) -> None:
    """Release independent resources even if one fails; diagnostics stay private."""
    for name, resource in (("dictation", dictation), ("shortcut", talk_mode)):
        try:
            resource.shutdown()
        except Exception:
            logger.error("Could not release %s during shutdown", name)
