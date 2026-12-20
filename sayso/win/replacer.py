"""Use ValuePattern for whole-control fixes and SendInput for dictated words."""

from sayso.replacement import Replacement
from sayso.replacer import Replacer


class WinReplacer(Replacer):
    def __init__(self, entry) -> None:
        super().__init__(entry.memory)
        self._entry = entry

    def _blocked(self, token) -> str:
        return self._entry.blocked(token)

    def replace_box(self, token, source, edit, done) -> None:
        outcome = Replacement.UNTOUCHED
        if source.control_value is not None:
            corrected = edit.apply(source.text)
            outcome = self._entry.fix_control(token, source.control_value, corrected)
        done(outcome)

    def _send(self, token, erase, text, kept, done) -> None:
        outcome = self._entry.send_replacement(token, erase, text)
        if outcome is Replacement.SENT:
            self._memory.kept_before(kept)
        elif outcome is Replacement.UNCERTAIN:
            self._memory.disturbed()
        done(outcome)
