"""Whether to take text out of a box and what to put there, the same everywhere.

`fix` replaces from the matched words to the cursor. Cleanup and `prompt` replace
the dictated words where there was no live preview to swap. A platform subclasses
this to say whether its keys can reach the box (`_blocked`) and to send them
(`_send`); everything else is decided here from `BoxMemory`.
"""

import logging
from collections.abc import Callable

from sayso.box_memory import BoxMemory, Source
from sayso.fix_match import Edit
from sayso.replacement import Replacement, backspaces, ends_with

logger = logging.getLogger("sayso.field_replace")


class Replacer:
    busy = False
    holds_engine = False

    def __init__(self, memory: BoxMemory) -> None:
        self._memory = memory

    def abort(self) -> None:
        """A new dictation or Quit, while a replacement is still going."""

    def _enabled(self) -> bool:
        return True

    def _preview(self, _token) -> bool:
        """Whether the spoken words are a live preview rather than box text."""
        return False

    def _blocked(self, token) -> str:
        """Why keys cannot reach the passage's box, "" if they can."""
        raise NotImplementedError

    def _send(
        self,
        token,
        erase: int,
        text: str,
        kept: str,
        done: Callable[[Replacement], None],
    ) -> None:
        """BackSpace `erase` times and insert `text`; `kept` stays before it."""
        raise NotImplementedError

    def replace_box(
        self,
        token,
        source: Source,
        edit: Edit,
        done: Callable[[Replacement], None],
    ) -> None:
        """Replace from the match to the cursor. `done` runs exactly once.

        Landed spoken words are removed in the same run, before the old text.
        """
        removed = source.text[edit.start :]
        typed = edit.new + source.text[edit.end :]
        if reason := self._box_refusal(token, source):
            logger.info("Replacement refused reason=%s", reason)
            done(Replacement.UNTOUCHED)
            return
        erase = backspaces(removed + source.tail)
        self._send(token, erase, typed, source.text[: edit.start], done)

    def replace_words(
        self,
        token,
        original: str,
        cleaned: str,
        done: Callable[[Replacement], None],
    ) -> None:
        """Replace the dictated words with `cleaned`. `done` runs exactly once."""
        if reason := self._dictation_refusal(token, original):
            logger.info("Replacement refused reason=%s", reason)
            done(Replacement.UNTOUCHED)
            return
        held = token.landed
        box = self._memory.target(pending_words=True) or ""
        kept = box[: -len(held)] if ends_with(box, held) else ""
        self._send(token, backspaces(held), cleaned, kept, done)

    def _words_refusal(self, token, source: Source) -> str:
        """Whether the spoken words are a live preview, or exactly what landed."""
        preview = self._preview(token)
        landed = token.landed
        if preview and landed:
            return "mixed_words"
        if preview:
            return "no_words" if source.tail else ""
        if not (landed and source.tail and len(source.tail) == len(landed)):
            return "no_words"
        return ""

    def _box_refusal(self, token, source: Source) -> str:
        if not self._enabled():
            return "off"
        if not source.from_box:
            return "no_box_text"
        if not source.at_cursor:
            return "target_not_at_cursor"
        if reason := self._words_refusal(token, source) or self._blocked(token):
            return reason
        return "" if self._memory.still(source) else "state_changed"

    def _dictation_refusal(self, token, original: str) -> str:
        if not self._enabled():
            return "off"
        held = getattr(token, "landed", "")
        if not original or not held:
            return "no_words"
        if reason := self._blocked(token):
            return reason
        # The passage is still current, even when its model response took longer
        # than the lifetime of the fallback text for a future fix command.
        box = self._memory.target(pending_words=True)
        return "" if box is not None and ends_with(box, held) else "state_changed"
