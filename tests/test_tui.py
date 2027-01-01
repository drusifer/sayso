"""The terminal view renders shared state and forwards keys to the shared presentation.

No display, microphone or desktop service: the core is test_presentation's fake.
"""

# ruff: noqa: S101
import asyncio
import sys
from unittest.mock import MagicMock, patch

import pytest

pytest.importorskip("textual")

from sayso.command_protocol import Command
from sayso.comparison import Result
from sayso.local_models import TOTAL_BYTES, ModelSnapshot
from sayso.presentation import AppPresentation
from sayso.text_diff import ADDED, REMOVED, SAME
from sayso.tiny_asr_stream import LIMIT_REACHED
from sayso.tui import render
from sayso.tui.app import SaySoTui
from sayso.tui.session import TuiSession
from tests.test_presentation import resources

IDS = ("status", "options", "output-box", "cleanup-box", "compare-box")


def drive(core, keys=(), copies=None):
    """Run the real Textual app headless; returns what was on screen after the keys."""
    app = SaySoTui(AppPresentation(core))

    def record(text, *_):
        if copies is not None:
            copies.append(text)

    async def go():
        with patch("sayso.tui.app.copy", side_effect=record):
            async with app.run_test(size=(100, 40)) as pilot:
                for key in keys:
                    await pilot.press(key)
                await pilot.pause(0.4)
                widgets = {name: app.query_one(f"#{name}") for name in IDS}
                return {
                    name: (str(widget.render()), widget.display)
                    for name, widget in widgets.items()
                }

    return asyncio.run(go())


class TestRender:
    def test_diff_marks_removed_and_added_and_leaves_the_rest(self):
        text = render.diff_text(((SAME, "a "), (REMOVED, "b"), (ADDED, "c")))
        assert text.plain == "a bc"
        styles = {span.style for span in text.spans}
        assert "red strike" in styles
        assert "bold green" in styles

    def test_meter_lights_only_the_lit_segments(self):
        text = render.meter_text(5, "good")
        assert text.plain.count("█") == 5
        assert text.plain.count("░") == 15
        assert "Good level" in text.plain

    def test_comparison_numbers_rows_and_marks_the_pick(self):
        rows = (Result("A", "1.0 s", ((ADDED, "x"),), picked=True), Result("B", "2 s"))
        text = render.comparison_text(rows).plain
        assert "[1] A ★" in text
        assert "[2] B" in text

    def test_output_text_renders_draft_plain_without_markup_parsing(self):
        core = resources()
        core.cleanup.transcript.text = ""
        core.cleanup.transcript.draft = "[bold]draft[/bold]"
        text = render.output_text(AppPresentation(core).state)
        assert text.plain == "[bold]draft[/bold]"
        assert all("bold" not in str(s.style) for s in text.spans)

    def test_status_text_shows_uncached_downloading_error_and_limit(self):
        core = resources()
        models = MagicMock()
        models.snapshot.return_value = ModelSnapshot(
            status="uncached", downloaded_bytes=0, total_bytes=TOTAL_BYTES
        )
        core.local_models = models
        text = render.status_text(AppPresentation(core).state)
        assert "[d]" in text.plain
        assert "Settings" in text.plain
        assert "en-ru-uk" not in text.plain
        assert "red" not in " ".join(str(s.style) for s in text.spans)

        models.snapshot.return_value = ModelSnapshot(
            status="downloading",
            downloaded_bytes=16 * 1024 * 1024,
            total_bytes=TOTAL_BYTES,
        )
        text = render.status_text(AppPresentation(core).state)
        assert "MiB" in text.plain
        assert "[d]" in text.plain

        models.snapshot.return_value = ModelSnapshot(
            status="error",
            downloaded_bytes=0,
            total_bytes=TOTAL_BYTES,
            error="[bold]bad model[/bold]",
        )
        text = render.status_text(AppPresentation(core).state)
        assert "[bold]bad model[/bold]" in text.plain
        assert "[d]" in text.plain

        models.snapshot.return_value = ModelSnapshot(
            status="ready", downloaded_bytes=TOTAL_BYTES, total_bytes=TOTAL_BYTES
        )
        core.dictation.last_error = LIMIT_REACHED
        text = render.status_text(AppPresentation(core).state)
        assert LIMIT_REACHED in text.plain
        assert "\nSpeech: English (Local TinyASR)" in text.plain

    def test_status_text_shows_remote_engine_label(self, settings_files):
        core = resources()
        (settings_files / "speech-engine").write_text("remote\n")
        text = render.status_text(AppPresentation(core).state)
        assert "\nSpeech: Remote Kyutai server" in text.plain


