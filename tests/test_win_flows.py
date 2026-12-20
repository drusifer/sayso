"""Shared cleanup, prompt and safe fix run over the actual Windows entry adapter."""

from unittest.mock import MagicMock

import pytest

from sayso.cleanup_mode import CleanupMode
from sayso.replacement import NoReplacement
from sayso.win.text_entry import WinTextEntry, Word
from tests.test_win_app import FakeNative, FakePrivacy

# Assertions describe synthetic behavior, never runtime safety controls.
# ruff: noqa: S101


def flow(tmp_path):
    entry = WinTextEntry(FakeNative(), privacy=FakePrivacy())
    cleaner = MagicMock(available=True)
    cleaner.clean.return_value = "Corrected answer."
    jobs = []
    control = CleanupMode(
        cleaner,
        entry,
        tmp_path / "mode",
        jobs.append,
        memory=entry.memory,
        replacer=NoReplacement(),
    )
    control.set_enabled(True)
    return control, entry, cleaner, jobs


def test_arrival_deadline_survives_the_shared_queue_slice(tmp_path, monkeypatch):
    clock = [10.0]
    monkeypatch.setattr("sayso.win.text_entry.monotonic", lambda: clock[0])
    control, entry, _cleaner, _jobs = flow(tmp_path)
    session = control.begin()
    session.receive(Word("stale words"))
    clock[0] += 6
    control.drain(session)
    assert entry._native.typed == []
    assert control.transcript.text == "stale words"
    assert session.token.landed == ""


@pytest.mark.parametrize("password", [False, None])
def test_focus_change_preserves_output_until_next_transcription(tmp_path, password):
    control, entry, _cleaner, _jobs = flow(tmp_path)
    control.set_enabled(False)
    session = control.begin()
    session.receive("keep these words")
    control.drain(session)
    control.release(session)
    control.finish(session)
    entry._native.window = None
    entry._privacy.element = None
    entry._privacy.password = password
    assert entry.private_field is False
    assert control.presentation_private is False
    control.sync()
    assert session.token.abandoned
    assert control.transcript.text == "keep these words"
    control.begin()
    assert control.transcript.text == ""


@pytest.mark.parametrize("words", ["some dictated text", "prompt explain this"])
def test_shared_model_result_uses_copy_recovery_without_extra_typing(tmp_path, words):
    control, entry, cleaner, jobs = flow(tmp_path)
    session = control.begin()
    session.receive(words)
    control.drain(session)
    control.release(session)
    control.finish(session)
    jobs.pop()()
    control.sync()
    assert control.result == "Corrected answer."
    assert entry._native.typed == [words]
    assert cleaner.clean.called
    assert control.can_choose


def test_fix_uses_last_dictation_and_offers_copy_without_removal(tmp_path):
    control, entry, cleaner, jobs = flow(tmp_path)
    entry.memory.remember("the smeshion ended.")
    copied = []
    control.on_correction = copied.append
    session = control.begin()
    session.receive("fix smeshion to session")
    control.drain(session)
    control.release(session)
    control.finish(session)
    assert copied == ["the session ended."]
    assert "Also delete the spoken words" in control.error
    assert entry._native.typed == ["fix smeshion to session"]
    cleaner.clean.assert_not_called()
    assert not jobs


def test_shared_runtime_composes_models_comparison_and_injected_key(
    tmp_path, monkeypatch
):
    from sayso.runtime import create_runtime

    for component in ("sounds.Sounds", "audio.AudioService", "notify.Notifications"):
        monkeypatch.setattr("sayso.system." + component, MagicMock())
    monkeypatch.setattr("sayso.runtime.config_dir", lambda: tmp_path)
    host = MagicMock(KEY_NAME="F9")
    host.create_text_entry.return_value = WinTextEntry(
        FakeNative(), privacy=FakePrivacy()
    )
    host.create_replacer.return_value = NoReplacement()
    host.filter_streams.side_effect = lambda factory: factory
    runtime = create_runtime(host)
    assert runtime.shortcut_label == "F9"
    assert runtime.cleanup.comparison is not None
    assert runtime.cleanup.memory is host.create_text_entry.return_value.memory
