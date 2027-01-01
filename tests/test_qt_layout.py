"""Production status, grouping and empty comparison remain explicit."""

# ruff: noqa: S101
from unittest.mock import MagicMock

import pytest
from PySide6.QtQml import QQmlExpression, qmlContext

from sayso.local_models import TOTAL_BYTES, ModelSnapshot
from sayso.ui.app import AppSession
from tests.quick_helpers import app, item
from tests.test_presentation import resources


@pytest.mark.parametrize(
    ("on", "error", "connected", "title", "footer"),
    [
        (False, None, False, "Mic off", "Ready."),
        (True, None, True, "Mic on", "Listening. Speak now."),
        (True, None, False, "Connecting…", "Connecting to the speech server…"),
        (True, "Unavailable", False, "Not connected", "Unavailable"),
    ],
)
def test_all_microphone_states_have_visible_text(on, error, connected, title, footer):
    core = resources()
    # No cleanup result, so the footer shows the microphone state alone.
    core.cleanup.result, core.cleanup.diff, core.cleanup.old_text = "", (), ""
    core.dictation.mic_on, core.dictation.last_error = on, error
    core.dictation.connected = connected
    session = AppSession(core, app())
    session.show()
    assert item(session, "status").property("text") == title
    assert item(session, "cleanupStatus").property("text") == footer
    session.close()


def test_output_selection_is_preserved_and_replacements_start_at_top():
    core = resources()
    core.cleanup.transcript.text = "line\n" * 100
    session = AppSession(core, app())
    output = item(session, "outputText")
    output.select(3, 8)
    selected = output.property("selectedText")
    session.refresh()
    assert output.property("selectedText") == selected
    core.cleanup.transcript.streamed = True
    core.cleanup.transcript.text += "last"
    session.refresh()
    assert output.property("cursorPosition") == len(core.cleanup.transcript.text)
    core.cleanup.transcript.streamed = False
    core.cleanup.transcript.text += " replacement"
    session.refresh()
    assert output.property("cursorPosition") == 0
    session.close()


def test_single_output_copy_preserves_distinct_interrupted_recovery():
    core = resources()
    core.cleanup.transcript.text = "answer \n"
    session = AppSession(core, app())
    try:
        session.show()
        assert item(session, "copyOutput").property("visible")
        assert not item(session, "copyCleaned").property("visible")
        item(session, "copyOutput").clicked.emit()
        assert app().clipboard().text() == "answer \n"
        core.cleanup.unsent = "distinct interrupted correction \n"
        session.refresh()
        assert item(session, "copyCleaned").property("visible")
        item(session, "copyCleaned").clicked.emit()
        assert app().clipboard().text() == "distinct interrupted correction \n"
    finally:
        session.close()


def test_local_uncached_prompt_download_cancel_and_plain_draft():
    core = resources()
    core.cleanup.result, core.cleanup.diff, core.cleanup.old_text = "", (), ""
    core.cleanup.transcript.text = ""
    core.cleanup.transcript.draft = ""
    models = MagicMock()
    models.snapshot.return_value = ModelSnapshot(
        status="uncached", downloaded_bytes=0, total_bytes=TOTAL_BYTES
    )
    core.local_models = models
    session = AppSession(core, app())
    try:
        session.show()
        row = item(session, "localModelRow")
        status = item(session, "localModelStatus")
        assert row.property("visible")
        assert QQmlExpression(
            qmlContext(status), status, "textFormat === Text.PlainText"
        ).evaluate()[0]
        assert "en-ru-uk" not in status.property("text")
        assert item(session, "statusIcon").property("tone") == "info"
        assert "Mic not turned on" not in item(session, "cleanupStatus").property(
            "text"
        )
        item(session, "downloadModelsButton").clicked.emit()
        models.start_download.assert_called_once()

        models.snapshot.return_value = ModelSnapshot(
            status="downloading",
            downloaded_bytes=12 * 1024 * 1024,
            total_bytes=TOTAL_BYTES,
        )
        session.refresh()
        assert item(session, "localModelProgress").property("visible")
        assert "MiB" in status.property("text")
        item(session, "cancelDownloadButton").clicked.emit()
        models.cancel.assert_called_once()

        models.snapshot.return_value = ModelSnapshot(
            status="error",
            downloaded_bytes=0,
            total_bytes=TOTAL_BYTES,
            error="<b>broken</b>",
        )
        session.refresh()
        assert status.property("text") == "<b>broken</b>"
        assert item(session, "downloadModelsButton").property("visible")

        models.snapshot.return_value = ModelSnapshot(
            status="ready", downloaded_bytes=TOTAL_BYTES, total_bytes=TOTAL_BYTES
        )
        session.refresh()
        assert not row.property("visible")

        # Draft-only before first Commit: outputCard visible, draft plain, Copy off.
        core.cleanup.transcript.draft = "<b>draft</b>"
        session.refresh()
        draft = item(session, "outputDraft")
        assert item(session, "outputCard").property("visible")
        assert draft.property("visible")
        assert draft.property("text") == "<b>draft</b>"
        assert QQmlExpression(
            qmlContext(draft), draft, "textFormat === Text.PlainText"
        ).evaluate()[0]
        assert not item(session, "copyOutput").property("enabled")

        # Private field hides draft.
        core.cleanup.presentation_private = True
        session.refresh()
        assert not draft.property("visible")
        assert draft.property("text") == ""
    finally:
        session.close()


def test_footer_shows_active_speech_engine_plain_regular(settings_files):
    core = resources()
    session = AppSession(core, app())
    try:
        session.show()
        indicator = item(session, "speechEngineStatus")
        assert indicator.property("text") == "English (Local TinyASR)"
        assert QQmlExpression(
            qmlContext(indicator), indicator, "textFormat === Text.PlainText"
        ).evaluate()[0]
        assert indicator.property("font").weight() == 400
        assert (
            QQmlExpression(
                qmlContext(indicator), indicator, "Accessible.name"
            ).evaluate()[0]
            == "Speech engine: English (Local TinyASR)"
        )
        (settings_files / "speech-engine").write_text("remote\n")
        session.refresh()
        assert indicator.property("text") == "Remote Kyutai server"
        assert (
            QQmlExpression(
                qmlContext(indicator), indicator, "Accessible.name"
            ).evaluate()[0]
            == "Speech engine: Remote Kyutai server"
        )
    finally:
        session.close()
