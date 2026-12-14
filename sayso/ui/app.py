"""Qt window lifecycle; shared state and actions live in AppPresentation."""

import os
import signal
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtQml import QQmlApplicationEngine, qmlRegisterType
from PySide6.QtQuickControls2 import QQuickStyle

from sayso.startup_error import StartupError
from sayso.system.activation import show_window
from sayso.ui.diff_document import DiffDocument
from sayso.ui.presentation import QtAppPresentation
from sayso.ui.settings_editor import SettingsEditor

qmlRegisterType(DiffDocument, "SaySo", 1, 0, "DiffDocument")


def _appearance(app, preferences):
    font = QFont(app.font())
    accent = app.palette().color(QPalette.ColorRole.Accent)
    if preferences is not None:
        values, color = preferences
        font.setFamily(values["family"])
        if values["absolute"]:
            font.setPixelSize(round(values["size"]))
        else:
            font.setPointSizeF(values["size"])
        font.setStyle(
            QFont.Style.StyleItalic
            if values["italic"]
            else QFont.Style.StyleOblique
            if values["oblique"]
            else QFont.Style.StyleNormal
        )
        for variation in filter(None, values["variations"].split(",")):
            tag, value = variation.split("=", 1)
            font.setVariableAxis(QFont.Tag.fromString(tag), float(value))
        if color:
            accent = QColor(color)
    # A fixed weight axis would also pin explicitly bold QML headings.
    font.setWeight(QFont.Weight.Normal)
    font.unsetVariableAxis(QFont.Tag.fromString("wght"))
    return font, accent


class AppSession:
    """Own the window and host signals; every Quit path shares teardown."""

    def __init__(self, runtime, app, *, qml_path=None, preferences=None) -> None:
        self.runtime, self.app = runtime, app
        self._closed = False
        self._signals = {}
        os.environ["QT_QUICK_CONTROLS_MATERIAL_VARIANT"] = "Dense"
        if QQuickStyle.name() != "Material":
            QQuickStyle.setStyle("Material")
        self.engine = QQmlApplicationEngine()
        font, accent = _appearance(app, preferences)
        self.engine.rootContext().setContextProperty("systemFont", font)
        self.engine.rootContext().setContextProperty("desktopAccent", accent)
        self.presentation = QtAppPresentation(runtime, self.engine)
        self.settings = SettingsEditor(self.engine)
        self.timer = self.presentation.timer
        self.meter_timer = self.presentation.meter_timer
        self.presentation.quitRequested.connect(self.quit)
        self.engine.rootContext().setContextProperty("presentation", self.presentation)
        self.engine.rootContext().setContextProperty("settingsEditor", self.settings)
        path = qml_path or Path(__file__).with_name("qml") / "Main.qml"
        self.engine.load(str(path))
        roots = self.engine.rootObjects()
        if not roots:
            # The composition owner releases runtime on constructor failure.
            self.timer.stop()
            self.meter_timer.stop()
            raise StartupError("Could not load the SaySo interface.")
        self.window = roots[0]
        self.refresh()

    def start(self, *, show=True) -> None:
        for number in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
            self._signals[number] = signal.getsignal(number)
            signal.signal(number, lambda _n, _frame: self.quit())
        self.app.aboutToQuit.connect(self.close)
        self.runtime.talk_mode.start()
        if show:
            self.show()

    def show(self, token=None) -> None:
        show_window(self.window, token)

    def command(self, command) -> bool:
        if self._closed:
            return False
        if command.verb == "show":
            self.show(command.token)
        elif command.verb == "toggle":
            self.presentation.toggleMic()
            return not bool(self.presentation.plain.state.error)
        elif command.verb == "hold-to-talk":
            self.presentation.setHold(not self.presentation.plain.state.hold)
        elif command.verb == "quit":
            QTimer.singleShot(0, self.quit)
        else:
            return False
        return True

    def refresh(self) -> None:
        self.presentation.refresh()

    def quit(self) -> None:
        try:
            self.close()
        finally:
            self.app.quit()

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            self.settings.cancel()
            self.presentation.close()
        finally:
            for number, handler in self._signals.items():
                signal.signal(number, handler)
            self._signals.clear()
