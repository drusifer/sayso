"""Production Settings QML binds one draft and writes only on validated Save."""

# ruff: noqa: S101
from unittest.mock import MagicMock

from PySide6.QtCore import Qt
from PySide6.QtQml import QQmlExpression, qmlContext
from PySide6.QtTest import QTest

from sayso.local_models import TOTAL_BYTES, ModelSnapshot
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


def test_settings_editor_exposes_engine_and_saves_without_server_warning(
    settings_files,
):
    session, _dialog = opened()
    editor = session.settings
    fields = editor.fields
    assert fields["engine"] == "local"
    assert fields["engineLabel"] == "English (Local TinyASR)"
    assert "engineNote" in fields
    assert [c["value"] for c in fields["engineChoices"]] == ["local", "remote"]
    assert "Speech server not set up" not in fields["message"]

    editor.setEngine("remote")
    assert editor.fields["engine"] == "remote"
    assert "Speech server not set up" in editor.fields["message"]

    editor.setEngine("local")
    assert "Speech server not set up" not in editor.fields["message"]
    assert editor.save()
    assert not (settings_files / "stt.env").exists()
    assert not (settings_files / "speech-engine").exists()
    session.close()


def _is_plain_text(label):
    return QQmlExpression(
        qmlContext(label), label, "textFormat === Text.PlainText"
    ).evaluate()[0]


def test_settings_qml_speech_engine_cleanup_models_and_download_survives_close(
    settings_files,
):
    core = resources()
    models = MagicMock()
    models.snapshot.return_value = ModelSnapshot(
        status="uncached", downloaded_bytes=0, total_bytes=TOTAL_BYTES
    )
    core.local_models = models
    session = AppSession(core, app())
    session.show()
    session.settings.open()
    dialog = item(session, "settingsDialog")
    dialog.open()
    QTest.qWait(300)

    content = dialog.property("contentItem")
    assert item(session, "engineHeading").property("text") == "Speech engine"
    assert _is_plain_text(item(session, "engineHeading"))
    assert item(session, "cleanupModelsHeading").property("text") == "Cleanup models"
    engine_choice = item(session, "engineChoice")
    assert engine_choice.property("count") == 2
    assert engine_choice.property("currentValue") == "local"

    status = item(session, "settingsModelStatus")
    assert _is_plain_text(status)
    assert "en-ru-uk" not in status.property("text")
    assert "not downloaded" in status.property("text")
    download = item(session, "settingsDownloadModels")
    assert download.property("visible")
    download.clicked.emit()
    models.start_download.assert_called_once()

    models.snapshot.return_value = ModelSnapshot(
        status="downloading",
        downloaded_bytes=10 * 1024 * 1024,
        total_bytes=TOTAL_BYTES,
    )
    session.refresh()
    assert item(session, "settingsModelProgress").property("visible")
    assert item(session, "settingsCancelDownload").property("visible")
    assert "MiB" in status.property("text")

    # Closing/canceling Settings must NOT abort an intentional download.
    dialog.close()
    QTest.qWait(300)
    models.cancel.assert_not_called()

    # Re-open and test Cancel button and plain-text error rendering.
    session.settings.open()
    dialog.open()
    QTest.qWait(300)
    item(session, "settingsCancelDownload").clicked.emit()
    models.cancel.assert_called_once()

    models.snapshot.return_value = ModelSnapshot(
        status="error",
        downloaded_bytes=0,
        total_bytes=TOTAL_BYTES,
        error="<b>literal error</b>",
    )
    session.refresh()
    assert status.property("text") == "<b>literal error</b>"
    assert _is_plain_text(status)
    assert item(session, "settingsDownloadModels").property("visible")

    # Switching to Remote hides local status and shows Remote fields;
    # field values stay preserved when switching back.
    session.settings.setServer("address", "https://speech.example")
    session.settings.setEngine("remote")
    assert not item(session, "localModelSettings").property("visible")
    assert item(session, "remoteServerSection").property("visible")
    assert item(session, "serverAddress").property("text") == "https://speech.example"
    session.settings.setEngine("local")
    assert item(session, "localModelSettings").property("visible")
    assert not item(session, "remoteServerSection").property("visible")
    assert session.settings.fields["address"] == "https://speech.example"
    assert content is not None
    session.close()
