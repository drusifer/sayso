"""Read-only startup guard until setup retires the installed D-Bus service."""

import gi

gi.require_version("Pango", "1.0")
from gi.repository import Gio, GLib, Pango

from sayso import APP_ID
from sayso.startup_error import StartupError

ACCENTS = {
    "blue": "#3584e4",
    "teal": "#2190a4",
    "green": "#3a944a",
    "yellow": "#c88800",
    "orange": "#ed5b00",
    "red": "#e62d42",
    "pink": "#d56199",
    "purple": "#9141ac",
    "slate": "#6f8396",
}  # Native libadwaita accent values, not an application palette.


def desktop_preferences():
    """Read the native desktop font and accent without changing either."""
    try:
        source = Gio.SettingsSchemaSource.get_default()
        schema = source.lookup("org.gnome.desktop.interface", True) if source else None
        if schema is None:
            return None
        settings = Gio.Settings.new_full(schema, None, None)
        font = Pango.FontDescription.from_string(settings.get_string("font-name"))
        return {
            "family": font.get_family(),
            "size": font.get_size() / Pango.SCALE,
            "absolute": font.get_size_is_absolute(),
            "weight": int(font.get_weight()),
            "italic": font.get_style() == Pango.Style.ITALIC,
            "oblique": font.get_style() == Pango.Style.OBLIQUE,
            "variations": font.get_variations() or "",
        }, ACCENTS.get(settings.get_string("accent-color")) if schema.has_key(
            "accent-color"
        ) else None
    except (GLib.Error, TypeError):
        return None


def name_owned(bus, name: str = APP_ID, *, timeout_ms: int = 1000) -> bool:
    """Read one bus name without activating its service."""
    result = bus.call_sync(
        "org.freedesktop.DBus",
        "/org/freedesktop/DBus",
        "org.freedesktop.DBus",
        "NameHasOwner",
        GLib.Variant("(s)", (name,)),
        None,
        Gio.DBusCallFlags.NO_AUTO_START,
        timeout_ms,
        None,
    )
    return result.unpack()[0]


def guard_owner(bus=None) -> None:
    """Refuse an existing app; ordinary startup never stops it implicitly."""
    bus = bus if bus is not None else Gio.bus_get_sync(Gio.BusType.SESSION, None)
    if name_owned(bus):
        raise StartupError("Quit the running SaySo before starting the source app.")
