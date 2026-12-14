"""Toolkit-free cleanup presentation shared by the status and recovery views."""

from dataclasses import dataclass

from sayso.voice_command import CLEANUP, FIX, PROMPT

COPY_LABEL = {
    CLEANUP: "Copy cleaned text",
    PROMPT: "Copy answer",
    FIX: "Copy correction",
}
CLEANUP_SUBTITLE = (
    "Correct grammar after stopping, or start with 'prompt' or 'fix'. "
    "Changes apply from the next dictation."
)


@dataclass(frozen=True)
class CleanupView:
    message: str
    mode: str
    said: str
    old_text: str
    unsent: str


def cleanup_view(cleanup) -> CleanupView:
    status = cleanup.error or (
        (cleanup.status or "Cleaning text…") if cleanup.processing else cleanup.status
    )
    warning = getattr(cleanup, "settings_error", None)
    warning = warning if isinstance(warning, str) else None
    message = "\n".join(dict.fromkeys(filter(None, (warning, status))))
    return CleanupView(
        message, cleanup.mode, cleanup.said, cleanup.old_text, cleanup.unsent
    )
