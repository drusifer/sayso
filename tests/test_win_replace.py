"""Cleanup, prompt and fix replace the words in the box on Windows, as on Linux."""

# Pytest assertions express contract expectations, not runtime security gates.
# ruff: noqa: S101

from threading import Event
from time import monotonic
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from sayso.cleanup_mode import CleanupMode
from sayso.fix_delivery import NOT_REPLACED, SENT, UNCERTAIN
from sayso.notification_text import safe_status
from sayso.replacement import Replacement
from sayso.win import native
from sayso.win.privacy import Focus, Privacy
from sayso.win.replacer import WinReplacer
from sayso.win.text_entry import WinTextEntry, Word
from tests.fake_windows import FakeWindows
from tests.test_win_app import FakeNative, FakePrivacy

SPOKEN = "um the the cat sat "
CLEANED = "The cat sat. "


class Box(FakeNative):
    """A field with the caret at its end; no real keys are ever sent."""

    def __init__(self):
        super().__init__()
        self.text, self.replaced, self.pasted = "Mine. ", [], []
        self.sends = True  # False: nothing taken, None: only some

    def type_text(self, text):
        self.text += text
        return super().type_text(text)

    def replace_text(self, erase, text, *, paste=False):
        self.replaced.append((erase, text, paste))
        if self.sends is not True:
            return self.sends
        inserted = self.pasted[-1] if paste else text
        self.text = self.text[: len(self.text) - erase] + inserted
        return True


class Reader(FakePrivacy):
    def __init__(self, box):
        super().__init__()
        self.box, self.readable = box, True
        self.editable, self.writes = True, []

    def before_caret(self, count):
        return self.focused(), self.box.text[-count:] if self.readable else None

    def edit_value(self, _identity):
        return self.box.text if self.editable else None

    def set_edit_value(self, identity, expected, corrected, window_matches):
        if (
            identity != self.element
            or expected != self.box.text
            or not window_matches()
        ):
            return Replacement.UNTOUCHED
        self.writes.append(corrected)
        self.box.text = corrected
        return Replacement.SENT


def window_entry(box):
    def paste(text, press):
        box.pasted.append(text)
        return press()

    return WinTextEntry(box, privacy=Reader(box), paste=paste)


def spoken(words=SPOKEN, late=""):
    box = Box()
    entry = window_entry(box)
    token = entry.begin_passage()
    entry.commit_passage(token, Word(words))
    entry.input_stopped(token)
    if late:
        entry.commit_passage(token, Word(late))
    return box, entry._privacy, entry, token


class Session:
    """The shared controller over the real Windows entry and replacer."""

    def __init__(self, tmp_path, answer="The cat sat."):
        self.box = Box()
        self.entry = window_entry(self.box)
        cleaner = MagicMock(available=True)
        cleaner.clean.return_value = answer
        self.jobs = []
        self.control = CleanupMode(
            cleaner,
            self.entry,
            tmp_path / "mode",
            self.jobs.append,
            memory=self.entry.memory,
            replacer=WinReplacer(self.entry),
        )
        self.control.set_enabled(True)

    def say(self, words, late="", between=lambda: None):
        session = self.control.begin()
        session.receive(Word(words))
        self.control.drain(session)
        if late:
            session.receive(Word(late))
        self.control.release(session)
        self.control.finish(session)
        between()
        while self.jobs:
            self.jobs.pop()()
            self.control.sync()


@pytest.mark.parametrize("readable", [True, False])
def test_cleanup_replaces_the_dictated_words(tmp_path, readable):
    run = Session(tmp_path)
    reader = run.entry._privacy
    reader.readable = readable
    reader.edit_value = MagicMock(wraps=reader.edit_value)
    run.say(SPOKEN)
    assert run.box.text == "Mine. The cat sat. "
    assert run.control.status == "Cleanup applied."
    assert run.control.error is None
    reader.edit_value.assert_not_called()


