"""Production Settings QML binds one draft and writes only on validated Save."""

# ruff: noqa: S101
from PySide6.QtCore import Qt
from PySide6.QtQml import QQmlExpression, qmlContext
from PySide6.QtTest import QTest

from sayso.rubric import RULES
from sayso.ui.app import AppSession
from tests.quick_helpers import app, item
from tests.test_presentation import resources


def opened():
    session = AppSession(resources(), app())
    session.show()
    session.settings.open()
    dialog = item(session, "settingsDialog")
    dialog.open()
    QTest.qWait(300)
    return session, dialog


def test_reveal_escape_discards_every_edit(settings_files):
    session, dialog = opened()
    key = item(session, "serverKey")
    assert QQmlExpression(
        qmlContext(key), key, "echoMode === TextInput.Password"
    ).evaluate()[0]
    reveal = item(session, "revealKey")
    reveal.setProperty("checked", True)
    assert QQmlExpression(
        qmlContext(key), key, "echoMode === TextInput.Normal"
    ).evaluate()[0]
    session.settings.setRules("unsaved")
    QTest.keyClick(session.window, Qt.Key_Escape)
    QTest.qWait(300)
    assert not dialog.property("visible")
    assert session.settings.fields == {}
    assert list(settings_files.iterdir()) == []
    session.close()


def test_invalid_save_keeps_dialog_open_and_all_files_unchanged(settings_files):
    session, dialog = opened()
    editor = session.settings
    editor.setServer("address", "https://speech.example")
    editor.setServer("key", "bad secret")
    editor.setRules("edited")
    item(session, "settingsSave").clicked.emit()
    assert dialog.property("visible")
    assert "bad secret" not in editor.fields["message"]
    assert list(settings_files.iterdir()) == []
    key = item(session, "serverKey")
    key.setProperty("text", "valid-key")
    key.textEdited.emit()
    key.forceActiveFocus()
    QTest.keyClick(session.window, Qt.Key_Return)
    QTest.qWait(300)
    assert not dialog.property("visible")
    assert (settings_files / "stt.env").read_text().endswith("STT_API_KEY=valid-key\n")
    session.close()


def test_locked_groups_restore_only_on_save_and_fields_named(settings_files):
    (settings_files / "names.txt").write_bytes(b"\xff")
    (settings_files / "rules.txt").write_text("Old rules.")
    session, _dialog = opened()
    assert item(session, "namesEditor").property("readOnly")
    assert "names.txt" in session.settings.fields["message"]
    session.settings.restore()
    assert item(session, "rulesEditor").property("text") == RULES
    assert (settings_files / "rules.txt").read_text() == "Old rules."
    assert session.settings.save()
    assert not (settings_files / "rules.txt").exists()
    assert (settings_files / "names.txt").read_bytes() == b"\xff"
    session.close()


def test_restore_enabled_only_when_instructions_differ_from_built_in(settings_files):
    (settings_files / "rules.txt").write_text("Old rules.")
    session, _dialog = opened()
    restore, status = item(session, "restoreRules"), item(session, "rulesStatus")
    assert restore.property("enabled")
    assert "Differs" in status.property("text")
    session.settings.restore()
    QTest.qWait(100)
    assert not restore.property("enabled")
    assert "Matches" in status.property("text")
    item(session, "rulesEditor").setProperty("text", RULES + "\nOne more rule.")
    QTest.qWait(100)
    assert restore.property("enabled")
    session.close()
