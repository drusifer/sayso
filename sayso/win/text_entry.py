"""Words go to whatever has the keyboard, typed as characters with SendInput.

Stands in for the IBus input method. There is no preview text on Windows, so the
passage methods only enter words as they arrive.

Password boxes are not detected (SEC-014 is not built): words dictated into one
are typed, and also stay in SaySo's Output text.
"""

from collections.abc import Callable

from sayso.box_memory import BoxMemory
from sayso.win.keys import clean
from sayso.win.native import Native

NO_WINDOW = "No window has the keyboard, so the words were not typed."
ADMINISTRATOR = "Words cannot be typed into an app that runs as administrator."
REFUSED = "Windows did not accept the typed words."


class WinTextEntry:
    """What `Dictation` and `CleanupMode` need from a text entry."""

    private_field = False

    def __init__(self, native: Native | None = None) -> None:
        self._native = native or Native()
        self._elevated = self._native.self_elevated()
        self.memory = BoxMemory()
        self.on_problem: Callable[[str], None] = lambda _reason: None

    def activate(self, on_done: Callable[[str | None], None]) -> None:
        on_done(None)  # nothing to switch to: SendInput is always there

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

    def commit_passage(self, _token, text: str) -> bool:
        """True: the words may be kept in Output text, where they can be copied."""
        text = clean(text)
        self.commit(text)
        return True

    def begin_passage(self) -> None:
        return None

    def invalidate_passage(self, _token) -> None:
        return None

    discard_passage = release_passage = seal_passage = invalidate_passage

    def replace_passage(self, _token, _original: str, _cleaned: str) -> bool:
        return False

    def restore(self) -> None:
        return None

    close = restore
