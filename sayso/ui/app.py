"""Qt window lifecycle; shared state and actions live in AppPresentation."""

import os
from functools import cache
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor, QFont, QFontDatabase, QFontInfo, QPalette
from PySide6.QtQml import QQmlApplicationEngine, qmlRegisterType
from PySide6.QtQuickControls2 import QQuickStyle

from sayso.command_protocol import dispatch
from sayso.startup_error import StartupError
from sayso.system.activation import show_window
from sayso.system.signals import QuitSignals
from sayso.ui.diff_document import DiffDocument
from sayso.ui.presentation import QtAppPresentation
from sayso.ui.settings_editor import SettingsEditor

qmlRegisterType(DiffDocument, "SaySo", 1, 0, "DiffDocument")


@cache
def _arimo_family():
    """Register packaged faces inside this process; preserve OS fallback on failure."""
    directory = Path(__file__).parents[1] / "data"
    families = []
    for filename in ("Arimo.ttf", "Arimo-Italic.ttf"):
        identifier = QFontDatabase.addApplicationFont(str(directory / filename))
        if identifier < 0:
            return None
        families.extend(QFontDatabase.applicationFontFamilies(identifier))
    return "Arimo" if "Arimo" in families else None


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
    size = font.pointSizeF() if font.pointSizeF() > 0 else QFontInfo(font).pointSizeF()
    font.setPointSizeF(max(12.0, size))
    family = _arimo_family()
    if family:
        font.setFamily(family)
    return font, accent


class AppSession:
    """Own the window and host signals; every Quit path shares teardown."""

    def __init__(self, runtime, app, *, qml_path=None, preferences=None) -> None:
        self.runtime, self.app = runtime, app
        self._closed = False
        self._signals = QuitSignals()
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
        self.settings.saved.connect(runtime.talk_mode.rebind)
        self.settings.saved.connect(self.refresh)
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
        self._signals.install(self.quit)
        self.app.aboutToQuit.connect(self.close)
        self.runtime.talk_mode.start()
        if show:
            self.show()

    def show(self, token=None) -> None:
        show_window(self.window, token)

    def command(self, command) -> bool:
        return not self._closed and dispatch(command, self)

    def toggle_mic(self) -> bool:
        self.presentation.toggleMic()
        return not bool(self.presentation.plain.state.error)

    def toggle_hold(self) -> None:
        self.presentation.setHold(not self.presentation.plain.state.hold)

    def quit_soon(self) -> None:
        QTimer.singleShot(0, self.quit)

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
            self._signals.restore()
