"""Speech-engine persistence and default rules using isolated temp files only."""

# ruff: noqa: S101
import os
from pathlib import Path

import pytest

from sayso import server_config, speech_engine


def test_defaults_local_when_no_engine_or_server_files_exist(tmp_path):
    engine_file = tmp_path / "speech-engine"
    own = tmp_path / "stt.env"
    legacy = tmp_path / "legacy.env"
    assert (
        speech_engine.load(
            str(engine_file), server_file=str(own), legacy_file=str(legacy)
        )
        == speech_engine.LOCAL
    )


def test_defaults_remote_when_own_stt_env_exists(tmp_path):
    engine_file = tmp_path / "speech-engine"
    own = tmp_path / "stt.env"
    own.write_text("STT_SERVER_URL=https://example.invalid\n")
    legacy = tmp_path / "legacy.env"
    assert (
        speech_engine.load(
            str(engine_file), server_file=str(own), legacy_file=str(legacy)
        )
        == speech_engine.REMOTE
    )


def test_defaults_remote_when_legacy_stt_env_exists(tmp_path):
    engine_file = tmp_path / "speech-engine"
    own = tmp_path / "stt.env"
    legacy = tmp_path / "legacy.env"
    legacy.write_text("STT_API_KEY=secret\n")
    assert (
        speech_engine.load(
            str(engine_file), server_file=str(own), legacy_file=str(legacy)
        )
        == speech_engine.REMOTE
    )


def test_defaults_ignore_directory_named_like_server_file(tmp_path):
    engine_file = tmp_path / "speech-engine"
    own = tmp_path / "stt.env"
    own.mkdir()
    legacy = tmp_path / "legacy.env"
    legacy.mkdir()
    assert (
        speech_engine.load(
            str(engine_file), server_file=str(own), legacy_file=str(legacy)
        )
        == speech_engine.LOCAL
    )


@pytest.mark.skipif(os.name == "nt", reason="POSIX symlinks")
def test_defaults_follow_regular_file_symlink_for_legacy_detection(tmp_path):
    engine_file = tmp_path / "speech-engine"
    own = tmp_path / "stt.env"
    target = tmp_path / "dotfile-stt.env"
    target.write_text("STT_API_KEY=secret\n")
    legacy = tmp_path / "legacy.env"
    legacy.symlink_to(target)
    assert (
        speech_engine.load(
            str(engine_file), server_file=str(own), legacy_file=str(legacy)
        )
        == speech_engine.REMOTE
    )


def test_default_server_paths_are_read_at_call_time(tmp_path, monkeypatch):
    engine_file = tmp_path / "speech-engine"
    own = tmp_path / "stt.env"
    legacy = tmp_path / "legacy.env"
    monkeypatch.setattr(server_config, "CONFIG_FILE", str(own))
    monkeypatch.setattr(server_config, "LEGACY_FILE", str(legacy))
    assert speech_engine.load(str(engine_file)) == speech_engine.LOCAL
    own.write_text("STT_SERVER_URL=https://example.invalid\n")
    assert speech_engine.load(str(engine_file)) == speech_engine.REMOTE


def test_save_and_load_round_trip_without_mutating_server_files(tmp_path):
    engine_file = tmp_path / "speech-engine"
    own = tmp_path / "stt.env"
    legacy = tmp_path / "legacy.env"
    own_bytes = b"STT_SERVER_URL=https://example.invalid\nSTT_API_KEY=k1\n"
    legacy_bytes = b"STT_API_KEY=legacy-k\n"
    own.write_bytes(own_bytes)
    legacy.write_bytes(legacy_bytes)

    speech_engine.save(speech_engine.LOCAL, str(engine_file))
    assert engine_file.read_text(encoding="utf-8") == "local\n"
    assert (
        speech_engine.load(
            str(engine_file), server_file=str(own), legacy_file=str(legacy)
        )
        == speech_engine.LOCAL
    )

    speech_engine.save(speech_engine.REMOTE, str(engine_file))
    assert engine_file.read_text(encoding="utf-8") == "remote\n"
    assert (
        speech_engine.load(
            str(engine_file), server_file=str(own), legacy_file=str(legacy)
        )
        == speech_engine.REMOTE
    )
    assert own.read_bytes() == own_bytes
    assert legacy.read_bytes() == legacy_bytes