def test_slow_answer_replaces_words_in_an_unreadable_box(tmp_path):
    run = Session(tmp_path)
    run.entry._privacy.readable = False
    clock = [1.0]
    run.entry.memory._clock = lambda: clock[0]

    def delay():
        clock[0] += 31

    run.say(SPOKEN, between=delay)
    assert run.box.text == "Mine. The cat sat. "


def test_cleanup_replaces_words_after_an_editor_curls_quotes(tmp_path):
    run = Session(tmp_path, "It's done.")

    def autocorrect():
        run.box.text = run.box.text.replace("'", "\u2019")

    run.say("um it's done ", between=autocorrect)
    assert run.box.text == "Mine. It's done. "


@pytest.mark.parametrize("returns", [True, False])
def test_replacement_uses_original_box_or_offers_copy(tmp_path, returns):
    run = Session(tmp_path)

    def change_focus():
        original = run.box.window
        run.box.window = native.Window(2, False)
        assert run.entry.private_field is False
        if returns:
            run.box.window = original

    run.say(SPOKEN, between=change_focus)
    if returns:
        assert run.box.text == "Mine. The cat sat. "
    else:
        assert run.box.replaced == []
        assert run.control.result == "The cat sat."
        assert run.control.error.startswith("Original text kept.")


@pytest.mark.parametrize("sent", [False, None])
def test_failed_replacement_cannot_add_the_prefix_to_field_memory(sent):
    box, _privacy, entry, token = spoken()
    box.sends = sent
    outcomes = []
    WinReplacer(entry)._send(token, 1, "new", "Mine. ", outcomes.append)
    if sent is False:
        assert entry.memory.target() == SPOKEN
        assert outcomes == [Replacement.UNTOUCHED]
    else:
        assert entry.memory.target() is None
        assert outcomes == [Replacement.UNCERTAIN]


def test_late_words_are_typed_and_then_cleaned(tmp_path):
    run = Session(tmp_path, "The cat sat down.")
    run.say(SPOKEN, late="down")
    assert run.box.text == "Mine. The cat sat down."


@pytest.mark.parametrize(
    "answer", ["The cat.\nIt sat.", "The\tcat.", "The cat \N{GRINNING FACE}"]
)
def test_new_lines_tabs_and_emoji_are_inserted(tmp_path, answer):
    run = Session(tmp_path, answer)
    run.say(SPOKEN)
    assert run.box.text == "Mine. " + answer + " "
    # Only what would press a key goes through the clipboard.
    assert bool(run.box.pasted) is ("\n" in answer or "\t" in answer)


def test_the_right_amount_of_a_multi_unit_dictation_is_removed(tmp_path):
    run = Session(tmp_path, "Clean.")
    run.say("e\u0301 \N{THUMBS UP SIGN}\U0001f3fd ")
    assert run.box.replaced == [(5, "Clean. ", False)]


def test_fix_replaces_the_text_in_the_box(tmp_path):
    run = Session(tmp_path, "unused")
    run.control.set_enabled(False)
    run.say("the smeshion ended. ")
    run.control.set_enabled(True)
    run.say("fix smeshion to session")
    assert run.box.text == "Mine. the session ended. "
    assert run.entry._privacy.writes == [run.box.text]
    assert run.box.replaced == []
    assert run.control.status == SENT
    assert run.control.error is None


def test_fix_replaces_whole_value_and_preserves_manual_text(tmp_path):
    run = Session(tmp_path)
    run.box.text = "Manual smeshion.\r\nAnother smeshion.\r\nManual tail."
    speaker = run.box.type_text

    def in_the_middle(command):
        speaker(command)
        run.box.text = run.box.text[: -len(command)]
        run.box.text = run.box.text.replace("Another", command + "Another")
        return True

    run.box.type_text = in_the_middle
    run.say("fix smeshion to session ")
    expected = "Manual smeshion.\r\nAnother session.\r\nManual tail."
    assert run.entry._privacy.writes == [expected]
    assert run.box.text == expected
    assert run.box.replaced == []
    assert run.box.pasted == []


