"""How the hotkey behaves: toggle the mic, or hold to talk. The choice is saved.

Toggle uses the installed GNOME shortcut, which also starts SaySo. Hold needs
the release, so it takes that key and binds it through the desktop portal. That key
then cannot start SaySo, so hold mode also starts it at login.
"""

import logging
import subprocess  # nosec B404
from collections.abc import Callable
from pathlib import Path

from sayso import hotkey
from sayso.system.paths import config_file

logger = logging.getLogger("sayso.talk_mode")

MODE_FILE = Path(config_file("talk-mode"))


def saved_hold(path: Path) -> bool:
    """The saved choice shared by startup and explicit desktop setup."""
    try:
        return path.read_text().strip() == "hold"
    except (OSError, UnicodeError):
        return False


class TalkMode:
    """Owns Super+Z for the chosen mode and gives it back on shutdown."""

    def __init__(
        self,
        dictation,
        portal,
        set_toggle_key: Callable[[bool], None],
        path: Path = MODE_FILE,
        *,
        set_autostart: Callable[[bool], None] | None = None,
    ) -> None:
        self._dictation = dictation
        self._portal = portal
        self._set_toggle_key = set_toggle_key
        self._path = path
        self._set_autostart = set_autostart
        self.hold = saved_hold(path)
        self._applied = hotkey.load()
        self.on_change: Callable[[], None] = lambda: None
        self.on_error: Callable[[str], None] = lambda _reason: None

    def start(self) -> None:
        """Takes the key for the saved mode. Also repairs it after a crash."""
        self._sync_autostart(self.hold)
        self._apply()

    def set_hold(self, hold: bool) -> None:
        if hold == self.hold:
            return
        self._switch(hold)
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text("hold\n" if hold else "toggle\n")
        except OSError:
            logger.exception("The talk mode was not saved")
        self._sync_autostart(hold)

    def rebind(self) -> None:
        """Moves the key to the saved hotkey, if it was changed."""
        if hotkey.load() != self._applied:
            self._dictation.stop()
            self._apply()

    def shutdown(self) -> None:
        """Leaves Super+Z able to start SaySo again."""
        if self.hold:
            self._portal.close()
            self._give_toggle_key(True)

    def _sync_autostart(self, hold: bool) -> None:
        """Follows the chosen mode, not a temporary fallback to toggle."""
        if self._set_autostart is None:
            return
        try:
            self._set_autostart(hold)
        except OSError:
            logger.exception("Start at login was not changed")

    def _switch(self, hold: bool) -> None:
        self._dictation.stop()
        self.hold = hold
        self.on_change()
        self._apply()

    def _apply(self) -> None:
        self._applied = hotkey.load()
        if not self.hold:
            self._portal.close()
            self._give_toggle_key(True)
        elif self._give_toggle_key(False):
            self._portal.bind(
                self._dictation.start, self._dictation.stop, self._refused
            )
        else:
            self._refused("The dictation shortcut could not be reserved.")

    def _give_toggle_key(self, enabled: bool) -> bool:
        try:
            self._set_toggle_key(enabled)
        except (OSError, subprocess.CalledProcessError):
            logger.exception("Could not change the dictation shortcut")
            return False
        return True

    def _refused(self, reason: str) -> None:
        """Falls back to toggle for this run; the saved choice is kept."""
        logger.error("Hold to talk not available: %s", reason)
        self.on_error(f"Hold to talk is not available. {reason}")
        self._switch(False)
