"""Private append-only comparison history, using temporary files only."""

import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from sayso.best_cleanup import BestCleaner
from sayso.cleanup import CleanupError
from sayso.cleanup_mode import CleanupMode
from sayso.comparison import Comparison
from sayso.comparison_history import History, Run
from sayso.first_cleanup import FirstCleaner
from sayso.model_choice import ModelChoice
from sayso.model_switches import ModelSwitches
from sayso.system.paths import append_private


class TestPrivateHistory(unittest.TestCase):
    def test_primary_completion_precedes_error_formatting(self):
        clock = [1.0]

        class SlowError(CleanupError):
            def __str__(self):
                clock[0] = 9.0
                return "SECRET-ERROR"

        def fail(*args, **kwargs):
            clock[0] = 2.0
            raise SlowError()

        with tempfile.TemporaryDirectory() as directory:
            model = MagicMock(available=True)
            model.clean.side_effect = fail
            entry = MagicMock(private_field=False)
            entry.begin_passage.return_value = MagicMock(sensitive=False, context="")
            comparison = MagicMock()
            report = comparison.start.return_value
            report.measure = object()
            jobs = []
            control = CleanupMode(
                model, entry, Path(directory) / "cleanup", jobs.append, comparison
            )
            control.set_enabled(True)
            session = control.begin()
            session.receive("SECRET")
            control.finish(session)
            with patch(
                "sayso.cleanup_mode.time.monotonic", side_effect=lambda: clock[0]
            ):
                jobs.pop()()
            self.assertEqual(report.call_args.args[0], 1.0)
            self.assertEqual(report.call_args.args[3], 2.0)

    def test_cleanup_lifecycle_closes_pending_history(self):
        for outcome in ("private", "shutdown"):
            with (
                self.subTest(outcome=outcome),
                tempfile.TemporaryDirectory() as directory,
            ):
                path = Path(directory)
                model = MagicMock(available=True)
                model.name = "Gemini"
                choice = ModelChoice((model,), path / "choice", "Gemini")
                records, jobs = [], []
                comparison = Comparison(
                    (model,),
                    path / "compare",
                    primary=lambda: "Gemini",
                    history=records.append,
                )
                comparison.set_enabled(True)
                entry = MagicMock(private_field=False)
                entry.begin_passage.return_value = MagicMock(
                    sensitive=False, context=""
                )
                control = CleanupMode(
                    choice, entry, path / "cleanup", jobs.append, comparison
                )
                control.set_enabled(True)
                session = control.begin()
                session.receive("SECRET")
                control.finish(session)
                self.assertEqual(len(records), 1)
                if outcome == "private":
                    entry.private_field = True
                    control.sync()
                else:
                    control.shutdown()
                self.assertEqual(records[-1]["outcome"], outcome)
                self.assertEqual([r["event"] for r in records], ["start", "finish"])
                self.assertNotIn("SECRET", str(records))

    def test_first_keeps_slow_candidate_pending_until_deadline(self):
        with tempfile.TemporaryDirectory() as directory:
            release = threading.Event()
            self.addCleanup(release.set)
            a, b = MagicMock(available=True), MagicMock(available=True)
            a.name, b.name = "Gemini", "Codex"
            a.clean.return_value = "SECRET-ANSWER"
            b.clean.side_effect = lambda *args, **kwargs: release.wait(5) and "LATE"
            first = FirstCleaner((a, b), ModelSwitches(Path(directory) / "off"))
            records = []
            comparison = Comparison(
                (a, b),
                Path(directory) / "compare",
                primary=lambda: first.name,
                groups=(first,),
                history=records.append,
            )
            comparison.set_enabled(True)
            report = comparison.start("SECRET", "")
            run = report.measure
            self.assertEqual(first.clean("SECRET", measure=run), "SECRET-ANSWER")
            self.assertEqual(len(records), 1)
            control = CleanupMode(
                first, MagicMock(), Path(directory) / "cleanup", comparison=comparison
            )
            with patch(
                "sayso.comparison.time.monotonic", return_value=run.started + 41
            ):
                control.sync()
            self.assertEqual(records[-1]["selected_models"], ["Gemini"])
            self.assertEqual(records[-1]["candidates"][1]["outcome"], "timeout")

    def test_failing_sink_leaves_actual_comparison_result_visible(self):
        with tempfile.TemporaryDirectory() as directory:
            model = MagicMock(available=True)
            model.name = "Gemini"
            comparison = Comparison(
                (model,),
                Path(directory) / "compare",
                primary=lambda: "Gemini",
                history=MagicMock(side_effect=OSError("SECRET")),
            )
            comparison.set_enabled(True)
            report = comparison.start("before", "")
            report(1, "after", None, report.measure.started + 1)
            self.assertTrue(comparison.results[0].diff)
            self.assertEqual(comparison.results[0].name, "Gemini")

    def record(self):
        records = []
        Run(("Gemini",), "Gemini", "cleanup", records.append)
        return records[0]

    def test_schema_rejects_content_and_unregistered_values(self):
        for key, value in (
            ("text", "SECRET"),
            ("primary", "SECRET"),
            ("mode", "SECRET"),
            ("judge_ms", float("nan")),
        ):
            record = self.record()
            record[key] = value
            with patch("sayso.comparison_history.append_private") as append:
                History(Path("unused"))(record)
                append.assert_not_called()

    def test_comparison_supersedes_same_text_and_ignores_late_primary(self):
        with tempfile.TemporaryDirectory() as directory:
            records = []
            model = MagicMock(available=True)
            model.name = "A"
            compare = Comparison(
                (model,),
                Path(directory) / "compare",
                primary=lambda: "A",
                history=records.append,
            )
            compare.set_enabled(True)
            old = compare.start("SECRET-TEXT", "SECRET-CONTEXT")
            current = compare.start("SECRET-TEXT", "SECRET-CONTEXT")
            old(1, "SECRET-OLD", "SECRET-ERROR", old.measure.started + 1)
            current(2, "SECRET-NEW", None, current.measure.started + 2)
            self.assertEqual(
                [r["event"] for r in records], ["start", "finish", "start", "finish"]
            )
            self.assertEqual(records[1]["outcome"], "superseded")
            self.assertEqual(records[3]["outcome"], "completed")
            self.assertNotIn("SECRET", str(records))

    def test_pending_comparison_closes_at_deadline_without_view_poll(self):
        with tempfile.TemporaryDirectory() as directory:
            records = []
            model = MagicMock(available=True)
            model.name = "A"
            compare = Comparison(
                (model,),
                Path(directory) / "compare",
                primary=lambda: "A",
                history=records.append,
            )
            compare.set_enabled(True)
            report = compare.start("SECRET-TEXT", "")
            with patch(
                "sayso.comparison.time.monotonic",
                return_value=report.measure.started + 41,
            ):
                compare.sync()
                compare.sync()
            self.assertEqual(len(records), 2)
            self.assertEqual(records[-1]["candidates"][0]["outcome"], "timeout")

    def test_real_group_records_scores_without_source_or_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            records = []
            a, b = MagicMock(available=True), MagicMock(available=True)
            a.name, b.name = "A", "B"
            a.clean.return_value, b.clean.return_value = "SECRET-A", "SECRET-B"
            judge = MagicMock()
            judge.pick.return_value = (1, [0.2, 0.8])
            best = BestCleaner((a, b), judge, ModelSwitches(Path(directory) / "off"))
            run = Run(("A", "B"), best.name, "cleanup", records.append)
            self.assertEqual(
                best.clean("SECRET-TEXT", "SECRET-CONTEXT", measure=run), "SECRET-B"
            )
            self.assertEqual(records[-1]["judge_status"], "scored")
            self.assertEqual(records[-1]["selected_models"], ["B"])
            self.assertNotIn("SECRET", str(records))
            a.clean.assert_called_once()
            b.clean.assert_called_once()
            judge.pick.assert_called_once()

    def test_failed_judge_is_not_a_completed_scored_comparison(self):
        records = []
        run = Run(("A",), "Best (Jev)", "cleanup", records.append)
        run.measure(model="A", seconds=1, completed=run.started + 1, outcome="success")
        run.decision(judge_status="invalid_scores")
        self.assertEqual(records[-1]["outcome"], "failed")
        self.assertEqual(records[-1]["selected_models"], [])

    def test_run_orders_completions_and_freezes_terminal_record(self):
        records = []
        run = Run(("A", "B"), "Best (Jev)", "cleanup", records.append)
        run.measure(model="A", seconds=2, completed=run.started + 2, outcome="success")
        run.measure(model="B", seconds=1, completed=run.started + 1, outcome="success")
        run.decision(
            selected=("B",),
            reason="completion_tie",
            scores={"A": 0.5, "B": 0.5},
            judge_status="scored",
        )
        run.finish("cancelled")
        run.measure(model="A", seconds=0, completed=run.started, outcome="failed")
        self.assertEqual([r["event"] for r in records], ["start", "finish"])
        self.assertEqual(records[-1]["selected_models"], ["B"])
        self.assertEqual(
            [c["completion_order"] for c in records[-1]["candidates"]], [2, 1]
        )
        self.assertEqual(
            [c["selected"] for c in records[-1]["candidates"]], [False, True]
        )
        self.assertEqual(records[0]["candidates"][0]["outcome"], "pending")

    def test_interrupted_run_classifies_pending_and_keeps_identity_separate(self):
        records = []
        a = Run(("A",), "A", "cleanup", records.append)
        b = Run(("A",), "A", "cleanup", records.append)
        a.finish("superseded")
        b.finish("private")
        self.assertNotEqual(a.record["run_id"], b.record["run_id"])
        self.assertEqual(records[-2]["outcome"], "superseded")
        self.assertEqual(records[-1]["outcome"], "private")
        self.assertEqual(records[-1]["candidates"][0]["outcome"], "cancelled")

    def test_opened_handle_must_match_checked_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "comparisons.jsonl"
            append_private(path, b"first\n")
            with patch("sayso.system.paths.os.path.samestat", return_value=False):
                with self.assertRaises(ValueError):
                    append_private(path, b"second\n")
            self.assertEqual(path.read_bytes(), b"first\n")

    def test_short_write_disables_sink(self):
        with tempfile.TemporaryDirectory() as directory:
            sink = History(Path(directory) / "comparisons.jsonl")
            with patch("sayso.system.paths.os.write", return_value=0) as write:
                sink(self.record())
                sink(self.record())
            write.assert_called_once()

    def test_sink_failure_is_contained_and_does_not_log_record_or_exception(self):
        sink = History(Path("unused"))
        with (
            patch(
                "sayso.comparison_history.append_private",
                side_effect=OSError("SECRET-EXCEPTION"),
            ) as append,
            self.assertLogs("sayso.comparison_history", "WARNING") as logs,
        ):
            sink(self.record())
            sink(self.record())
        append.assert_called_once()
        self.assertNotIn("SECRET", " ".join(logs.output))

    def test_record_bound_does_not_truncate_existing_history(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "comparisons.jsonl"
            sink = History(path)
            sink(self.record())
            before = path.read_bytes()
            sink({"oversized": "x" * 8192})
            self.assertEqual(path.read_bytes(), before)

    def test_preserves_history_and_refuses_hardlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "comparisons.jsonl"
            append_private(path, b"first\n")
            append_private(path, b"second\n")
            self.assertEqual(path.read_bytes(), b"first\nsecond\n")
            os.link(path, Path(directory) / "alias")
            with self.assertRaises(ValueError):
                append_private(path, b"third\n")
            self.assertEqual(path.read_bytes(), b"first\nsecond\n")

    @unittest.skipUnless(os.name == "posix", "POSIX modes and FIFO")
    def test_refuses_public_file_and_fifo(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "comparisons.jsonl"
            path.touch(mode=0o644)
            with self.assertRaises(ValueError):
                append_private(path, b"secret metadata\n")
            path.unlink()
            os.mkfifo(path)
            with self.assertRaises(ValueError):
                append_private(path, b"secret metadata\n")
