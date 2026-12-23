"""Offscreen main-screen interactions; fields, models and native calls are fakes."""

import pytest

pytest.importorskip("gi")  # Linux desktop bindings; absent on Windows

# ruff: noqa: S101
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlExpression, qmlContext

from sayso.cleanup import CleanupError
from sayso.cleanup_mode import CleanupMode
from sayso.comparison import Comparison, Result
from sayso.model_choice import ModelChoice
from sayso.model_switches import ModelSwitches
from sayso.replacement import Replacement
from sayso.text_diff import ADDED, REMOVED, SAME
from sayso.ui.app import AppSession
from sayso.ui.comparison_model import ROLES
from tests.quick_helpers import item
from tests.test_qt_app import runtime


@pytest.fixture
def qt_app():
    app = QGuiApplication.instance() or QGuiApplication([])
    assert QGuiApplication.platformName() == "offscreen"
    return app


@pytest.fixture(autouse=True)
def no_native_processes(monkeypatch):
    def refuse(*args, **kwargs):
        pytest.fail("Qt screen fixtures must never spawn native processes")

    monkeypatch.setattr("sayso.linux.ibus_engine.subprocess.Popen", refuse)


def resources():
    value = runtime()
    value.cleanup.enabled = False
    value.cleanup.models = ("Codex", "Claude", "Best (Jev)")
    value.cleanup.model = "Codex"
    value.cleanup.result = ""
    value.cleanup.diff = ()
    value.cleanup.chosen = ""
    value.cleanup.comparison = SimpleNamespace(
        enabled=False, results=(), set_enabled=MagicMock(), set_model_on=MagicMock()
    )
    return value


def test_controls_bind_core_once_and_rendering_is_not_a_user_choice(qt_app):
    core = resources()
    session = AppSession(core, qt_app)
    session.refresh()
    core.cleanup.set_enabled.assert_not_called()
    core.cleanup.set_model.assert_not_called()
    cleanup = item(session, "cleanupSwitch")
    cleanup.setProperty("checked", True)
    cleanup.toggled.emit()
    core.cleanup.set_enabled.assert_called_once_with(True)
    model = item(session, "modelChoice")
    model.setProperty("currentIndex", 1)
    model.activated.emit(1)
    qt_app.processEvents()
    core.cleanup.set_model.assert_called_once_with("Claude")
    compare = item(session, "compareSwitch")
    compare.setProperty("checked", True)
    compare.toggled.emit()
    core.cleanup.comparison.set_enabled.assert_called_once_with(True)
    assert "next dictation" in session.presentation.labels["cleanupSubtitle"]
    session.close()


@pytest.mark.parametrize(
    ("mode", "label"),
    [
        ("cleanup", "Copy cleaned text"),
        ("prompt", "Copy answer"),
        ("fix", "Copy correction"),
    ],
)
def test_mode_recovery_labels_and_literal_clipboard(qt_app, mode, label):
    core = resources()
    core.cleanup.mode = mode
    core.cleanup.result = "<b>literal answer</b>\nnext"
    core.cleanup.said = "fix old to new" if mode == "fix" else ""
    core.cleanup.old_text = "<old>" if mode == "fix" else ""
    session = AppSession(core, qt_app)
    assert item(session, "copyCleaned").property("text") == label
    item(session, "copyCleaned").clicked.emit()
    assert qt_app.clipboard().text() == core.cleanup.result
    if mode == "fix":
        item(session, "copySaid").clicked.emit()
        assert qt_app.clipboard().text() == "fix old to new"
        item(session, "copyOld").clicked.emit()
        assert qt_app.clipboard().text() == "<old>"
    session.close()


