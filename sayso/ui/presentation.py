"""Qt bindings only: schedule the plain presenter and execute host clipboard work."""

from dataclasses import asdict

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot
from PySide6.QtGui import QGuiApplication

from sayso.audio_level import METER_LABELS, meter_state
from sayso.cleanup_view import CLEANUP_SUBTITLE
from sayso.comparison import WAITING
from sayso.controller import COMPARE_SUBTITLE, HOLD_LABEL, HOLD_SUBTITLE, POLL_MS
from sayso.presentation import AppPresentation
from sayso.ui.comparison_model import ComparisonModel
from sayso.ui.presentation_data import qml_value


class QtAppPresentation(QObject):
    """Expose the plain presenter to the production QML view."""

    stateChanged = Signal()  # noqa: N815 (Qt/QML API)
    meterChanged = Signal()  # noqa: N815
    quitRequested = Signal()  # noqa: N815

    def __init__(self, runtime, parent=None):
        super().__init__(parent)
        self.plain = AppPresentation(runtime, self._copy)
        self._closed = False
        self.comparisons = ComparisonModel(self)
        self._meter = {"shown": 0.0, "lit": 0, "label": "Mic level", "tone": "off"}
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(POLL_MS)
        self.meter_timer = QTimer(self)
        self.meter_timer.timeout.connect(self._update_meter)
        self.meter_timer.start(80)
        runtime.talk_mode.on_change = self.refresh
        runtime.talk_mode.on_error = runtime.notifications.notify
        runtime.dictation.on_error = lambda _reason: self.refresh()
        self._update_meter()

    @Property(QObject, constant=True)
    def comparisonModel(self):  # noqa: N802
        return self.comparisons

    @Property("QVariantMap", constant=True)
    def labels(self):
        return {
            "hold": HOLD_LABEL,
            "holdSubtitle": HOLD_SUBTITLE.replace(
                "Super+Z", getattr(self.plain.runtime, "shortcut_label", "Super+Z")
            ),
            "cleanupSubtitle": CLEANUP_SUBTITLE,
            "compareSubtitle": COMPARE_SUBTITLE,
            "waiting": WAITING,
        }

    @Property("QVariantMap", notify=stateChanged)
    def state(self):
        return qml_value(asdict(self.plain.state))

    @Property("QVariantMap", notify=meterChanged)
    def meter(self):
        return dict(self._meter)

    def _update_meter(self):
        shown, lit, tone = meter_state(self.plain.level, self._meter["shown"])
        self._meter = {
            "shown": shown,
            "lit": lit,
            "tone": tone,
            "label": METER_LABELS.get(tone, "Mic level"),
        }
        self.meterChanged.emit()

    @Slot()
    def refresh(self):
        self._publish(self.plain.refresh())

    def _publish(self, state):
        if not self._closed and state != getattr(self, "_notified", None):
            self._notified = state
            self.comparisons.update(state)
            self.stateChanged.emit()

    @Slot()
    def quit(self):
        self.quitRequested.emit()

    @Slot()
    def toggleMic(self):  # noqa: N802 (Qt/QML API)
        self._publish(self.plain.toggle_mic())

    @Slot(bool)
    def setHold(self, enabled):  # noqa: N802
        self._publish(self.plain.set_hold(enabled))

    @Slot(bool)
    def setCleanup(self, enabled):  # noqa: N802
        self._publish(self.plain.set_cleanup(enabled))

    @Slot(str)
    def setModel(self, name):  # noqa: N802
        self._publish(self.plain.set_model(name))

    @Slot(bool)
    def setCompare(self, enabled):  # noqa: N802
        self._publish(self.plain.set_compare(enabled))

    @Slot(str, bool)
    def setModelOn(self, name, enabled):  # noqa: N802
        self._publish(self.plain.set_model_on(name, enabled))

    @Slot(str, int)
    def chooseResult(self, result_id, revision):  # noqa: N802
        self._copy(self.plain.choose_result(result_id, revision))
        self._publish(self.plain.state)

    @Slot(str, int)
    def copyResult(self, result_id, revision):  # noqa: N802
        self._copy(self.plain.copy_result(result_id, revision))
        self._publish(self.plain.state)

    @Slot(str, int)
    def copyRecovery(self, kind, revision):  # noqa: N802
        self._copy(self.plain.copy_recovery(kind, revision))
        self._publish(self.plain.state)

    @Slot()
    def downloadModels(self):  # noqa: N802
        self._publish(self.plain.download_models())

    @Slot()
    def cancelDownload(self):  # noqa: N802
        self._publish(self.plain.cancel_download())

    @staticmethod
    def _copy(intent):
        if intent is not None:
            QGuiApplication.clipboard().setText(intent.text)

    def close(self):
        if not self._closed:
            self._closed = True
            self.timer.stop()
            self.meter_timer.stop()
            try:
                self.plain.close()
            finally:
                self.comparisons.update(self.plain.state)
                self.stateChanged.emit()
                self._update_meter()
