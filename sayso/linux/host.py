"""Linux desktop policy, selected only by the application composition root."""

import os

KEY_NAME = "Super+Z"


def create_text_entry():
    from sayso.linux.ibus_engine import IBusTextEntry

    return IBusTextEntry()


def create_replacer(entry):
    from sayso.linux.field_replace import FieldReplacer

    return FieldReplacer(entry, entry.memory)


def create_talk_mode(dictation, entry):
    from sayso.linux import desktop_setup, shortcut
    from sayso.linux.ibus_engine import SaySoEngine
    from sayso.linux.portal_shortcut import PortalShortcut
    from sayso.system.launch import installed_entry
    from sayso.talk_mode import TalkMode

    portal = PortalShortcut()
    SaySoEngine.on_shortcut_key_up = portal.key_up
    return TalkMode(
        dictation,
        portal,
        shortcut.set_enabled,
        set_autostart=desktop_setup.set_autostart if installed_entry() else None,
    )


def prepare_environment():
    for variable in ("QT_IM_MODULE", "QT_IM_MODULES"):
        os.environ.pop(variable, None)


def guard_owner(app):
    from sayso.linux.startup import guard_owner as guard
    from sayso.startup_error import StartupError

    if "Glib" not in app.eventDispatcher().metaObject().className():
        raise StartupError("SaySo requires Qt's GLib event dispatcher.")
    guard()


def desktop_preferences():
    from sayso.linux.startup import desktop_preferences as preferences

    return preferences()


def copy_config():
    from sayso.linux.former_name import copy_config as copy

    copy()


def setup():
    from sayso.linux.desktop_setup import run

    return run()


def log_handlers():
    return []


def sound_paths():
    from sayso.sound_cues import system_sounds

    return system_sounds()


def filter_streams(factory):
    return factory