def test_unsent_correction_wins_over_new_result_and_status_is_plain(qt_app):
    core = resources()
    core.cleanup.mode = "prompt"
    core.cleanup.result = "new answer"
    core.cleanup.unsent = "recover old correction"
    core.cleanup.error = "<b>replacement interrupted</b>"
    session = AppSession(core, qt_app)
    assert item(session, "copyCleaned").property("text") == "Copy correction"
    item(session, "copyCleaned").clicked.emit()
    assert qt_app.clipboard().text() == "recover old correction"
    assert item(session, "cleanupStatus").property("text") == core.cleanup.error
    status = item(session, "cleanupStatus")
    assert QQmlExpression(
        qmlContext(status), status, "textFormat === Text.PlainText"
    ).evaluate()[0]
    session.close()


def test_compare_locked_models_scores_picks_and_choice(qt_app):
    core = resources()
    comparison = core.cleanup.comparison
    comparison.enabled = True
    comparison.results = (
        Result("Codex", "0.2s", ((SAME, "primary"),), locked=True),
        Result("Claude", "Jev 90% · 0.3s", ((SAME, "<plain>"),), picked=True),
    )
    session = AppSession(core, qt_app)
    session.show()
    assert session.window.width() == 1180
    assert session.presentation.comparisons.rowCount() == 2
    other = item(session, "comparison-Claude")
    assert other.property("picked")
    assert "90%" in other.property("summary")
    session.presentation.copyResult("Claude", session.presentation.plain.state.revision)
    assert qt_app.clipboard().text() == "<plain>"
    item(session, "result-Claude").chosen.emit()
    core.cleanup.choose.assert_called_once_with("Claude", "<plain>")
    core.cleanup.chosen = "Claude"
    session.refresh()
    assert item(session, "comparison-Claude").property("chosen")
    comparison.enabled = False
    comparison.results = ()
    session.refresh()
    assert session.presentation.comparisons.rowCount() == 0
    assert session.window.width() == 420
    session.close()


def test_main_diff_choice_and_compare_hide_do_not_rewrite_field(qt_app):
    core = resources()
    core.cleanup.diff = ((REMOVED, "old"), (ADDED, "new"))
    session = AppSession(core, qt_app)
    session.show()
    item(session, "mainDiff").chosen.emit()
    core.cleanup.choose.assert_called_once_with("", "new")
    assert qt_app.clipboard().text() == "new"
    core.cleanup.comparison.enabled = True
    session.refresh()
    assert not item(session, "mainDiff").property("visible")
    core.dictation.toggle.assert_not_called()
    session.close()


def real_core_session(tmp_path, qt_app):
    entry = MagicMock(private_field=False)
    entry.begin_passage.side_effect = lambda preview: (
        SimpleNamespace(sensitive=False, valid=True) if preview else None
    )
    entry.commit_passage.return_value = True
    entry.replace_passage.return_value = Replacement.SENT
    models = []
    for name in ("Codex", "Claude"):
        model = MagicMock(available=True, verdict="")
        model.name = name
        model.clean.return_value = name + " answer."
        models.append(model)
    choice = ModelChoice(models, tmp_path / "cleanup-model")
    compare_jobs, cleanup_jobs = [], []
    comparison = Comparison(
        models,
        tmp_path / "compare-mode",
        compare_jobs.append,
        primary=lambda: choice.selected,
        switches=ModelSwitches(tmp_path / "models-off"),
    )
    cleanup = CleanupMode(
        choice,
        entry,
        tmp_path / "cleanup-mode",
        cleanup_jobs.append,
        comparison,
    )
    core = resources()
    core.cleanup = cleanup
    core.dictation.sync.side_effect = cleanup.sync
    core.dictation.shutdown.side_effect = cleanup.shutdown
    session = AppSession(core, qt_app)
    session.show()
    return session, models, entry, cleanup_jobs, compare_jobs


def test_actual_preferences_persist_and_current_passage_keeps_cleanup_snapshot(
    qt_app,
    tmp_path,
):
    session, models, entry, jobs, _ = real_core_session(tmp_path, qt_app)
    cleanup = session.runtime.cleanup
    passage = cleanup.begin()
    session.presentation.setCleanup(True)
    assert (tmp_path / "cleanup-mode").read_text() == "on\n"
    session.presentation.setModel("Claude")
    assert (tmp_path / "cleanup-model").read_text() == "Claude\n"
    session.presentation.setCompare(True)
    assert (tmp_path / "compare-mode").read_text() == "on\n"
    assert item(session, "comparison-Claude").property("locked")
    passage.receive("raw passage ")
    cleanup.finish(passage)
    assert not jobs  # it began before the Cleanup switch was enabled
    for model in models:
        model.clean.assert_not_called()
    entry.commit_passage.assert_called_with(None, "raw passage ")
    session.close()