class TestApp:
    def test_shows_state_and_transcript_from_the_shared_presentation(self):
        core = resources()
        screen = drive(core)
        assert "Mic off" in screen["status"][0]
        assert "Test mic" in screen["status"][0]
        assert "words" in screen["output-box"][0]
        assert "Cleanup: on" in screen["options"][0]

    def test_keys_forward_to_the_shared_actions(self):
        core = resources()
        drive(core, keys=("space", "c", "m"))
        core.dictation.toggle.assert_called_once()
        core.cleanup.set_enabled.assert_called_once_with(False)
        core.cleanup.set_model.assert_called_once_with("A")

    def test_private_state_never_reaches_the_screen(self):
        core = resources()
        core.cleanup.presentation_private = True
        screen = drive(core)
        assert "words" not in screen["output-box"][0]
        assert not screen["output-box"][1]

    def test_copy_cleaned_uses_the_diffed_text_and_the_revision_check(self):
        core = resources()
        copies = []
        drive(core, keys=("y",), copies=copies)
        assert copies == ["answer"]

    def test_choose_copies_and_records_the_numbered_result(self):
        core = resources()
        core.cleanup.comparison = MagicMock(
            enabled=True, results=(Result("A", "1 s", ((ADDED, "pick me"),)),)
        )
        copies = []
        drive(core, keys=("1",), copies=copies)
        assert copies == ["pick me"]
        core.cleanup.choose.assert_called_once_with("A", "pick me")

    def test_comparison_box_hidden_until_enabled(self):
        core = resources()
        assert not drive(core)["compare-box"][1]

    def test_tui_draft_only_shows_output_box_and_hides_when_private(self):
        core = resources()
        core.cleanup.transcript.text = ""
        core.cleanup.transcript.draft = "[italic]live words[/italic]"
        screen = drive(core)
        assert screen["output-box"][1]
        assert "[italic]live words[/italic]" in screen["output-box"][0]
        core.cleanup.presentation_private = True
        screen = drive(core)
        assert not screen["output-box"][1]
        assert "live words" not in screen["output-box"][0]

    def test_tui_download_binding_toggles_and_hides_when_remote_or_ready(
        self, settings_files
    ):
        core = resources()
        models = MagicMock()
        models.snapshot.return_value = ModelSnapshot(
            status="uncached", downloaded_bytes=0, total_bytes=TOTAL_BYTES
        )
        core.local_models = models
        app = SaySoTui(AppPresentation(core))

        async def go():
            with patch("sayso.tui.app.copy"):
                async with app.run_test(size=(100, 40)) as pilot:
                    assert app.check_action("local_models", ()) is True
                    assert "[d]" in str(app.query_one("#options").render())
                    assert "Settings" in str(app.query_one("#status").render())
                    await pilot.press("d")
                    await pilot.pause(0.1)
                    models.start_download.assert_called_once()

                    models.snapshot.return_value = ModelSnapshot(
                        status="downloading",
                        downloaded_bytes=1024 * 1024,
                        total_bytes=TOTAL_BYTES,
                    )
                    app.poll()
                    assert app.check_action("local_models", ()) is True
                    await pilot.press("d")
                    await pilot.pause(0.1)
                    models.cancel.assert_called_once()

                    models.start_download.reset_mock()
                    models.snapshot.return_value = ModelSnapshot(
                        status="ready",
                        downloaded_bytes=TOTAL_BYTES,
                        total_bytes=TOTAL_BYTES,
                    )
                    app.poll()
                    assert app.check_action("local_models", ()) is False
                    await pilot.press("d")
                    await pilot.pause(0.1)
                    models.start_download.assert_not_called()

                    models.snapshot.return_value = ModelSnapshot(
                        status="uncached", downloaded_bytes=0, total_bytes=TOTAL_BYTES
                    )
                    (settings_files / "speech-engine").write_text("remote\n")
                    app.poll()
                    assert app.check_action("local_models", ()) is False
                    await pilot.press("d")
                    await pilot.pause(0.1)
                    models.start_download.assert_not_called()

        asyncio.run(go())

    def test_tui_shows_five_minute_limit_in_status(self):
        core = resources()
        core.dictation.last_error = LIMIT_REACHED
        screen = drive(core)
        assert LIMIT_REACHED in screen["status"][0]


