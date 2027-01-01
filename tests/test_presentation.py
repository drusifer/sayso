"""Plain presentation actions need no toolkit or desktop services."""

# ruff: noqa: S101
from dataclasses import FrozenInstanceError
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from sayso import local_models, speech_engine
from sayso.comparison import Result
from sayso.presentation import AppPresentation, FooterState
from sayso.text_diff import ADDED


def resources():
    cleanup = SimpleNamespace(
        enabled=True,
        models=("A",),
        model="A",
        result="answer",
        diff=((ADDED, "answer"),),
        chosen="",
        comparison=None,
        mode="cleanup",
        said="said",
        old_text="old",
        unsent="",
        error=None,
        settings_error=None,
        processing=False,
        status="",
        transcript=SimpleNamespace(text="words", streamed=True),
        command_heard=False,
        presentation_key=1,
        presentation_private=False,
        can_choose=True,
        set_enabled=MagicMock(),
        set_model=MagicMock(),
        choose=MagicMock(),
    )
    return SimpleNamespace(
        cleanup=cleanup,
        dictation=MagicMock(mic_on=False, last_error=None, connected=False, level=None),
        talk_mode=MagicMock(hold=False),
        audio=SimpleNamespace(name="Test mic"),
        notifications=MagicMock(),
        close=MagicMock(),
    )


def test_snapshot_is_frozen_and_refresh_does_not_invent_user_actions():
    core = resources()
    app = AppPresentation(core)
    state = app.refresh()
    assert state.microphone.title == "Mic off"
    assert state.transcript == "words"
    assert state.cleanup.view.said == "said"
    with pytest.raises(FrozenInstanceError):
        state.transcript = "changed"
    core.cleanup.set_enabled.assert_not_called()
    core.cleanup.set_model.assert_not_called()


def test_copy_and_choice_resolve_current_core_text_and_refuse_stale_passage():
    core = resources()
    app = AppPresentation(core)
    revision = app.state.revision
    assert app.copy_result("", revision).text == "answer"
    assert app.choose_result("", revision).text == "answer"
    core.cleanup.choose.assert_called_once_with("", "answer")
    core.cleanup.presentation_key = 2  # even identical words belong to a new passage
    assert app.copy_result("", revision) is None
    assert app.choose_result("", revision) is None
    assert app.copy_recovery("old", app.state.revision).text == "old"
    assert app.copy_recovery("arbitrary", app.state.revision) is None


def test_private_transition_and_close_revoke_text_actions_and_late_correction():
    core = resources()
    copied = []
    app = AppPresentation(core, copied.append)
    revision = app.state.revision
    core.cleanup.presentation_private = True
    assert app.copy_result("", revision) is None
    assert app.state.transcript == ""
    assert app.state.cleanup.diff == ()
    core.cleanup.on_correction("private answer")
    assert copied == []
    app.close()
    app.close()
    app.toggle_mic()
    core.cleanup.on_correction("late")
    core.close.assert_called_once()
    core.dictation.toggle.assert_not_called()
    assert app.state.transcript == ""
    assert copied == []


def test_automatic_correction_is_a_host_intent_and_notice_errors_are_deduplicated():
    core = resources()
    copied = []
    app = AppPresentation(core, copied.append)
    core.cleanup.on_correction("  correction \n")
    assert copied[0].text == "  correction \n"
    core.notifications.reset_mock()
    core.dictation.last_error = "unavailable"
    app.refresh()
    app.refresh()
    core.notifications.notify.assert_called_once_with(
        "unavailable", "problem", high=True
    )


def test_transient_notice_reason_survives_reconnect_until_next_dictation():
    core = resources()
    core.cleanup.result, core.cleanup.diff, core.cleanup.old_text = "", (), ""
    app = AppPresentation(core)
    core.dictation.mic_on = True
    core.dictation.last_error = "Final transcription could not be confirmed."
    app.refresh()
    core.dictation.last_error = None
    core.dictation.connected = True
    state = app.refresh()
    assert state.error is None  # over: not a live failure any more
    assert "last words" in state.retained_notice
    core.dictation.mic_on = False
    state = app.refresh()
    assert state.error is None
    assert "Last dictation notice" in state.retained_notice
    assert state.footer.tone == "attention"
    assert state.footer.message == state.retained_notice
    core.dictation.mic_on = True
    state = app.refresh()
    assert state.retained_notice is None
    assert state.footer.tone == "active"


def test_cleanup_and_settings_reasons_remain_in_repeated_presentations():
    core = resources()
    core.cleanup.error = "Original text kept. The cleaned text is in Output text."
    core.cleanup.settings_error = "Model settings cannot be read."
    app = AppPresentation(core)
    for _ in range(3):
        message = app.refresh().cleanup.view.message
        assert core.cleanup.error in message
        assert core.cleanup.settings_error in message


