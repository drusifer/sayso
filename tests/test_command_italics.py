"""NDOCK-18: `prompt` and `fix` words look different in Output text as they stream."""

import pytest

pytest.importorskip("gi")  # Linux desktop bindings; absent on Windows

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

import pytest

from sayso.voice_command import trigger_state
from tests.test_fix_uat import Desk


@pytest.mark.parametrize(
    "partial", ["fix", "Fix ", "fix smeshion", "prompt", "Prompt: say hi", " fix. "]
)
def test_a_leading_trigger_is_heard(partial):
    assert trigger_state(partial) is True


@pytest.mark.parametrize(
    "partial",
    ["", "pro", "fixed it", "fix.py is broken", "please fix it", "prompts are"],
)
def test_anything_else_is_not(partial):
    assert trigger_state(partial) is False


def stream(desk: Desk, words: str) -> None:
    desk.stream.receive(words)
    desk.dictation.sync()


def close(desk: Desk) -> None:
    desk.dictation.stop()
    desk.dictation.sync()


def answer(desk: Desk) -> None:
    desk.jobs.pop()()
    desk.dictation.sync()


@pytest.fixture
def desk(tmp_path):
    desk = Desk(tmp_path)
    desk.cleaner.clean.return_value = "an answer"
    desk.dictation.start()
    return desk


def test_italic_from_the_trigger_until_the_answer_replaces_it(desk):
    assert not desk.control.command_heard
    stream(desk, "prompt ")
    assert desk.control.command_heard
    stream(desk, "say hi")
    close(desk)
    assert desk.control.command_heard  # still the streamed words
    answer(desk)
    assert desk.control.transcript.text == "an answer"
    assert not desk.control.command_heard


def test_italics_go_once_the_word_turns_out_to_be_something_else(desk):
    stream(desk, "fix")
    assert desk.control.command_heard
    stream(desk, "ed the roof")
    assert not desk.control.command_heard


@pytest.mark.parametrize("words", ["hello there ", "I will fix it "])
def test_ordinary_dictation_stays_plain(desk, words):
    stream(desk, words)
    assert not desk.control.command_heard


def test_cleanup_off_stays_plain(tmp_path):
    desk = Desk(tmp_path)
    desk.control.set_enabled(False)
    desk.dictation.start()
    stream(desk, "prompt say hi")
    assert not desk.control.command_heard


@pytest.mark.parametrize("words", ["prompt ", "fix "])
def test_kept_words_with_no_request_go_plain(desk, words):
    stream(desk, words)
    close(desk)
    assert desk.control.transcript.text == words
    assert not desk.control.command_heard


def test_kept_words_after_a_failed_answer_go_plain(desk):
    desk.cleaner.clean.return_value = ""
    stream(desk, "prompt say hi")
    close(desk)
    answer(desk)
    assert desk.control.transcript.text == "prompt say hi"
    assert not desk.control.command_heard


def test_fix_with_nothing_to_fix_goes_plain_at_once(desk):
    stream(desk, "fix the roof")
    close(desk)
    assert not desk.jobs  # kept as said: a fix asks no model
    assert not desk.control.command_heard


def test_a_chosen_version_is_plain(desk):
    stream(desk, "prompt say hi")
    close(desk)
    desk.control.choose("Claude", "prompt written by a model")
    assert not desk.control.command_heard


def test_the_next_dictation_starts_plain(desk):
    stream(desk, "prompt say hi")
    close(desk)
    desk.dictation.start()  # while the first answer is still due
    desk.dictation.sync()
    assert not desk.control.command_heard
    stream(desk, "hello")
    assert not desk.control.command_heard
