"""Windows desktop policy at the application boundary."""

import logging
import os
from pathlib import Path

KEY_NAME = "F9"


def create_text_entry():
    from sayso.system.qt_focus import focused
    from sayso.win.text_entry import WinTextEntry

    return WinTextEntry(local_focus=focused)


def create_replacer(entry):
    from sayso.win.replacer import WinReplacer

    return WinReplacer(entry)


def create_talk_mode(dictation, entry):
    from sayso.system.win_hotkey import WinHotkey
    from sayso.talk_mode import TalkMode

    hotkey = WinHotkey(dictation.toggle)
    hotkey.on_problem = entry.on_problem
    entry.monitor(dictation.stop)
    return TalkMode(dictation, hotkey, hotkey.set_toggle)


def prepare_environment():
    """Qt uses its ordinary Windows dispatcher and input method."""


def guard_owner(app):
    """The shared local-command server already guards Windows ownership."""


def desktop_preferences():
    return None


def copy_config():
    """There was no former-name Windows installation to migrate."""


def setup():
    print("Run sayso from this environment; Windows installer setup is not available.")
    return 0


def log_handlers():
    from sayso.system.paths import log_file

    return [logging.FileHandler(log_file("sayso.log"), encoding="utf-8")]


def sound_paths():
    media = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "Media"
    names = {
        "ready": "Speech On.wav",
        "closed": "Speech Off.wav",
        "cleanup": "Windows Ding.wav",
        "failed": "Windows Error.wav",
    }
    return {
        cue: str(media / name)
        for cue, name in names.items()
        if (media / name).is_file()
    }


def filter_streams(factory):
    from sayso.win.text_entry import Word

    def make(on_text=None, *, on_partial=None):
        wrapped = None if on_text is None else (lambda word: on_text(Word(word)))
        if on_partial is None:
            return factory(wrapped)
        return factory(wrapped, on_partial=on_partial)

    return make