def test_fix_ignores_document_range_without_a_writable_control(tmp_path):
    run = Session(tmp_path)
    run.control.set_enabled(False)
    run.say("the smeshion ended. ")
    run.control.set_enabled(True)
    reader = run.entry._privacy
    reader.editable = False
    reader.before_caret = MagicMock(
        return_value=(reader.focused(), "Unrelated application text.\n" + run.box.text)
    )
    run.say("fix smeshion to session")
    reader.before_caret.assert_not_called()
    assert run.control.transcript.text == "the session ended. "
    assert reader.writes == run.box.replaced == run.box.pasted == []


def test_fix_does_not_remove_either_copy_of_a_duplicate_command(tmp_path):
    run = Session(tmp_path)
    run.entry.memory.remember("The smeshion ended.")
    command = "fix smeshion to session "
    existing = f"Manual notes: {command}keep this. "
    run.box.text = existing
    run.say(command)
    assert run.box.text == existing + command
    assert run.entry._privacy.writes == run.box.replaced == run.box.pasted == []
    assert run.control.transcript.text == "The session ended."


def test_fix_retains_recovery_text_when_value_write_is_uncertain(tmp_path):
    run = Session(tmp_path)
    run.box.text = "Manual smeshion. "
    reader = run.entry._privacy
    reader.set_edit_value = MagicMock(return_value=Replacement.UNCERTAIN)
    run.say("fix smeshion to session ")
    assert reader.set_edit_value.call_count == 1
    assert run.box.replaced == run.box.pasted == []
    assert run.control.transcript.text == "Manual session. "
    assert run.control.error == UNCERTAIN


def test_fix_preserves_an_edit_made_during_dictation(tmp_path):
    run = Session(tmp_path)
    run.entry.memory.remember("Remembered smeshion.")
    run.box.text = "Manual smeshion. "
    type_text = run.box.type_text

    def changed_while_dictating(command):
        run.box.text = "Added by the user. " + run.box.text
        return type_text(command)

    run.box.type_text = changed_while_dictating
    command = "fix smeshion to session "
    run.say(command)

    assert run.box.text == "Added by the user. Manual smeshion. " + command
    assert run.entry._privacy.writes == run.box.replaced == run.box.pasted == []
    assert run.control.transcript.text == "Remembered session."


def test_fix_never_deletes_an_existing_command_if_the_spoken_one_never_arrived(
    tmp_path,
):
    run = Session(tmp_path)
    command = "fix smeshion to session "
    existing = f"Manual notes: {command}keep this smeshion. "
    run.box.text = existing
    run.box.type_text = lambda _text: True  # SendInput queued it, editor ignored it.
    run.say(command)
    assert run.box.text == existing
    assert run.entry._privacy.writes == run.box.replaced == run.box.pasted == []


@pytest.mark.parametrize("first", ["fix ", "fi"])
def test_fix_proves_inserted_command_when_it_starts_in_first_chunk(tmp_path, first):
    run = Session(tmp_path)
    run.box.text = "Manual smeshion. "
    command = "fix smeshion to session"
    run.entry.memory.remember("Remembered smeshion.")
    reader = run.entry._privacy
    reader.edit_value = MagicMock(wraps=reader.edit_value)

    run.say(first, late=command[len(first) :])

    if first == "fix ":
        assert reader.writes == ["Manual session. "]
        assert reader.edit_value.call_count == 2
    else:
        assert run.box.text == "Manual smeshion. " + command
        assert run.control.transcript.text == "Remembered session."
        reader.edit_value.assert_not_called()


