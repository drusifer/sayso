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


def test_known_password_discards_passage_before_ui_memory_or_models(tmp_path):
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
    entry.private_field = True
    session.receive("private password ")
    mode.drain(session)
    assert session.private
    assert session.text == mode.transcript.text == ""
    mode.finish(session)
    assert mode.transcript.text == ""
    assert not jobs
    cleaner.clean.assert_not_called()


def test_raw_delivery_retains_output_when_insertion_declines(tmp_path):
    entry = MagicMock(private_field=False)
    entry.commit_passage.return_value = False
    mode = CleanupMode(MagicMock(), entry, tmp_path / "mode")
    session = mode.begin()
    session.receive("ordinary ")
    mode.drain(session)
    entry.begin_passage.assert_called_once_with(preview=False)
    entry.commit_passage.assert_called_once_with(session.token, "ordinary ")
    entry.commit.assert_not_called()
    assert session.text == mode.transcript.text == "ordinary "
