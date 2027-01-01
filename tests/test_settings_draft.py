"""Whole-form validation uses temporary files and the existing file formats."""

# ruff: noqa: S101
import os
import re
import stat

import pytest

from sayso import names, rules_file, server_config, speech_engine
from sayso.rubric import RULES
from sayso.settings import SettingsDraft


def save(draft, **changes):
    values = {
        "server": draft.server,
        "models": draft.models,
        "rules": draft.rules,
        "names": draft.names,
    }
    draft.save(**(values | changes))


def test_open_and_unchanged_save_create_no_files(settings_files):
    draft = SettingsDraft()
    save(draft)
    assert list(settings_files.iterdir()) == []


def test_every_value_is_checked_before_any_file_is_written(settings_files):
    draft = SettingsDraft()
    with pytest.raises(ValueError, match="Names and terms"):
        save(
            draft,
            server={
                server_config.URL_VAR: "https://speech.example",
                server_config.KEY_VAR: "secret",
            },
            rules="Correct typos.",
            names="x" * (names.MAX_CHARS + 1),
        )
    assert list(settings_files.iterdir()) == []
    with pytest.raises(ValueError, match="model name"):
        save(draft, rules="Correct typos.", models=draft.models | {"Codex": "--unsafe"})
    assert list(settings_files.iterdir()) == []


def test_saves_only_edited_files_privately_and_restore_removes_override(settings_files):
    draft = SettingsDraft()
    save(
        draft,
        rules="Only typos.",
        names="SaySo\n",
        models=draft.models | {"Codex": "model-2"},
    )
    assert not (settings_files / "stt.env").exists()
    assert "CODEX_MODEL=model-2" in (settings_files / "models.env").read_text()
    for path in settings_files.iterdir():
        if os.name == "posix":
            assert stat.S_IMODE(path.stat().st_mode) == 0o600
    draft = SettingsDraft()
    draft.restore_rules()
    assert (settings_files / "rules.txt").exists()  # only Save changes disk
    save(draft)
    assert not (settings_files / "rules.txt").exists()
    assert rules_file.current_rules() == RULES


@pytest.mark.parametrize(
    ("filename", "group"),
    [
        ("stt.env", "server"),
        ("models.env", "models"),
        ("rules.txt", "rules"),
        ("names.txt", "names"),
    ],
)
def test_unreadable_group_is_locked_and_not_overwritten(
    settings_files, filename, group
):
    path = settings_files / filename
    path.write_bytes(b"\xff")
    draft = SettingsDraft()
    assert group in draft.locked
    assert filename in draft.warning
    save(draft)
    assert path.read_bytes() == b"\xff"


@pytest.mark.parametrize(
    "filename", ["stt.env", "models.env", "rules.txt", "names.txt"]
)
def test_edit_to_locked_group_blocks_every_other_write(settings_files, filename):
    path = settings_files / filename
    path.write_bytes(b"\xff")
    draft = SettingsDraft()
    before = {item.name: item.read_bytes() for item in settings_files.iterdir()}
    with pytest.raises(ValueError, match=re.escape(filename)):
        save(
            draft,
            server=draft.server | {server_config.URL_VAR: "https://new.example"},
            models=draft.models | {"Codex": "model-2"},
            rules="Only typos.",
            names="SaySo\n",
        )
    assert {item.name: item.read_bytes() for item in settings_files.iterdir()} == before


def test_legacy_key_is_not_copied_when_only_address_changes(settings_files):
    (settings_files / "legacy.env").write_text("STT_API_KEY=old-secret\n")
    draft = SettingsDraft()
    assert draft.server[server_config.KEY_VAR] == "old-secret"
    save(draft, server=draft.server | {server_config.URL_VAR: "https://new.example"})
    assert (
        settings_files / "stt.env"
    ).read_text() == "STT_SERVER_URL=https://new.example\n"


def test_invalid_saved_server_is_explained_without_echoing_secret(settings_files):
    (settings_files / "stt.env").write_text(
        "STT_SERVER_URL=https://user:secret@example.test\n"
    )
    draft = SettingsDraft()
    assert "saved server address cannot be used" in draft.warning
    assert "secret" not in draft.warning


def test_file_becoming_unreadable_after_open_blocks_all_edits(settings_files):
    draft = SettingsDraft()
    (settings_files / "models.env").write_bytes(b"\xff")
    with pytest.raises(ValueError, match=r"models\.env"):
        save(
            draft,
            server=draft.server | {server_config.URL_VAR: "https://new.example"},
            models=draft.models | {"Codex": "model-2"},
        )
    assert not (settings_files / "stt.env").exists()


def test_fresh_install_defaults_local_without_server_warning(settings_files):
    draft = SettingsDraft()
    assert draft.engine == speech_engine.LOCAL
    assert "Speech server not set up" not in draft.warning
    save(draft)
    assert list(settings_files.iterdir()) == []


def test_switching_engine_preserves_stt_env_and_legacy_key_untouched(settings_files):
    own = settings_files / "stt.env"
    legacy = settings_files / "legacy.env"
    legacy_bytes = b"STT_API_KEY=old-secret\n"
    legacy.write_bytes(legacy_bytes)
    draft = SettingsDraft()
    assert draft.engine == speech_engine.REMOTE
    draft.save(
        server=draft.server,
        models=draft.models,
        rules=draft.rules,
        names=draft.names,
        engine=speech_engine.LOCAL,
    )
    assert (settings_files / "speech-engine").read_text() == "local\n"
    assert not own.exists()
    assert legacy.read_bytes() == legacy_bytes

    reopened = SettingsDraft()
    assert reopened.engine == speech_engine.LOCAL
    assert reopened.server[server_config.KEY_VAR] == "old-secret"
    assert "Speech server not set up" not in reopened.warning
    reopened.save(
        server=reopened.server,
        models=reopened.models,
        rules=reopened.rules,
        names=reopened.names,
        engine=speech_engine.REMOTE,
    )
    assert (settings_files / "speech-engine").read_text() == "remote\n"
    assert not own.exists()
    assert legacy.read_bytes() == legacy_bytes


def test_locked_or_invalid_engine_blocks_edit_without_touching_files(settings_files):
    path = settings_files / "speech-engine"
    path.write_bytes(b"\xff")
    draft = SettingsDraft()
    assert "engine" in draft.locked
    assert "Speech engine setting" in draft.warning
    # Unchanged locked engine allows saving nothing without touching corrupt file.
    save(draft)
    assert path.read_bytes() == b"\xff"
    with pytest.raises(ValueError, match="Speech engine setting"):
        draft.save(
            server=draft.server,
            models=draft.models,
            rules="Only typos.",
            names=draft.names,
            engine=speech_engine.REMOTE,
        )
    assert path.read_bytes() == b"\xff"
    assert not (settings_files / "rules.txt").exists()

    # Becoming unreadable after open blocks every write.
    path.write_text("local\n")
    draft2 = SettingsDraft()
    path.write_bytes(b"\xff")
    with pytest.raises(ValueError, match="Speech engine setting"):
        draft2.save(
            server=draft2.server,
            models=draft2.models,
            rules="Only typos.",
            names=draft2.names,
            engine=speech_engine.REMOTE,
        )
    assert not (settings_files / "rules.txt").exists()


def test_warning_updates_when_draft_toggles_between_local_and_remote(settings_files):
    draft = SettingsDraft()
    assert draft.engine == speech_engine.LOCAL
    assert draft.warning == ""
    draft.engine = speech_engine.REMOTE
    assert "Speech server not set up" in draft.warning
    draft.engine = speech_engine.LOCAL
    assert draft.warning == ""
