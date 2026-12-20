"""Offscreen checks of clipboard ownership at restoration and quit."""

# ruff: noqa: S101

from PySide6.QtCore import QMimeData
from PySide6.QtGui import QImage

from sayso.system import qt_clipboard
from tests.quick_helpers import app


def clipboard_with_timers(monkeypatch):
    application = app()
    assert application.platformName() == "offscreen"
    jobs = []
    monkeypatch.setattr(
        qt_clipboard.QTimer, "singleShot", lambda _ms, job: jobs.append(job)
    )
    return application, application.clipboard(), jobs


def test_a_new_clipboard_item_with_the_same_text_survives_old_timer(monkeypatch):
    _application, clipboard, jobs = clipboard_with_timers(monkeypatch)
    clipboard.setText("old")
    try:
        assert qt_clipboard.paste("new", lambda: True)
        clipboard.setText("new")
        jobs.pop()()
        assert clipboard.text() == "new"
    finally:
        clipboard.clear()


def test_refused_paste_restores_clipboard_without_a_timer(monkeypatch):
    _application, clipboard, jobs = clipboard_with_timers(monkeypatch)
    clipboard.setText("old")
    try:
        assert qt_clipboard.paste("new", lambda: False) is False
        assert clipboard.text() == "old"
        assert jobs == []
    finally:
        clipboard.clear()


def test_a_later_user_image_survives_quit_after_mixed_restore(monkeypatch):
    application, clipboard, jobs = clipboard_with_timers(monkeypatch)
    mixed = QMimeData()
    mixed.setText("old")
    mixed.setHtml("<b>old</b>")
    clipboard.setMimeData(mixed)
    replacement = QImage(3, 3, QImage.Format.Format_RGB32)
    replacement.fill(0xFF123456)
    try:
        assert qt_clipboard.paste("new", lambda: True)
        jobs.pop()()
        assert clipboard.mimeData().hasHtml()
        clipboard.setImage(replacement)
        application.aboutToQuit.emit()
        assert clipboard.image() == replacement
    finally:
        clipboard.clear()