@pytest.mark.parametrize(
    "bad_bytes",
    [
        b"",
        b"   \n",
        b"LOCAL\n",
        b"tinyasr\n",
        b"local\nremote\n",
        b"local\x00\n",
        b"\xff\xfe",
        b"local" + b" " * 70,
    ],
)
def test_corrupt_or_invalid_file_raises_value_error_without_echoing_value(
    tmp_path, bad_bytes
):
    engine_file = tmp_path / "speech-engine"
    engine_file.write_bytes(bad_bytes)
    with pytest.raises(ValueError, match="Speech engine setting") as caught:
        speech_engine.load(
            str(engine_file),
            server_file=str(tmp_path / "none1"),
            legacy_file=str(tmp_path / "none2"),
        )
    message = str(caught.value)
    assert str(engine_file) not in message
    assert "tinyasr" not in message
    assert "LOCAL" not in message


def test_unreadable_directory_raises_value_error_with_type_only(tmp_path):
    engine_file = tmp_path / "speech-engine"
    engine_file.mkdir()
    with pytest.raises(ValueError, match="IsADirectoryError") as caught:
        speech_engine.load(
            str(engine_file),
            server_file=str(tmp_path / "none1"),
            legacy_file=str(tmp_path / "none2"),
        )
    assert str(engine_file) not in str(caught.value)


def test_locked_permission_error_raises_value_error_without_leaking_path(
    tmp_path, monkeypatch
):
    import builtins

    engine_file = tmp_path / "speech-engine"
    engine_file.write_text("remote\n", encoding="utf-8")
    real_open = builtins.open

    def locked_open(path, *args, **kwargs):
        if str(path) == str(engine_file):
            raise PermissionError("secret-lock-detail")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", locked_open)
    with pytest.raises(ValueError, match="PermissionError") as caught:
        speech_engine.load(
            str(engine_file),
            server_file=str(tmp_path / "none1"),
            legacy_file=str(tmp_path / "none2"),
        )
    message = str(caught.value)
    assert str(engine_file) not in message
    assert "secret-lock-detail" not in message


@pytest.mark.parametrize("bad", ["", "LOCAL", "tinyasr", "local remote", "local\x00"])
def test_check_and_save_reject_values_outside_allowlist(tmp_path, bad):
    engine_file = tmp_path / "speech-engine"
    with pytest.raises(ValueError, match="'local' or 'remote'") as caught:
        speech_engine.check(bad)
    assert not engine_file.exists()
    if bad and bad.strip():
        assert bad not in str(caught.value)
    with pytest.raises(ValueError, match="'local' or 'remote'"):
        speech_engine.save(bad, str(engine_file))
    assert not engine_file.exists()


def test_save_uses_config_file_when_path_omitted(tmp_path, monkeypatch):
    target = tmp_path / "speech-engine"
    monkeypatch.setattr(speech_engine, "CONFIG_FILE", str(target))
    speech_engine.save(speech_engine.LOCAL)
    assert Path(target).read_text(encoding="utf-8") == "local\n"
    assert speech_engine.load() == speech_engine.LOCAL


def test_labels_use_expected_user_facing_copy():
    assert speech_engine.label(speech_engine.LOCAL) == "English (Local TinyASR)"
    assert speech_engine.label(speech_engine.REMOTE) == "Remote Kyutai server"
    assert "en-ru-uk" not in speech_engine.label(speech_engine.LOCAL)
    with pytest.raises(ValueError, match="'local' or 'remote'"):
        speech_engine.label("unknown")