def test_footer_priority_and_persistence_derive_from_existing_state():
    core = resources()
    core.cleanup.result, core.cleanup.diff, core.cleanup.old_text = "", (), ""
    app = AppPresentation(core)
    assert app.state.footer == FooterState("ready", "Ready.")
    core.dictation.mic_on = core.dictation.connected = True
    assert app.refresh().footer == FooterState("active", "Listening. Speak now.")
    core.dictation.mic_on = False
    core.cleanup.status = "Cleanup applied."
    assert app.refresh().footer == FooterState("done", "Cleanup applied.")
    core.cleanup.unsent = "kept correction"
    core.cleanup.error = "Correction interrupted."
    core.dictation.mic_on = True
    footer = app.refresh().footer  # recovery outlives the next activity
    assert footer == FooterState("attention", "Correction interrupted.")
    core.dictation.last_error = "Microphone unavailable"
    lines = app.refresh().footer.message.split("\n")
    assert lines == ["Microphone unavailable", "Correction interrupted."]
    core.cleanup.presentation_private = True
    core.cleanup.error = "Password field."
    footer = app.refresh().footer
    assert footer.tone == "attention"
    assert footer.message.startswith("Password field.")


def test_comparison_ids_resolve_only_current_results_and_core_guards_choices():
    core = resources()
    core.cleanup.comparison = SimpleNamespace(
        enabled=True, results=(Result("Other", "", ((ADDED, "trusted answer"),)),)
    )
    app = AppPresentation(core)
    revision = app.state.revision
    assert app.copy_result("Other", revision).text == "trusted answer"
    assert app.copy_result("missing", revision) is None
    core.cleanup.can_choose = False  # fix/replacement eligibility belongs to core
    assert app.choose_result("Other", revision) is None
    core.cleanup.choose.assert_not_called()
    core.cleanup.comparison.results = (Result("Other", "still working"),)
    assert app.copy_result("Other", revision) is None


def test_draft_is_gated_on_privacy_bumps_revision_and_never_copies(monkeypatch):
    monkeypatch.setattr(speech_engine, "load", lambda: speech_engine.LOCAL)
    core = resources()
    core.cleanup.transcript.draft = ""
    core.cleanup.result, core.cleanup.diff, core.cleanup.old_text = "", (), ""
    app = AppPresentation(core)
    rev0 = app.state.revision
    core.cleanup.transcript.draft = "hello draft"
    state = app.refresh()
    assert state.draft == "hello draft"
    assert state.revision > rev0
    # CopyIntent never carries draft text.
    assert app.copy_recovery("output", state.revision).text == "words"
    assert app.copy_recovery("cleaned", state.revision) is None

    rev1 = state.revision
    core.cleanup.presentation_private = True
    priv = app.refresh()
    assert priv.draft == ""
    assert priv.revision > rev1


def test_local_model_info_footer_download_cancel_and_clears_stale_error(monkeypatch):
    monkeypatch.setattr(speech_engine, "load", lambda: speech_engine.LOCAL)
    core = resources()
    core.cleanup.result, core.cleanup.diff, core.cleanup.old_text = "", (), ""
    snap = [local_models.ModelSnapshot("uncached", 0, local_models.TOTAL_BYTES, None)]
    models = MagicMock()
    models.snapshot.side_effect = lambda: snap[0]
    core.local_models = models
    core.dictation.engine_kind = "local"
    core.dictation._error = None

    app = AppPresentation(core)
    assert app.state.local_model.engine == "local"
    assert app.state.local_model.engine_label == "English (Local TinyASR)"
    assert app.state.local_model.status == "uncached"
    assert app.state.footer == FooterState("info", local_models.UNCACHED_NOTICE)

    app.download_models()
    models.start_download.assert_called_once()
    app.cancel_download()
    models.cancel.assert_called_once()

    # Loading message comes from dictation's active speech backend metadata.
    core.dictation.mic_on = True
    core.dictation.connected = False
    core.dictation.connecting_title = "Loading…"
    core.dictation.connecting_message = "Loading local speech model…"
    snap[0] = local_models.ModelSnapshot(
        "ready", local_models.TOTAL_BYTES, local_models.TOTAL_BYTES, None
    )
    loading = app.refresh()
    assert loading.microphone.title == "Loading…"
    assert loading.footer == FooterState("active", "Loading local speech model…")

    # Stale "missing or damaged" error clears via speech.recovered_error() +
    # dictation.clear_error_if() once re-download transitions to "ready".
    core.dictation.mic_on = False
    core.speech = MagicMock()
    core.speech.recovered_error.side_effect = lambda: (
        local_models.MISSING_OR_DAMAGED if snap[0].status == "ready" else None
    )
    snap[0] = local_models.ModelSnapshot(
        "error", 0, local_models.TOTAL_BYTES, local_models.MISSING_OR_DAMAGED
    )
    core.dictation._error = local_models.MISSING_OR_DAMAGED
    core.dictation.last_error = local_models.MISSING_OR_DAMAGED
    core.dictation.clear_error_if.side_effect = lambda expected: (
        setattr(core.dictation, "_error", None)
        if core.dictation._error == expected
        else None
    )
    app.refresh()
    snap[0] = local_models.ModelSnapshot(
        "ready", local_models.TOTAL_BYTES, local_models.TOTAL_BYTES, None
    )

    def sync_clear():
        core.dictation.last_error = core.dictation._error

    core.dictation.sync.side_effect = sync_clear
    recovered = app.refresh()
    core.dictation.clear_error_if.assert_called_with(local_models.MISSING_OR_DAMAGED)
    assert core.dictation._error is None
    assert recovered.error is None
    assert recovered.footer.tone == "ready"
