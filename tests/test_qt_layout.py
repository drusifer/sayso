"""Production status, grouping and empty comparison remain explicit."""

# ruff: noqa: S101
import pytest

from sayso.ui.app import AppSession
from tests.quick_helpers import app, item
from tests.test_presentation import resources


@pytest.mark.parametrize(
    ("on", "error", "connected", "title"),
    [
        (False, None, False, "Mic off"),
        (True, None, True, "Mic on"),
        (True, None, False, "Connecting…"),
        (True, "Unavailable", False, "Not connected"),
    ],
)
def test_all_microphone_states_have_visible_text(on, error, connected, title):
    core = resources()
    core.dictation.mic_on, core.dictation.last_error = on, error
    core.dictation.connected = connected
    session = AppSession(core, app())
    session.show()
    assert item(session, "status").property("text") == title
    assert item(session, "problem").property("text") == (error or "")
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
