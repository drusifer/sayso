"""Words go to whatever has the keyboard, typed as characters with SendInput.

Stands in for the IBus input method. There is no preview text on Windows, so the
passage methods only enter words as they arrive.

Password metadata is checked before and after delivery. Known passwords suppress
retention; unknown destinations retain Output without authorizing insertion.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from time import monotonic

from sayso.box_memory import BoxMemory
from sayso.cleanup import MAX_INPUT_CHARS
from sayso.win.keys import clean
from sayso.win.native import Native
from sayso.win.privacy import Privacy

NO_WINDOW = "No window has the keyboard, so the words were not typed."
ADMINISTRATOR = "Words cannot be typed into an app that runs as administrator."
REFUSED = "Windows did not accept the typed words."
PRIVATE_NOTICE = "Password box: dictated words are not kept in Output."
logger = logging.getLogger("sayso.win.delivery")


def _refused(reason):
    logger.info("Windows delivery rejected: %s", reason)
    return None


@dataclass
class Passage:
    window: object
    focus: object
    abandoned: bool = False
    sensitive: bool = False
    accepting: bool = True
    landed: str = ""
    overflow: bool = False


class Word(str):
    """Arrival time survives the shared delivery queue without storing extra text."""

    def __new__(cls, text):
        word = super().__new__(cls, clean(text))
        word.arrived = monotonic()
        return word

    def __getitem__(self, key):
        part = str.__new__(type(self), super().__getitem__(key))
        part.arrived = self.arrived
        return part


class WinTextEntry:
    """What `Dictation` and `CleanupMode` need from a text entry."""

    def __init__(
        self, native: Native | None = None, *, privacy=None, local_focus=None
    ) -> None:
        self._native = native or Native()
        self._elevated = self._native.self_elevated()
        self._privacy = privacy if privacy is not None else Privacy()
        self._local_focus = local_focus or (lambda _window: None)
        self._passage = None
        self._monitor = None
        self._private_field = False
        self.memory = BoxMemory()
        self.on_problem: Callable[[str], None] = lambda _reason: None

    def activate(self, on_done: Callable[[str | None], None]) -> None:
        on_done(
            None if self._native.desktop_available() else "Unlock Windows to dictate."
        )

    def commit(self, text: str) -> None:
        """Type `text` into the front window. Safe from any thread."""
        window = self._native.foreground()
        if window is None:
            self.on_problem(NO_WINDOW)
        elif window.elevated and not self._elevated:
            # Windows swallows input sent upwards and reports success.
            self.on_problem(ADMINISTRATOR)
        elif not self._native.type_text(text):
            self.on_problem(REFUSED)

    commit_from_thread = commit

    def commit_passage(self, token, text: str) -> bool | None:
        """True: the words may be kept in Output text, where they can be copied."""
        before = self._focused()
        self._observe_password(token, before)
        window = self._target(token, before, text)
        if window is None:
            return None
        sent = False
        if before.editable is True and before.password is False:
            sent = self._native.type_text(clean(text))
            logger.info("Windows SendInput accepted=%s", sent)
            if not sent:
                self.on_problem(REFUSED)
        after = self._focused()
        self._observe_password(token, after)
        keep = not token.sensitive
        landed = (
            sent
            and keep
            and self._privacy.same(before, after)
            and self._native.foreground() == window
            and self._native.desktop_available()
        )
        self._private_field = not keep
        logger.info("Windows retention permitted=%s", keep)
        if landed and not token.overflow:
            if len(token.landed) + len(text) <= MAX_INPUT_CHARS:
                token.landed += clean(text)
            else:
                token.overflow = True
                token.landed = ""
        return keep

    def _observe_password(self, token, focus):
        if token is not None and focus.password is True:
            first = not token.sensitive
            token.sensitive = True
            self._private_field = True
            token.landed = ""
            self.memory.disturbed()
            self.memory.remembered = ""
            if first:
                self.on_problem(PRIVATE_NOTICE)

    def _focused(self):
        local = self._local_focus(self._native.foreground())
        return local if local is not None else self._privacy.focused()

    def _target(self, token, before, text):
        """Reject obsolete targets immediately before sending any input."""
        window = self._native.foreground()
        if not self._native.desktop_available():
            self.invalidate_passage(token)
            return _refused("desktop unavailable")
        if token is None:
            return _refused("no passage")
        if token.abandoned:
            return _refused("passage abandoned")
        if not token.accepting:
            return _refused("input stopped")
        if window != token.window:
            token.abandoned = True
            self.memory.disturbed()
            return _refused("foreground changed")
        if not self._privacy.same(token.focus, before):
            token.abandoned = True
            self.memory.disturbed()
            return _refused("focused control unavailable or changed")
        if monotonic() - getattr(text, "arrived", monotonic()) > 5:
            return _refused("arrival expired")
        if self._native.foreground() != window:
            token.abandoned = True
            return _refused("foreground changed before delivery")
        if window is None or window.elevated:
            return _refused("target missing or elevated")
        return window

    def begin_passage(self, *, preview=True) -> Passage:
        self._private_field = False
        self._passage = Passage(self._native.foreground(), self._focused())
        self._observe_password(self._passage, self._passage.focus)
        logger.info(
            "Windows passage started: identity=%s privacy_known=%s",
            self._passage.focus.element is not None,
            self._passage.focus.password is not None,
        )
        return self._passage

    @property
    def private_field(self):
        """Revoke retained text even when focus changes without a new speech chunk."""
        token = self._passage
        if token is None:
            return self._private_field
        focus = self._focused()
        self._observe_password(token, focus)
        if self._native.foreground() != token.window or not self._privacy.same(
            token.focus, focus
        ):
            token.abandoned = True
            self.memory.disturbed()
        return token.sensitive

    def monitor(self, stop) -> None:
        """Stop capture on a secure desktop, on the same Qt thread as delivery."""
        from sayso.system.win_hotkey import repeat

        def check():
            if not self._native.desktop_available():
                self.invalidate_passage(self._passage)
                stop()
            elif self._passage is not None:
                self._private_field = self.private_field

        self._monitor = repeat(check, 100)

    def invalidate_passage(self, token) -> None:
        if token is not None:
            token.abandoned = True
        self.memory.disturbed()

    def input_stopped(self, token) -> None:
        if token is not None:
            token.accepting = False

    discard_passage = release_passage = invalidate_passage

    def seal_passage(self, token) -> None:
        """Completion preserves the token for safe result/copy presentation."""

    def replace_passage(self, _token, _original: str, _cleaned: str) -> bool:
        return False

    def restore(self) -> None:
        return None

    def close(self) -> None:
        self.invalidate_passage(self._passage)
        self._privacy.close()
        if self._monitor is not None:
            self._monitor.stop()
