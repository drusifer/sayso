"""The cleanup rules in use: the owner's edited copy, or the built-in ones.

Read for every request, so a change applies to the next dictation. A copy that
cannot be used is an error: cleanup stops rather than follow other rules silently.
"""

import contextlib
import logging
import os

from sayso.cleanup_error import CleanupError
from sayso.rubric import RULES
from sayso.system.paths import config_file
from sayso.text_file import read_limited, write_private

__all__ = ["current_rules", "save_rules"]  # public Qt settings API (Phase 5)

logger = logging.getLogger("sayso.rules")

RULES_FILE = config_file("rules.txt")
MAX_CHARS = 20_000


def _rejected(reason: str) -> CleanupError:
    message = f"{RULES_FILE} {reason}. Original text kept."
    logger.error(message)
    return CleanupError(message)


def current_rules() -> str:
    content = read_limited(RULES_FILE, MAX_CHARS, _rejected)
    if content is None:
        return RULES
    if not content.strip():
        raise _rejected("is empty; delete it to use the built-in rules")
    return content


def check_rules(text: str) -> None:
    if len(text) > MAX_CHARS:
        raise ValueError(f"Instructions are limited to {MAX_CHARS} characters.")


def save_rules(text: str) -> None:
    """Blank or unchanged text removes the copy, so built-in updates apply again."""
    check_rules(text)
    if text.strip() in ("", RULES.strip()):
        with contextlib.suppress(FileNotFoundError):
            os.unlink(os.path.expanduser(RULES_FILE))
        return
    write_private(RULES_FILE, text.rstrip() + "\n")