class TestSession:
    def session(self):
        core = resources()
        core.talk_mode.on_error = None
        return core, TuiSession(core)

    def test_command_channel_verbs_reach_the_shared_actions(self):
        core, session = self.session()
        assert session.command(Command("toggle")) is True
        core.dictation.toggle.assert_called_once()
        assert session.command(Command("hold-to-talk")) is True
        assert session.command(Command("show")) is True

    def test_toggle_reports_failure_when_the_core_has_an_error(self):
        core, session = self.session()
        core.dictation.last_error = "no mic"
        assert session.command(Command("toggle")) is False

    def test_a_past_problem_is_shown_but_does_not_fail_a_later_toggle(self):
        core, session = self.session()
        core.dictation.last_error = "no mic"
        session.presentation.refresh()
        core.dictation.last_error = None
        assert session.command(Command("toggle")) is True
        state = session.presentation.state
        assert "no mic" not in (state.error or "")
        text = render.status_text(state)
        assert state.retained_notice in text.plain
        assert "red" not in " ".join(str(span.style) for span in text.spans)

    def test_closed_session_refuses_commands_and_closes_the_runtime_once(self):
        core, session = self.session()
        session.close()
        session.close()
        core.close.assert_called_once()
        assert session.command(Command("toggle")) is False


class TestEntry:
    def test_a_second_owner_is_refused_with_a_message(self, capsys):
        from sayso.ui import terminal

        app = MagicMock()
        app.eventDispatcher().metaObject().className.return_value = (
            "QEventDispatcherGlib"
        )
        instance = MagicMock()
        instance.acquire.return_value = False
        factory = MagicMock()
        assert asyncio.run(terminal.serve(app, factory, instance)) == 1
        assert "already running" in capsys.readouterr().err
        factory.assert_not_called()  # the runtime is never built
        instance.close.assert_called_once()

    def test_a_loop_without_glib_is_refused(self):
        from sayso.startup_error import StartupError
        from sayso.ui import terminal

        app = MagicMock()
        app.eventDispatcher().metaObject().className.return_value = (
            "QEventDispatcherUNIX"
        )

        def guard(_app):
            raise StartupError("Unsupported dispatcher")

        with pytest.raises(StartupError):
            asyncio.run(terminal.serve(app, MagicMock(), MagicMock(), guard=guard))

    def test_missing_textual_prints_the_install_hint(self, capsys):
        from sayso.ui import terminal

        with patch.dict(sys.modules, {"textual": None}):
            assert terminal.run() == 1
        assert "sayso[tui]" in capsys.readouterr().err

    def test_tui_command_is_routed_before_logging_and_the_qt_app(self):
        from sayso import main

        with (
            patch.object(sys, "argv", ["sayso", "tui"]),
            patch("sayso.main._run_tui", return_value=0) as tui,
            patch("sayso.main.route") as route,
        ):
            assert main.main() == 0
        tui.assert_called_once()
        route.assert_not_called()