def test_fix_leaves_potentially_truncated_value_untouched(tmp_path):
    run = Session(tmp_path)
    reader = run.entry._privacy
    command = "fix smeshion to session"
    suffix = " smeshion " + command
    size = 9997 - len(suffix)
    run.box.text = "\N{GRINNING FACE}" * (size // 4) + "a" * (size % 4) + " smeshion "
    run.say(command)
    assert reader.writes == run.box.replaced == run.box.pasted == []


def test_fix_after_a_cleanup_builds_on_the_cleaned_text(tmp_path):
    run = Session(tmp_path, "The smeshion ended.")
    run.say("um the smeshion ended. ")
    run.say("fix smeshion to session")
    assert run.box.text == "Mine. The session ended. "


def test_fix_of_text_the_user_changed_is_offered_to_copy(tmp_path):
    run = Session(tmp_path, "unused")
    run.control.set_enabled(False)
    run.say("the smeshion ended. ")
    run.control.set_enabled(True)
    run.box.text = ""  # sent the message
    run.say("fix smeshion to session")
    assert run.box.replaced == []
    assert run.control.error.endswith("Also delete the spoken words.")
    assert NOT_REPLACED not in run.box.text


@pytest.mark.parametrize(
    "change",
    [
        lambda run: setattr(run.box, "text", "Mine. " + SPOKEN + "and more"),
        lambda run: setattr(run.box, "text", ""),
        lambda run: setattr(run.box, "window", native.Window(2, False)),
        lambda run: setattr(run.box, "window", native.Window(1, True)),
        lambda run: setattr(run.entry._privacy, "element", object()),
        lambda run: setattr(run.entry._privacy, "password", True),
    ],
)
def test_no_key_goes_elsewhere_or_over_other_text(tmp_path, change, caplog):
    run = Session(tmp_path)
    with caplog.at_level("INFO"):
        run.say(SPOKEN, between=lambda: change(run))
    assert run.box.replaced == []
    assert "cat sat" not in caplog.text


@pytest.mark.parametrize(
    ("sends", "error"), [(False, "Original text kept"), (None, UNCERTAIN)]
)
def test_keys_windows_did_not_take_are_said(tmp_path, sends, error):
    run = Session(tmp_path)
    run.box.sends = sends
    run.say(SPOKEN)
    assert run.control.error.startswith(error)


def test_the_may_have_changed_warning_has_its_own_notification():
    warning = safe_status(UNCERTAIN, "cleanup")
    assert "may have changed" in warning
    assert warning != safe_status("Something else.", "cleanup")


def test_an_unknown_control_is_not_taken_for_another_one():
    _box, privacy, entry, token = spoken()
    privacy.element = None
    assert entry.private_field is False
    assert not token.abandoned
    assert entry.blocked(token) == ""


class _Range:
    def __init__(self, text, end=None, selected=False):
        self.text, self.start, self.selected = text, len(text), selected
        self.end = len(text) if end is None else end

    def CompareEndpoints(self, _source, _other, _target):  # noqa: N802
        return -1 if self.selected else 0

    def Clone(self):  # noqa: N802
        return _Range(self.text)

    def MoveEndpointByUnit(self, _endpoint, _unit, count):  # noqa: N802
        self.start = max(0, self.start + count)

    def GetText(self, _limit):  # noqa: N802
        return self.text[self.start : self.end]


def _automation(ranges, *, pattern=True):
    provider = SimpleNamespace(
        GetSelection=lambda: SimpleNamespace(
            Length=len(ranges), GetElement=ranges.__getitem__
        )
    )
    provider.QueryInterface = lambda _interface: provider
    element = SimpleNamespace(
        CurrentIsPassword=False,
        CurrentControlType=50004,
        GetRuntimeId=lambda: (1, 2),
        GetCurrentPropertyValue=lambda _property: False,
        GetCurrentPattern=lambda _ident: provider if pattern else None,
    )
    return SimpleNamespace(GetFocusedElement=lambda: element)


def test_only_the_text_before_the_caret_is_read():
    focus, text = Privacy(_automation([_Range("abcdef")])).before_caret(3)
    assert (focus.password, focus.element, text) == (False, (1, 2), "def")
    selected = _automation([_Range("abcdef", selected=True)])
    assert Privacy(selected).before_caret(3)[1] == ""
    for automation in (_automation([]), _automation([_Range("a")], pattern=False)):
        assert Privacy(automation).before_caret(3)[1] is None


def _native():
    windows = FakeWindows()
    return windows, native.Native(
        windows.user32, windows.kernel32, windows.advapi32, windows.last_error
    )


def test_backspaces_and_text_go_in_one_send_that_no_input_can_split():
    windows, real = _native()
    assert real.replace_text(2, "a\N{GRINNING FACE}" * 200) is True
    (events,) = windows.events
    units = [(event[1], event[2], event[3]) for event in events]
    assert units[:4] == [(8, 14, 0), (8, 14, 2)] * 2
    assert len(units) == 4 + 2 * 600
    assert units[4:6] == [(0, ord("a"), 4), (0, ord("a"), 6)]
    windows.accept = 0
    assert real.replace_text(1, "x") is False
    windows.accept = 1
    assert real.replace_text(1, "x") is None


@pytest.mark.parametrize("modifier", [0x10, 0x11, 0x12, 0x5B, 0x5C])
def test_held_modifiers_prevent_backspaces(modifier):
    windows, real = _native()
    windows.down.add(modifier)
    assert real.replace_text(1, "x") is False
    assert windows.events == []


def test_pasting_presses_control_v_after_the_backspaces():
    windows, real = _native()
    assert real.replace_text(1, "", paste=True) is True
    (events,) = windows.events
    keys = [(event[1], event[3]) for event in events]
    assert keys == [(8, 0), (8, 2), (0x11, 0), (0x56, 0), (0x56, 2), (0x11, 2)]


def test_a_slow_text_read_refuses_that_read_and_nothing_else():
    pytest.importorskip("comtypes")  # the probe's worker thread starts COM
    probe, release = Privacy(), Event()
    reader = Privacy()
    reader._read_before = lambda _count: release.wait(3)
    probe._reader = reader
    probe._read = lambda: Focus((1,), False, True)
    try:
        assert probe.before_caret(3)[1] is None
        started = monotonic()
        assert probe.before_caret(3)[1] is None  # still busy: no queueing, no wait
        assert monotonic() - started < 0.5
        assert probe.focused() == Focus((1,), False, True)
        assert not probe._disabled
        assert not reader._disabled
    finally:
        release.set()
    reader._pending.wait(2)
    reader._read_before = lambda _count: (Focus((1,), False, True), "abc")
    assert probe.before_caret(3)[1] == "abc"
    probe.close()


def test_the_clipboard_is_given_back_after_a_paste(monkeypatch):
    from sayso.system import qt_clipboard
    from tests.quick_helpers import app

    app()
    clipboard = qt_clipboard.QGuiApplication.clipboard()
    clipboard.setText("the user's own")
    later = []
    monkeypatch.setattr(
        qt_clipboard.QTimer, "singleShot", lambda _ms, job: later.append(job)
    )
    assert qt_clipboard.paste("two\nlines", lambda: clipboard.text() == "two\nlines")
    later.pop()()
    assert clipboard.text() == "the user's own"


def test_the_clipboard_image_is_given_back_after_a_paste(monkeypatch):
    from PySide6.QtGui import QImage

    from sayso.system import qt_clipboard
    from tests.quick_helpers import app

    clipboard = app().clipboard()
    image = QImage(2, 2, QImage.Format.Format_RGB32)
    image.fill(0xFF123456)
    clipboard.setImage(image)
    later = []
    monkeypatch.setattr(
        qt_clipboard.QTimer, "singleShot", lambda _ms, job: later.append(job)
    )
    try:
        assert qt_clipboard.paste("two\nlines", lambda: True)
        later.pop()()
        assert clipboard.image() == image
    finally:
        clipboard.clear()


def test_overlapping_pastes_restore_the_clipboard_after_the_last_one(monkeypatch):
    from sayso.system import qt_clipboard
    from tests.quick_helpers import app

    clipboard = app().clipboard()
    clipboard.setText("original")
    later = []
    monkeypatch.setattr(
        qt_clipboard.QTimer, "singleShot", lambda _ms, job: later.append(job)
    )
    assert qt_clipboard.paste("same text", lambda: True)
    assert qt_clipboard.paste("same text", lambda: True)
    later[0]()
    assert clipboard.text() == "same text"
    later[1]()
    assert clipboard.text() == "original"
