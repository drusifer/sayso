"""Shared replacement outcomes and safe copy-only behavior for an absent adapter."""

from enum import Enum


class Replacement(Enum):
    UNTOUCHED = "untouched"
    SENT = "sent"
    UNCERTAIN = "uncertain"


class NoReplacement:
    busy = False
    holds_engine = False

    def abort(self) -> None:
        return None

    def replace_box(self, _token, _source, _edit, done) -> None:
        done(Replacement.UNTOUCHED)
