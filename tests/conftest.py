"""Tests use the built-in rules, never the owner's edited copy."""

import os
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

# Qt tests never open a window on the desktop, whatever the shell has set.
os.environ["QT_QPA_PLATFORM"] = "offscreen"


@pytest.fixture(autouse=True)
def no_saved_hotkey(monkeypatch, tmp_path):
    """Tests see the default hotkey, never the owner's saved one."""
    monkeypatch.setattr("sayso.hotkey.HOTKEY_FILE", tmp_path / "hotkey")
    monkeypatch.setattr("sayso.hotkey.DEFAULT", "Super+Z")
    monkeypatch.setattr("sayso.hotkey._current", None)


@pytest.fixture(autouse=True)
def synthetic_provider_process_edge(monkeypatch, tmp_path):
    """Provider tests own their Popen fakes; native job tests call the edge directly."""
    from sayso.system import executable, procio

    real_spawn, real_resolve = procio.spawn, executable.resolve

    def resolve(name, **kwargs):
        path = Path(name)
        if path.is_relative_to(tmp_path) and path.is_file():
            return str(path)
        return real_resolve(name, **kwargs)

    def spawn(command, *, popen, **options):
        if isinstance(popen, Mock):
            import subprocess

            options.setdefault("stdin", subprocess.PIPE)
            options.setdefault("stdout", subprocess.PIPE)
            options.setdefault("stderr", subprocess.DEVNULL)
            options.setdefault("start_new_session", True)
            return popen(command, **options)
        path = Path(command[0])
        if path.is_relative_to(tmp_path) and path.is_file():
            command = [sys.executable, *command]
        elif str(path) != sys.executable:
            raise AssertionError("Test attempted a real provider launch")
        return real_spawn(command, popen=popen, **options)

    monkeypatch.setattr(procio, "spawn", spawn)
    monkeypatch.setattr(executable, "resolve", resolve)


@pytest.fixture(autouse=True)
def no_owner_server(monkeypatch, tmp_path):
    """Tests never read the owner's server address or key."""
    for name in ("CONFIG_FILE", "LEGACY_FILE"):
        target = str(tmp_path / f"{name}.env")
        monkeypatch.setattr(f"sayso.server_config.{name}", target)


@pytest.fixture(autouse=True)
def no_owner_models(monkeypatch, tmp_path):
    """Tests use the built-in model names, never the owner's choices."""
    monkeypatch.setattr("sayso.model_names.MODELS_FILE", str(tmp_path / "models.env"))


@pytest.fixture(autouse=True)
def no_owner_config_copy(monkeypatch, tmp_path):
    """Starting the app in a test never copies the owner's old settings."""
    monkeypatch.setattr(
        "sayso.linux.former_name.config_roots", lambda: [tmp_path / "cfg"]
    )


@pytest.fixture(autouse=True)
def no_owner_names(monkeypatch, tmp_path):
    """Tests never read the owner's list, and start without the built-in one."""
    monkeypatch.setattr("sayso.names.NAMES_FILE", str(tmp_path / "names.txt"))
    monkeypatch.setattr("sayso.names.BUILT_IN", "")


@pytest.fixture(autouse=True)
def no_owner_rules(monkeypatch, tmp_path):
    monkeypatch.setattr("sayso.rules_file.RULES_FILE", str(tmp_path / "rules.txt"))


@pytest.fixture(autouse=True)
def no_owner_speech_engine(monkeypatch, tmp_path):
    """Tests never read the owner's saved speech-engine selection."""
    monkeypatch.setattr(
        "sayso.speech_engine.CONFIG_FILE", str(tmp_path / "speech-engine")
    )


@pytest.fixture
def settings_files(tmp_path, monkeypatch):
    """Readable names for whole-form Qt/core settings tests, all in one sandbox."""
    for target, filename in (
        ("sayso.server_config.CONFIG_FILE", "stt.env"),
        ("sayso.server_config.LEGACY_FILE", "legacy.env"),
        ("sayso.model_names.MODELS_FILE", "models.env"),
        ("sayso.rules_file.RULES_FILE", "rules.txt"),
        ("sayso.names.NAMES_FILE", "names.txt"),
        ("sayso.speech_engine.CONFIG_FILE", "speech-engine"),
    ):
        monkeypatch.setattr(target, str(tmp_path / filename))
    return tmp_path