def test_comparison_choice_survives_late_primary_answer_without_field_rewrite(
    qt_app,
    tmp_path,
):
    session, models, entry, jobs, compare_jobs = real_core_session(tmp_path, qt_app)
    cleanup = session.runtime.cleanup
    session.presentation.setCleanup(True)
    session.presentation.setCompare(True)
    cleanup.memory.reported("field context")  # as a platform entry reports the box
    passage = cleanup.begin()
    passage.receive("words ")
    cleanup.finish(passage)
    compare_jobs.pop()()
    session.refresh()
    item(session, "result-Claude").chosen.emit()
    assert item(session, "outputText").property("text") == "Claude answer. "
    assert qt_app.clipboard().text() == "Claude answer."
    jobs.pop()()
    session.refresh()
    assert item(session, "outputText").property("text") == "Claude answer. "
    assert item(session, "comparison-Claude").property("chosen")
    entry.replace_passage.assert_not_called()
    models[0].clean.assert_called_once_with("words ", "field context", mode="cleanup")
    session.close()


@pytest.mark.parametrize(
    ("words", "working", "label", "context"),
    [
        ("words ", "Cleaning text…", "Copy cleaned text", "field context"),
        ("prompt explain this ", "Evaluating prompt…", "Copy answer", ""),
    ],
)
def test_real_working_and_manual_recovery_preserve_mode_context_and_plain_output(
    qt_app,
    tmp_path,
    words,
    working,
    label,
    context,
):
    session, models, entry, jobs, _ = real_core_session(tmp_path, qt_app)
    session.presentation.setCleanup(True)
    cleanup = session.runtime.cleanup
    entry.replace_passage.return_value = Replacement.UNTOUCHED
    models[0].clean.return_value = "<b>answer</b>"
    cleanup.memory.reported("field context")  # as a platform entry reports the box
    passage = cleanup.begin()
    passage.receive(words)
    cleanup.finish(passage)
    session.refresh()
    assert item(session, "cleanupStatus").property("text") == working
    jobs.pop()()
    session.refresh()
    assert "Original text kept." in item(session, "cleanupStatus").property("text")
    assert item(session, "outputText").property("text").strip() == "<b>answer</b>"
    assert item(session, "copyCleaned").property("text") == label
    models[0].clean.assert_called_once_with(
        "explain this" if words.startswith("prompt") else words,
        context,
        mode="prompt" if words.startswith("prompt") else "cleanup",
    )
    if words.startswith("prompt"):
        assert not item(session, "mainDiff").property("visible")
    session.close()


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("private", "Password field"),
        ("overflow", "too long"),
        ("stream", "final words were not confirmed"),
        ("model", "model unavailable"),
    ],
)
def test_real_skip_and_error_reasons_reach_view_without_model_or_private_leak(
    qt_app,
    tmp_path,
    case,
    reason,
):
    session, models, entry, jobs, _ = real_core_session(tmp_path, qt_app)
    session.presentation.setCleanup(True)
    cleanup = session.runtime.cleanup
    qt_app.clipboard().setText("unchanged")
    if case == "private":
        entry.private_field = True
        entry.commit_passage.return_value = False
    passage = cleanup.begin()
    passage.receive("private secret " if case == "private" else "ordinary words ")
    if case == "overflow":
        passage.overflow = True
    cleanup.finish(passage, failed=case == "stream")
    if case == "model":
        models[0].clean.side_effect = CleanupError("model unavailable")
        jobs.pop()()
    else:
        assert not jobs
        models[0].clean.assert_not_called()
    session.refresh()
    assert reason in item(session, "cleanupStatus").property("text")
    assert not item(session, "copyCleaned").property("visible")
    assert qt_app.clipboard().text() == "unchanged"
    if case == "private":
        assert item(session, "outputText").property("text") == ""
        assert session.presentation.comparisons.rowCount() == 0
    session.close()


