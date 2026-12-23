"""Where cleanup's context comes from: the shared box memory, on every platform.

Each platform only feeds `BoxMemory`; `CleanupMode.begin` reads it. The Linux tests
drive the real IBus engine callbacks on a mocked field. The Windows tests replay the
two calls `refresh_box` and the commits make, with no Windows code imported.
"""

# Pytest assertions express test expectations; they are not runtime security checks.
# ruff: noqa: S101

import pytest

pytest.importorskip("gi")  # the Linux half needs the desktop bindings

from types import SimpleNamespace
from unittest.mock import MagicMock

import gi

gi.require_version("IBus", "1.0")
from gi.repository import IBus

from sayso.box_memory import EXPIRY, BoxMemory
from sayso.cleanup_mode import MAX_CONTEXT_CHARS, CleanupMode
from sayso.linux.ibus_engine import SaySoEngine
from tests.test_box_feed import Feed


def cleanup_for(entry, memory: BoxMemory) -> CleanupMode:
    jobs: list = []
    control = CleanupMode(
        MagicMock(available=True), entry, MagicMock(), jobs.append, memory=memory
    )
    control.set_enabled(True)
    return control


class TestLinuxContext(Feed):
    def context(self) -> str:
        return cleanup_for(self.entry, self.memory).begin().context

    def test_an_empty_box_has_no_context(self) -> None:
        self.assertEqual(self.context(), "")

    def test_the_apps_report_before_the_cursor_is_the_context(self) -> None:
        self.report("Dear Sam, thanks. After", cursor=17)
        self.assertEqual(self.context(), "Dear Sam, thanks.")

    def test_words_entered_after_an_unchanged_cleanup_are_still_context(self) -> None:
        # The app never re-reports; the read comes after typed text's usual expiry.
        now = [0.0]
        self.memory._clock = lambda: now[0]
        self.entry.commit("First segment. ")
        now[0] += 10
        self.entry.commit("Second segment. ")
        now[0] += EXPIRY + 60
        self.assertEqual(self.context(), "First segment. Second segment. ")

    def test_a_fresh_report_after_a_key_replaces_what_was_typed(self) -> None:
        self.entry.commit("old ")
        self.press(IBus.KEY_a)  # an edit: what we typed no longer proves the box
        self.report("old a")
        self.assertEqual(self.context(), "old a")

    def test_a_selection_gives_no_context(self) -> None:
        self.report("some text", cursor=4, anchor=0)
        self.assertEqual(self.context(), "")

    def test_a_terminal_gives_no_context(self) -> None:
        SaySoEngine.do_set_content_type(self.field, int(IBus.InputPurpose.TERMINAL), 0)
        self.report("$ ls")
        self.assertEqual(self.context(), "")

    def test_a_private_field_gives_no_context(self) -> None:
        self.entry.commit("before ")
        SaySoEngine.do_set_content_type(self.field, 8, 0)
        self.report("hunter2")
        self.assertEqual(self.context(), "")

    def test_a_long_box_sends_the_text_nearest_the_cursor(self) -> None:
        self.report("a" * 5000 + "b" * MAX_CONTEXT_CHARS)
        self.assertEqual(self.context(), "b" * MAX_CONTEXT_CHARS)


class WindowsLikeEntry:
    """What the Windows entry does to box memory, and the parts cleanup reads."""

    def __init__(self, memory: BoxMemory) -> None:
        self.memory = memory
        self.field = object()
        self.private_field = False
        self.begin_passage = lambda preview: SimpleNamespace(sensitive=False)
        self.invalidate_passage = MagicMock()
        self.input_stopped = MagicMock()

    def refresh_box(self, text: str) -> None:
        """The caret text read through UI Automation, as `refresh_box` records it."""
        self.memory.disturbed()
        self.memory.reported(text)

    def commit(self, text: str) -> None:
        self.memory.committed(self.field, text)


class TestWindowsLikeContext:
    @staticmethod
    def setup(box: str = ""):
        memory = BoxMemory()
        entry = WindowsLikeEntry(memory)
        if box:
            entry.refresh_box(box)
        return entry, cleanup_for(entry, memory)

    def test_the_caret_text_read_through_the_app_is_the_context(self) -> None:
        _entry, control = self.setup("Meeting notes: ")
        assert control.begin().context == "Meeting notes: "

    def test_text_the_app_cannot_report_falls_back_to_what_was_typed(self) -> None:
        entry, control = self.setup()
        entry.commit("Typed by SaySo. ")
        assert control.begin().context == "Typed by SaySo. "

    def test_a_password_field_gives_no_context(self) -> None:
        entry, control = self.setup("secret")
        entry.private_field = True
        assert control.begin().context == ""

    def test_an_unreadable_box_gives_no_context(self) -> None:
        _entry, control = self.setup()
        assert control.begin().context == ""
