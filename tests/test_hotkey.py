"""The talk hotkey is one saved text, read in each platform's own form."""

# ruff: noqa: S101
import pytest

from sayso import hotkey
from sayso.settings import SettingsDraft
from sayso.win import keys


def test_forms():
    chord = hotkey.parse("super + z")
    assert (chord.label, chord.gnome, chord.portal) == (
        "Super+Z",
        "<Super>z",
        "LOGO+z",
    )
    assert hotkey.parse("alt+ctrl+space").gnome == "<Control><Alt>space"
    assert hotkey.parse("f9").label == "F9"


@pytest.mark.parametrize("text", ["", "Z", "Ctrl", "Ctrl+Z+X", "Ctrl+Enter", "F25"])
def test_refused(text):
    with pytest.raises(ValueError, match="hotkey"):
        hotkey.parse(text)


def test_windows_key():
    key = keys.from_hotkey(hotkey.parse("Ctrl+Alt+Space"))
    assert (key.vk, key.modifiers) == (keys.VK_SPACE, keys.MOD_CONTROL | keys.MOD_ALT)
    assert keys.from_hotkey(hotkey.parse("F1")).vk == 0x70
    assert keys.from_hotkey(hotkey.parse("Ctrl+Q")).vk == ord("Q")


def test_saved_and_loaded():
    assert hotkey.load().label == "Super+Z"
    hotkey.save("ctrl+shift+d")
    assert hotkey.load().label == "Ctrl+Shift+D"
    hotkey.HOTKEY_FILE.write_text("nonsense")
    hotkey._current = None  # a fresh start reads the file again
    assert hotkey.load().label == "Super+Z"


def test_settings_save_and_refuse(settings_files):
    draft = SettingsDraft()
    values = {
        "server": draft.server,
        "models": draft.models,
        "rules": draft.rules,
        "names": draft.names,
    }
    with pytest.raises(ValueError, match="hotkey"):
        draft.save(**values, hotkey_text="Q")
    draft.save(**values, hotkey_text="Alt+Q")
    assert hotkey.load().label == "Alt+Q"
