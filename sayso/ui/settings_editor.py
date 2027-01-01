"""QML fields edit one existing SettingsDraft; validation and writes stay there."""

from PySide6.QtCore import Property, QObject, Signal, Slot

from sayso import __version__, server_config, speech_engine
from sayso.cleanup_error import CleanupError
from sayso.rubric import RULES
from sayso.settings import (
    ENGINE_NOTE,
    HOTKEY_NOTE,
    MODELS_NOTE,
    NAMES_NOTE,
    RULES_NOTE,
    SERVER_NOTE,
    SettingsDraft,
)


class SettingsEditor(QObject):
    changed = Signal()
    saved = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._draft = None
        self._message = ""

    @Property("QVariantMap", notify=changed)
    def fields(self):
        draft = self._draft
        if draft is None:
            return {}
        return {
            "engine": draft.engine,
            "engineLabel": speech_engine.label(draft.engine),
            "engineNote": ENGINE_NOTE,
            "engineChoices": [
                {"value": code, "label": speech_engine.LABELS[code]}
                for code in speech_engine.ENGINES
            ],
            "address": draft.server[server_config.URL_VAR],
            "key": draft.server[server_config.KEY_VAR],
            "models": [
                {"name": name, "value": value} for name, value in draft.models.items()
            ],
            "rules": draft.rules,
            "builtInRules": RULES,
            "names": draft.names,
            "hotkey": draft.hotkey,
            "hotkeyNote": HOTKEY_NOTE,
            "version": __version__,
            "locked": dict(draft.locked),
            "message": self._message,
            "serverNote": SERVER_NOTE,
            "modelsNote": MODELS_NOTE,
            "rulesNote": RULES_NOTE,
            "namesNote": NAMES_NOTE,
        }

    @Slot()
    def open(self):
        self._draft = SettingsDraft()
        self._message = self._draft.warning
        self.changed.emit()

    @Slot()
    def cancel(self):
        self._draft = None
        self._message = ""
        self.changed.emit()

    @Slot(str)
    def setEngine(self, value):  # noqa: N802
        if self._draft and value in speech_engine.ENGINES:
            self._draft.engine = value
            self._message = self._draft.warning
            self.changed.emit()

    @Slot(str, str)
    def setServer(self, name, value):  # noqa: N802
        if self._draft and name in ("address", "key"):
            key = server_config.URL_VAR if name == "address" else server_config.KEY_VAR
            self._draft.server[key] = value

    @Slot(str, str)
    def setModel(self, name, value):  # noqa: N802
        if self._draft and name in self._draft.models:
            self._draft.models[name] = value

    @Slot(str)
    def setRules(self, value):  # noqa: N802
        if self._draft:
            self._draft.rules = value

    @Slot(str)
    def setHotkey(self, value):  # noqa: N802
        if self._draft:
            self._draft.hotkey = value

    @Slot(str)
    def setNames(self, value):  # noqa: N802
        if self._draft:
            self._draft.names = value

    @Slot()
    def restore(self):
        if self._draft:
            self._draft.restore_rules()
            self._message = self._draft.warning
            self.changed.emit()

    @Slot(result=bool)
    def save(self):
        if self._draft is None:
            return False
        draft = self._draft
        try:
            draft.save(
                server=draft.server,
                models=draft.models,
                rules=draft.rules,
                names=draft.names,
                hotkey_text=draft.hotkey,
                engine=draft.engine,
            )
        except (ValueError, CleanupError) as error:
            self._message = str(error)
        except OSError as error:
            self._message = f"Could not save ({type(error).__name__})."
        else:
            self.saved.emit()
            self.cancel()
            return True
        self.changed.emit()
        return False
