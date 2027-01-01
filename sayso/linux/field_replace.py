"""The only code that removes committed text. It is switched on.

`ENABLED` is a code constant on purpose: no setting, file or variable changes it.
It is True on the owner's recorded acceptance of the risk (SEC-011 in
`agents/switch/accepted-risks.json`, expires 2027-03-09). Set it to False on any
wrong removal, or on expiry without renewal. It also gates holding the input
method after a delivery (for the 30 seconds of `box_memory.EXPIRY`), so off means
nothing is removed and no extra keys are seen.

With a live preview the spoken words are not in the box and only the old text is
removed. In an app with no preview they are in the box as ordinary text, and one run
of BackSpaces removes them as well as the old text (`Source.tail`).

Nothing can confirm what an app did with the keys, so a replacement is never
reported as done, only as sent.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass

import gi

gi.require_version("IBus", "1.0")
from gi.repository import GLib, IBus

from sayso.box_memory import BoxMemory
from sayso.linux.ibus_engine import RELEASED, SaySoEngine
from sayso.replacement import Replacement
from sayso.replacer import Replacer

logger = logging.getLogger("sayso.field_replace")

ENABLED = True
WAIT_MS = 150  # keys and committed text travel separately: let the keys land
BACKSPACE_KEYCODE = 14  # evdev


@dataclass(eq=False)
class _Removal:
    """Keys are gone and the correction is waiting."""

    engine: object
    typed: str  # the changed words and everything after them
    kept: str  # the text before the match, which stays in the box
    done: Callable[[Replacement], None]
    interrupted: bool = False


class FieldReplacer(Replacer):
    """The IBus mechanics: forwarded BackSpaces, a short wait, then a commit."""

    def __init__(self, entry, memory: BoxMemory) -> None:
        super().__init__(memory)
        self._entry = entry
        self._removal: _Removal | None = None
        SaySoEngine.on_interaction = self.interrupt

    @property
    def busy(self) -> bool:
        return self._removal is not None

    @property
    def holds_engine(self) -> bool:
        """Stay the input method, to see what happens to the box after a delivery."""
        return (
            ENABLED
            and self._entry.private_field is not True
            and self._memory.delivered_recently()
        )

    def _enabled(self) -> bool:
        return ENABLED

    def _preview(self, token) -> bool:
        return (
            token.valid
            and getattr(token, "preview", True)
            and token.preedit_active
            and not getattr(token, "draft", "")
        )

    def _blocked(self, token) -> str:
        if token.engine is None:
            return "no_engine"
        if token.sensitive or self._entry.private_field:
            return "private_field"
        return "" if self._entry.focused(token.engine) else "state_changed"

    def _send(
        self,
        token,
        erase: int,
        text: str,
        kept: str,
        done: Callable[[Replacement], None],
    ) -> None:
        """BackSpace, wait, commit."""
        engine = token.engine
        self._entry.discard_passage(token)  # the spoken words leave the box
        removal = self._removal = _Removal(engine, text, kept, done)
        self._memory.disturbed()  # SEC-013: forget the old text however this ends
        for _ in range(erase):
            engine.forward_key_event(IBus.KEY_BackSpace, BACKSPACE_KEYCODE, 0)
            engine.forward_key_event(IBus.KEY_BackSpace, BACKSPACE_KEYCODE, RELEASED)
        GLib.timeout_add(WAIT_MS, lambda: self._finish(removal))

    def interrupt(self) -> None:
        """A key, focus change or disable. Only noted: it may come from a key press."""
        if self._removal:
            self._removal.interrupted = True

    def abort(self) -> None:
        """A new dictation or Quit: settle now, and commit nothing."""
        if self._removal:
            self._removal.interrupted = True
            self._finish(self._removal)

    def _finish(self, removal: _Removal) -> bool:
        if removal is not self._removal:
            return False  # already settled
        self._removal = None
        if removal.interrupted or not self._entry.focused(removal.engine):
            outcome = Replacement.UNCERTAIN
        else:
            self._entry.commit(removal.typed)
            self._memory.kept_before(removal.kept)  # the whole box is known again
            outcome = Replacement.SENT
        logger.info("Replacement outcome=%s", outcome.value)
        removal.done(outcome)
        return False  # run the timer once
