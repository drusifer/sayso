"""Production status, grouping and empty comparison remain explicit."""

# ruff: noqa: S101
import pytest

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
