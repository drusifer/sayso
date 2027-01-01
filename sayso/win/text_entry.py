"""Words go to whatever has the keyboard, typed as characters with SendInput.

Stands in for the IBus input method. There is no preview text on Windows, so the
passage methods only enter words as they arrive.

Password metadata is checked before and after delivery. Known passwords suppress
retention; unknown destinations retain Output without authorizing insertion.

`win.replacer` uses this to take dictated words out again. What SaySo typed goes
into the shared `BoxMemory`, and the box's text, where UI Automation can read it, is
reported there as IBus reports it on Linux.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from time import monotonic

from sayso.box_memory import BoxMemory
from sayso.cleanup import MAX_INPUT_CHARS
from sayso.replacement import Replacement, insertable, lines, plain
from sayso.win.keys import clean
from sayso.win.native import Native
from sayso.win.privacy import Privacy

NO_WINDOW = "No window has the keyboard, so the words were not typed."
ADMINISTRATOR = "Words cannot be typed into an app that runs as administrator."
REFUSED = "Windows did not accept the typed words."
PRIVATE_NOTICE = "Password box: dictated words are not kept in Output."
MAX_BOX_CHARS = 32000  # as much of a box as `fix` searches
MAX_EDIT_VALUE_BYTES = 9996  # before Chromium's cap, including a UTF-8 boundary
logger = logging.getLogger("sayso.win.delivery")


def _paste(text: str, press: Callable[[], bool | None]) -> bool | None:
    from sayso.system.qt_clipboard import paste

    return paste(text, press)


def _refused(reason):
    logger.info("Windows delivery rejected: %s", reason)
    return None


@dataclass
class Passage:
    window: object
    focus: object
    abandoned: bool = False
    sensitive: bool = False
    landed: str = ""
    overflow: bool = False
    delivery_stopped: bool = False
    fix_baseline: str | None = field(default=None, repr=False)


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
        self,
        native: Native | None = None,
        *,
        privacy=None,
        local_focus=None,
        paste=None,
    ) -> None:
        self._paste = paste or _paste
        self._box = (None, object())  # the focused element and its memory key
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
            and not self._differs(before, after)
            and self._native.foreground() == window
            and self._native.desktop_available()
        )
        self._private_field = not keep
        logger.info("Windows retention permitted=%s", keep)
        if landed and not token.overflow:
            if len(token.landed) + len(text) <= MAX_INPUT_CHARS:
                token.landed += clean(text)
                self.memory.committed(self._field(token), clean(text))
            else:
                token.overflow = True
                token.landed = ""
        return keep

    def _field(self, token) -> object:
        """One memory key for as long as the same control is typed into."""
        element = (token.window, token.focus.element)
        if element != self._box[0]:
            self._box = (element, object())
        return self._box[1]

    def _differs(self, before, after) -> bool:
        """Two controls known to be different; an unreadable one is not evidence."""
        known = before.element is not None and after.element is not None
        return known and not self._privacy.same(before, after)

    def _observe_password(self, token, focus):
        if token is not None and focus.password is True:
            first = not token.sensitive
            token.sensitive = True
            self._private_field = True
            token.landed = ""
            token.fix_baseline = None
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
        if token.abandoned or token.delivery_stopped:
            return _refused("passage abandoned")
        if window != token.window:
            token.delivery_stopped = True
            return _refused("foreground changed")
        if not self._privacy.same(token.focus, before):
            token.delivery_stopped = True
            return _refused("focused control unavailable or changed")
        if monotonic() - getattr(text, "arrived", monotonic()) > 5:
            return _refused("arrival expired")
        if self._native.foreground() != window:
            token.delivery_stopped = True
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
        self._observe_password(token, self._focused())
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
        """Nothing more goes with this passage; what was typed stays remembered."""
        if token is not None:
            token.abandoned = True
            token.fix_baseline = None

    def input_stopped(self, token) -> None:
        """Final words still go to the same box, as on Linux."""

    discard_passage = release_passage = invalidate_passage

    def seal_passage(self, token) -> None:
        """Completion preserves the token for safe result/copy presentation."""

    def update_draft(self, token, draft: str) -> None:
        """No-op: Windows SendInput cannot non-destructively revise inline text."""
        del token, draft

    def replace_passage(self, _token, _original: str, _cleaned: str) -> Replacement:
        """There is no live preview to swap: the replacer removes the typed words."""
        return Replacement.UNTOUCHED

    def blocked(self, token) -> str:
        """Why keys cannot reach the passage's box; "" after reporting its text."""
        if (
            token is None
            or token is not self._passage
            or token.abandoned
            or token.overflow
        ):
            return "stale_passage"
        if not self._native.desktop_available():
            return "desktop_unavailable"
        window = self._native.foreground()
        if window != token.window:
            return "window_changed"
        if window is None or (window.elevated and not self._elevated):
            return "administrator_window"  # Windows drops keys sent upwards
        focus = self._focused()
        self._observe_password(token, focus)
        if token.sensitive:
            return "private_field"
        if self._differs(token.focus, focus):
            return "focus_changed"
        return self.refresh_box(token)

    def refresh_box(self, token) -> str:
        """Report the text before the caret to the box memory, if it can be read."""
        window = self._native.foreground()
        if token is None or window != token.window or self._local_focus(window):
            return ""  # reading our window through UI Automation would block it
        focus, text = self._privacy.before_caret(MAX_BOX_CHARS)
        self._observe_password(token, focus)
        if token.sensitive:
            return "private_field"
        if self._differs(token.focus, focus):
            return "focus_changed"
        if text is None:
            return ""  # as on Linux without surrounding text: typed words only
        text = lines(text)
        if plain(text) != plain(self.memory.target() or ""):
            self.memory.disturbed()  # the box is what counts, not what we typed
            self.memory.reported(text)
        return ""

    def capture_fix_baseline(self, token) -> None:
        if token is not None:
            token.fix_baseline = self._fix_value(token)

    def fix_control_values(self, token) -> tuple[str | None, str | None]:
        """Return the value from before the command and its current value."""
        if token is None or token.fix_baseline is None:
            return None, None
        before, token.fix_baseline = token.fix_baseline, None
        return before, self._fix_value(token)

    def _fix_value(self, token) -> str | None:
        """Snapshot the entire original edit through its writable value pattern."""
        if not self._fix_target(token) or self._local_focus(token.window):
            return None
        value = self._privacy.edit_value(token.focus.element)
        if value is None or not self._fix_target(token):
            return None
        return value if _bounded_edit_value(value) else None

    def fix_control(self, token, expected: str, corrected: str) -> Replacement:
        """Apply a full-control edit without keyboard or clipboard input."""
        if not self._fix_target(token) or not _bounded_edit_value(corrected):
            return Replacement.UNTOUCHED
        outcome = self._privacy.set_edit_value(
            token.focus.element, expected, corrected, lambda: self._fix_target(token)
        )
        if outcome is not Replacement.UNTOUCHED:
            self.memory.disturbed()
        if outcome is Replacement.SENT:
            token.landed = ""
            self.memory.committed(self._field(token), corrected)
        return outcome

    def _fix_target(self, token) -> bool:
        if token is None or token is not self._passage:
            return False
        if (
            token.abandoned
            or token.delivery_stopped
            or token.overflow
            or token.sensitive
        ):
            return False
        window = token.window
        return (
            window is not None
            and (not window.elevated or self._elevated)
            and token.focus.element is not None
            and token.focus.password is False
            and self._native.desktop_available()
            and self._native.foreground() == window
        )

    def send_replacement(self, token, erase: int, text: str) -> Replacement:
        """BackSpace `erase` times and insert `text`, without pressing Enter or Tab."""
        text = insertable(text)

        def press(typed, *, paste=False):
            if self._native.foreground() != token.window:
                return False
            return self._native.replace_text(erase, typed, paste=paste)

        if "\n" in text or "\t" in text:  # typed, these would submit or move away
            sent = self._paste(text, lambda: press("", paste=True))
        else:
            sent = press(text)
        logger.info("Windows replacement sent=%s erased=%d", sent, erase)
        if sent is None:
            return Replacement.UNCERTAIN
        if not sent:
            return Replacement.UNTOUCHED
        token.landed = ""
        self.memory.disturbed()
        self.memory.committed(self._field(token), text)
        return Replacement.SENT

    def restore(self) -> None:
        return None

    def close(self) -> None:
        self.invalidate_passage(self._passage)
        self._privacy.close()
        if self._monitor is not None:
            self._monitor.stop()


def _bounded_edit_value(value: str) -> bool:
    """Decline values that could be truncated by an accessibility provider."""
    return len(value.encode("utf-8", errors="surrogatepass")) <= MAX_EDIT_VALUE_BYTES