def assert_only_model_names(model, secret: str) -> None:
    """Rows keep each configured model's name, and nothing from the private words."""
    assert model.rowCount() > 0
    for row in range(model.rowCount()):
        data = {
            name: model.data(model.index(row), Qt.UserRole + number)
            for number, name in enumerate(ROLES)
        }
        assert data["resultId"]
        assert secret not in data["summary"]  # a neutral status line is fine
        assert not data["segments"]
        assert data["score"] is None
        assert data["seconds"] is None
        assert not data["picked"]
        assert not data["chosen"]


def test_private_new_passage_clears_old_boxes_and_suppresses_late_answers(
    qt_app,
    tmp_path,
):
    session, _, entry, jobs, compare_jobs = real_core_session(tmp_path, qt_app)
    session.presentation.setCleanup(True)
    session.presentation.setCompare(True)
    cleanup = session.runtime.cleanup
    passage = cleanup.begin()
    passage.receive("previous public words ")
    cleanup.finish(passage)
    session.refresh()
    qt_app.clipboard().setText("unchanged")
    entry.private_field = True
    entry.commit_passage.return_value = False
    private = cleanup.begin()
    private.receive("private secret ")
    cleanup.finish(private)
    compare_jobs.pop()()
    jobs.pop()()
    session.refresh()
    assert item(session, "outputText").property("text") == ""
    assert "Password field" in item(session, "cleanupStatus").property("text")
    assert_only_model_names(session.presentation.comparisons, "secret")
    assert qt_app.clipboard().text() == "unchanged"
    entry.replace_passage.assert_not_called()
    session.close()


def test_unavailable_model_refuses_cleanup_and_reports_why(qt_app, tmp_path):
    session, models, _, _, _ = real_core_session(tmp_path, qt_app)
    models[0].available = False
    session.presentation.setCleanup(True)
    assert not item(session, "cleanupSwitch").property("checked")
    assert "Cleanup model not set up" in item(session, "cleanupStatus").property("text")
    assert not (tmp_path / "cleanup-mode").exists()
    session.close()


@pytest.mark.parametrize("moved", [False, True])
def test_no_edits_and_moved_on_status_are_bound_without_rewriting_field(
    qt_app,
    tmp_path,
    moved,
):
    session, models, entry, jobs, _ = real_core_session(tmp_path, qt_app)
    session.presentation.setCleanup(True)
    cleanup = session.runtime.cleanup
    models[0].clean.return_value = "Better words." if moved else "words"
    passage = cleanup.begin()
    passage.receive("words ")
    cleanup.finish(passage)
    passage.token.abandoned = moved
    jobs.pop()()
    session.refresh()
    expected = "You had moved on" if moved else "No edits needed."
    assert expected in item(session, "cleanupStatus").property("text")
    entry.replace_passage.assert_not_called()
    session.close()


def test_real_fix_uses_recovery_and_automatic_clipboard_without_model(qt_app, tmp_path):
    session, models, entry, jobs, _ = real_core_session(tmp_path, qt_app)
    session.presentation.setCleanup(True)
    cleanup = session.runtime.cleanup
    cleanup.memory.remember("the smeshion ended. ")
    passage = cleanup.begin()
    passage.receive("fix smeshion to session ")
    cleanup.finish(passage)
    session.refresh()
    assert item(session, "copyCleaned").property("text") == "Copy correction"
    assert item(session, "outputText").property("text") == "the session ended. "
    assert qt_app.clipboard().text() == "the session ended. "
    item(session, "copySaid").clicked.emit()
    assert qt_app.clipboard().text() == "fix smeshion to session"
    assert not jobs
    for model in models:
        model.clean.assert_not_called()
    entry.replace_passage.assert_not_called()
    session.close()
