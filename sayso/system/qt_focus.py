"""Read our own Qt focus locally, without round-tripping through Windows UIA."""

from PySide6.QtGui import QAccessible, QGuiApplication
from shiboken6 import getCppPointer

from sayso.win.privacy import Focus


def focused(window):
    """None means external window; unknown own metadata must not invoke UIA."""
    app = QGuiApplication.instance()
    if not isinstance(app, QGuiApplication) or window is None:
        return None
    for candidate in app.allWindows():
        if int(candidate.winId()) == window.handle:
            return _snapshot(candidate)
    return None


def _snapshot(window):
    try:
        target = window.focusObject()
        if target is None or window.objectName() != "saysoWindow":
            return Focus(None, None, None)
        identity = ("qt", int(window.winId()), getCppPointer(target)[0])
        # The secret remains sensitive even when its Reveal checkbox is on.
        if target.objectName() == "serverKey":
            return Focus(identity, True, False)
        accessible = QAccessible.queryAccessibleInterface(target)
        if accessible is not None and accessible.isValid():
            return Focus(identity, bool(accessible.state().passwordEdit), False)
        return Focus(identity, None, False)
    except (RuntimeError, AttributeError):
        return Focus(None, None, None)
