"""Core retention and replacement seams without platform implementations."""

# ruff: noqa: S101
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock

from sayso.cleanup_mode import CleanupMode


def test_core_cleanup_and_fix_import_with_gi_blocked():
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys;sys.modules['gi']=None;"
            "import sayso.cleanup_mode,sayso.fix_delivery",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_negative_keep_discards_passage_before_ui_memory_or_models(tmp_path):
    entry = MagicMock(private_field=False)
    entry.begin_passage.return_value = SimpleNamespace(sensitive=False, context="")
    entry.commit_passage.side_effect = [True, False]
    cleaner = MagicMock(available=True)
    jobs = []
    replacer = MagicMock(busy=False, holds_engine=False)
    mode = CleanupMode(
        cleaner, entry, tmp_path / "mode", jobs.append, replacer=replacer
    )
    assert mode.replacer is replacer
    mode.set_enabled(True)
    session = mode.begin()
    session.receive("public ")
    mode.drain(session)
    assert mode.transcript.text == "public "
    session.receive("private password ")
    mode.drain(session)
    assert session.private
    assert session.text == mode.transcript.text == "public "
    mode.finish(session)
    assert mode.transcript.text == ""
    assert not jobs
    cleaner.clean.assert_not_called()


def test_raw_delivery_also_uses_keep_port_without_changing_idle_callback(tmp_path):
    entry = MagicMock(private_field=False)
    entry.commit_passage.return_value = False
    mode = CleanupMode(MagicMock(), entry, tmp_path / "mode")
    session = mode.begin()
    session.receive("secret ")
    mode.drain(session)
    entry.commit_passage.assert_called_once_with(None, "secret ")
    entry.commit.assert_not_called()
    assert session.text == mode.transcript.text == ""
