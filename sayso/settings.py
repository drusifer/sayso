"""A settings draft: read once, validate every edit, then use existing file APIs."""

from sayso import (
    env_file,
    hotkey,
    model_names,
    names,
    rules_file,
    server_config,
    speech_engine,
)
from sayso.cleanup_error import CleanupError
from sayso.rubric import RULES

ENGINE_NOTE = (
    "Choose English (Local TinyASR) to dictate offline on CPU, or Remote Kyutai "
    "server to use your own server. Saved server settings are kept when you switch. "
    "Used from the next time you talk."
)
SERVER_NOTE = (
    "Where your speech is turned into text. A new server needs its own API key. "
    "Used from the next time you talk."
)
MODELS_NOTE = (
    "Which AI model each service uses. To go back to the default, empty the box and "
    "Save. In Gemini's name, the ending (such as -low) sets how hard it thinks."
)
RULES_NOTE = (
    "Used by every cleanup model and by Jev. Once you save a change, your copy "
    "replaces the built-in instructions until you restore them."
)
HOTKEY_NOTE = (
    "Starts and stops dictation, or is held to talk. "
    + hotkey.HELP
    + " Applied when you save."
)
NAMES_NOTE = "Words that get misheard, one per line. Lines starting # are ignored."


class SettingsDraft:
    """Unchanged and unreadable settings are never rewritten by a Save."""

    def __init__(self) -> None:
        self.locked: dict[str, str] = {}
        self._lock_env("server", server_config.CONFIG_FILE)
        self._lock_env("models", model_names.MODELS_FILE)
        self.engine = self._load_engine()
        server = server_config.load()
        self.server = {
            server_config.URL_VAR: server.url,
            server_config.KEY_VAR: server.api_key or "",
        }
        self.models = {name: model_names.current(name) for name in model_names.DEFAULTS}
        self.rules = self._load_text("rules", rules_file.current_rules)
        self.names = self._load_text("names", names.read_names_text)
        self.hotkey = hotkey.load().label
        self._server_warning = server.problem or ""
        self._engine_original = self.engine
        self._server_original = self.server.copy()
        self._models_original = self.models.copy()
        self._rules_original, self._names_original = self.rules, self.names
        self._hotkey_original = self.hotkey
        self._restored = False

    @property
    def warning(self) -> str:
        server = self._server_warning if self.engine == speech_engine.REMOTE else ""
        return "\n".join(filter(None, (*self.locked.values(), server)))

    def _load_engine(self) -> str:
        try:
            return speech_engine.load()
        except ValueError as error:
            self.locked["engine"] = str(error)
            return speech_engine.LOCAL

    def _lock_env(self, group: str, path: str) -> None:
        try:
            env_file.read_text(path)
        except ValueError as error:
            self.locked[group] = str(error)

    def _load_text(self, group: str, read) -> str:
        try:
            return read()
        except CleanupError as error:
            self.locked[group] = str(error).removesuffix(" Original text kept.")
            return ""

    def restore_rules(self) -> None:
        """An explicit restore may repair an unreadable override, only on Save."""
        self.rules = RULES
        self.locked.pop("rules", None)
        self._restored = True

    def save(
        self,
        *,
        server: dict,
        models: dict,
        rules: str,
        names: str,
        hotkey_text=None,
        engine=None,
    ) -> None:
        hotkey_text = self.hotkey if hotkey_text is None else hotkey_text
        engine = self.engine if engine is None else engine
        server_changes = self._changes(server, self._server_original)
        model_changes = self._changes(models, self._models_original)
        changed = {
            "engine": engine != self._engine_original,
            "server": bool(server_changes),
            "models": bool(model_changes),
            "rules": rules != self._rules_original or self._restored,
            "names": names != self._names_original,
            "hotkey": hotkey_text != self._hotkey_original,
        }
        for group, edited in changed.items():
            if edited and group in self.locked:
                raise ValueError(self.locked[group])
        edits = self._edits(
            changed, server_changes, model_changes, rules, names, hotkey_text, engine
        )
        # Refused values leave every file untouched. Filesystem failures are
        # reported; this is not a multi-file atomic transaction.
        for check, _write, value in edits:
            check(value)
        for _check, write, value in edits:
            write(value)

    @staticmethod
    def _changes(values: dict, original: dict) -> dict:
        return {
            name: value for name, value in values.items() if value != original[name]
        }

    def _edits(
        self, changed, server, models, rules, names_text, hotkey_text, engine
    ) -> list:
        edits = []
        if changed["engine"]:
            speech_engine.load()
            edits.append((speech_engine.check, speech_engine.save, engine))
        if changed["server"]:
            env_file.read_text(server_config.CONFIG_FILE)
            edits.append((server_config.check, server_config.save, server))
        if changed["models"]:
            env_file.read_text(model_names.MODELS_FILE)
            edits.append((model_names.check, model_names.save, models))
        if changed["rules"]:
            if not self._restored:
                rules_file.current_rules()
            edits.append((rules_file.check_rules, rules_file.save_rules, rules))
        if changed["names"]:
            names.read_names_text()
            edits.append((names.check_names, names.save_names_text, names_text))
        if changed["hotkey"]:
            edits.append((hotkey.check, hotkey.save, hotkey_text))
        return edits
