"""Own-window metadata never needs UIA or native input."""

# ruff: noqa: S101
from sayso.system.qt_focus import focused
from sayso.ui.app import AppSession
from sayso.win.native import Window
from tests.quick_helpers import app, item
from tests.test_presentation import resources


def test_own_output_and_settings_secret_metadata(settings_files):
    session = AppSession(resources(), app())
    try:
        session.show()
        window = Window(int(session.window.winId()), False)
        output = item(session, "outputText")
        output.forceActiveFocus()
        public = focused(window)
        assert public.password is False
        assert public.editable is False
        assert focused(window).element == public.element
        session.window.contentItem().forceActiveFocus()
        assert focused(window).password is False
        assert focused(Window(window.handle + 1000000, False)) is None
        session.settings.open()
        dialog = item(session, "settingsDialog")
        dialog.open()
        key = item(session, "serverKey")
        key.forceActiveFocus()
        assert focused(window).password is True
        item(session, "revealKey").setProperty("checked", True)
        assert focused(window).password is True
        item(session, "serverAddress").forceActiveFocus()
        assert focused(window).password is False
    finally:
        session.close()
