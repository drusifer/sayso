"""What the shared app runs on in Windows: dictation only.

No Cleanup, `prompt` or `fix` here, so no model, key or client package is loaded.
"""

import logging

from sayso import server_config
from sayso.cleanup_mode import CleanupMode
from sayso.dictation import Dictation
from sayso.runtime import Runtime, stream_factory
from sayso.sound_cues import FAILED
from sayso.stt_stream import asr_url
from sayso.system.audio import AudioService
from sayso.system.notify import Notifications
from sayso.system.paths import config_dir
from sayso.system.sounds import Sounds
from sayso.system.win_hotkey import WinHotkey
from sayso.talk_mode import TalkMode
from sayso.win.keys import clean
from sayso.win.text_entry import WinTextEntry

logger = logging.getLogger("sayso.runtime")


class NoCleaner:
    """Cleanup cannot be turned on: there is nothing to clean with."""

    available = False
    names = ()
    selected = ""

    def select(self, _name: str) -> None:
        return None

    def prepare(self) -> None:
        return None

    cancel = prepare


def filtered_streams(new_stream):
    """Filter each word on arrival, so Output text and Copy get what is typed (H1)."""

    def make(on_text):
        return new_stream(lambda word: on_text(clean(word)))

    return make


def create_runtime() -> Runtime:
    text_entry = WinTextEntry()
    sounds = Sounds()
    audio = AudioService()
    notifications = Notifications()
    text_entry.on_problem = lambda reason: notifications.notify(reason, "problem")

    server = server_config.load()
    if server.problem:
        logger.warning(server.problem)
    else:
        logger.info("Dictation server: %s", asr_url(server.url))
    cleanup = CleanupMode(
        NoCleaner(),
        text_entry,
        config_dir() / "cleanup-mode",
        memory=text_entry.memory,
    )
    dictation = Dictation(
        filtered_streams(stream_factory(text_entry, sounds, audio)),
        text_entry,
        cleanup,
        setup_problem=lambda: server_config.load().problem,
    )
    dictation.on_failed = lambda: sounds.play(FAILED)
    hotkey = WinHotkey(dictation.toggle)
    hotkey.on_problem = lambda reason: notifications.notify(reason, "problem")
    talk_mode = TalkMode(dictation, hotkey, hotkey.set_toggle)
    return Runtime(dictation, talk_mode, cleanup, sounds, audio, notifications)
