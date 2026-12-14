"""Small lookup helpers for actual production Quick controls."""

from PySide6.QtCore import QObject
from PySide6.QtGui import QGuiApplication


def app():
    return QGuiApplication.instance() or QGuiApplication([])


def item(session, name):
    QGuiApplication.processEvents()
    result = session.window.findChild(QObject, name)
    pending = [session.window.contentItem()]
    while result is None and pending:
        current = pending.pop()
        if current.objectName() == name:
            result = current
        pending.extend(current.childItems())
    if result is None:
        raise AssertionError(name)
    return result
