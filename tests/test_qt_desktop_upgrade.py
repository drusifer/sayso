"""Explicit Qt setup upgrades a private fixture, never the owner's desktop."""

import pytest

pytest.importorskip("gi")  # Linux desktop bindings; absent on Windows

# ruff: noqa: S101
from unittest.mock import MagicMock

import pytest
from gi.repository import GLib
from PySide6.QtCore import QLockFile

from sayso import APP_ID
from sayso.linux import desktop_setup, former_name, shortcut
from sayso.system.launch import installed_entry
from tests.test_shortcut import FakeSettings


@pytest.fixture
def desktop(tmp_path, monkeypatch):
    config, share = tmp_path / "config", tmp_path / "share"
    config.mkdir()
    monkeypatch.setattr(desktop_setup, "config_dir", lambda: config / "sayso")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    monkeypatch.setenv("XDG_DATA_HOME", str(share))
    return config, share


def test_explicit_setup_replaces_old_service_and_preserves_settings(desktop, tmp_path):
    config, share = desktop
    app_config = config / "sayso"
    app_config.mkdir()
    (app_config / "stt.env").write_text("STT_API_KEY=unchanged\n")
    (app_config / "stt.env").chmod(0o600)
    service = share / "dbus-1/services" / f"{APP_ID}.service"
    service.parent.mkdir(parents=True)
    service.write_text("old activation entry")
    settings = FakeSettings()
    check = MagicMock()
    for _ in range(2):
        assert desktop_setup.run(share, "/private/my bin/sayso", settings, check) == 0
    assert not service.exists()
    entry = (share / "applications" / f"{APP_ID}.desktop").read_text()
    assert 'Exec="/private/my bin/sayso"\n' in entry
    assert "DBusActivatable" not in entry
    assert (
        settings.read(shortcut.OUR_PATH, "command") == '"/private/my bin/sayso" toggle'
    )
    assert (app_config / "stt.env").read_text() == "STT_API_KEY=unchanged\n"
    assert (app_config / "stt.env").stat().st_mode & 0o777 == 0o600
    assert not (config / "autostart" / f"{APP_ID}.desktop").exists()
    assert check.call_count == 2


def test_setup_refuses_live_owner_before_any_desktop_change(desktop, monkeypatch):
    _, share = desktop
    settings = MagicMock()
    check = MagicMock(side_effect=RuntimeError("Quit the running SaySo first."))
    migrate = MagicMock()
    monkeypatch.setattr(former_name, "copy_config", migrate)
    assert desktop_setup.run(share, "/private/sayso", settings, check) == 1
    assert not share.exists()
    settings.assert_not_called()
    migrate.assert_not_called()


def test_default_setup_refuses_current_qt_lock_before_any_writes(
    desktop, tmp_path, monkeypatch
):
    _, share = desktop
    root = tmp_path / "runtime"
    private = root / "sayso"
    private.mkdir(parents=True, mode=0o700)
    root.chmod(0o700)
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(root))
    lock = QLockFile(str(private / "lock"))
    assert lock.tryLock(0)
    bus = MagicMock()
    bus.call_sync.return_value = GLib.Variant("(b)", (False,))
    monkeypatch.setattr("sayso.linux.startup.Gio.bus_get_sync", lambda *_: bus)
    migrate, settings = MagicMock(), MagicMock()
    monkeypatch.setattr(former_name, "copy_config", migrate)
    try:
        assert desktop_setup.run(share, "/private/sayso", settings) == 1
        migrate.assert_not_called()
        settings.assert_not_called()
        assert not share.exists()
    finally:
        lock.unlock()


def test_saved_hold_gets_qt_background_login_and_unbound_toggle(desktop):
    config, share = desktop
    (config / "sayso").mkdir()
    (config / "sayso/talk-mode").write_text("hold\n")
    settings = FakeSettings()
    assert desktop_setup.run(share, "/private/sayso", settings, MagicMock()) == 0
    entry = config / "autostart" / f"{APP_ID}.desktop"
    assert "Exec=/private/sayso --background\n" in entry.read_text()
    assert "gdbus" not in entry.read_text()
    assert settings.read(shortcut.OUR_PATH, "binding") == ""
    desktop_setup.set_autostart(False)
    assert not entry.exists()


@pytest.mark.parametrize("unsafe", ['"', "%", "\n", "\r", "\t", "\x00"])
def test_unsafe_executable_is_rejected_without_owner_call_or_files(desktop, unsafe):
    _, share = desktop
    check = MagicMock()
    assert (
        desktop_setup.run(share, f"/private/bad{unsafe}/sayso", FakeSettings(), check)
        == 1
    )
    assert not share.exists()
    check.assert_not_called()


def test_package_has_only_qt_desktop_entry_and_icon():
    files = {path.name for path in desktop_setup.DATA.iterdir()}
    assert f"{APP_ID}.service" not in files
    assert {f"{APP_ID}.desktop", f"{APP_ID}.svg"} <= files


def test_source_detection_does_not_adopt_installed_executable(tmp_path, monkeypatch):
    executable = tmp_path / "sayso"
    executable.write_text("fixture")
    executable.chmod(0o700)
    monkeypatch.setattr(desktop_setup.shutil, "which", lambda _name: str(executable))
    assert installed_entry("/checkout/sayso/main.py") is None
    assert installed_entry(str(executable)) == str(executable)


def test_first_setup_copies_old_config_without_replacing_current(desktop):
    config, _ = desktop
    old = config / former_name.OLD_NAME
    old.mkdir()
    (old / "models.env").write_text("CODEX_MODEL=owner-choice\n")
    (old / "models.env").chmod(0o600)
    former_name.copy_config([config])
    target = config / "sayso/models.env"
    assert target.read_text() == "CODEX_MODEL=owner-choice\n"
    assert target.stat().st_mode & 0o777 == 0o600
    (old / "models.env").write_text("changed old config")
    former_name.copy_config([config])
    assert target.read_text() == "CODEX_MODEL=owner-choice\n"
