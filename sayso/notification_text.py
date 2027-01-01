"""Status-only notification text; arbitrary diagnostics never leave the app."""

import re

from sayso.controller import LOOK
from sayso.local_models import (
    CACHE_UNUSABLE,
    DOWNLOAD_FAILED,
    INTEGRITY_FAILED,
    MISSING_OR_DAMAGED,
    UNCACHED_NOTICE,
)
from sayso.tiny_asr_stream import LIMIT_REACHED, LIMIT_REACHED_PRIVATE, LOAD_FAILED

_MIC_16KHZ = "No microphone supporting 16 kHz mono PCM16 is available."
_ENGINE_UNREADABLE = "Speech engine setting could not be read. Open Settings."
_ENGINE_READ_ERROR = re.compile(
    r"^Speech engine setting cannot be read \([A-Za-z_][A-Za-z0-9_]*\)\.$"
)

_KNOWN = {
    "Final transcription could not be confirmed.": (
        "Final transcription was not confirmed. Check Output for missing last words "
        "before using it."
    ),
    "Stopped before the speech server was connected. Nothing was sent.": (
        "Nothing was sent: the speech server was not connected. "
        "Wait for connection before speaking."
    ),
    "Password field: speech is not kept in Output or sent for cleanup.": (
        "Password field: speech was not saved or cleaned. "
        "Move to a non-password field to dictate."
    ),
    "Your field may have changed. Check it: the old text may be gone.": (
        "Your text box may have changed: the old text may be gone. Check it, and "
        "copy what you need from SaySo."
    ),
    "Original text kept. The cleaned text is in Output text.": (
        "Cleaned text could not be inserted. Use Copy in SaySo Output, "
        "then paste it where needed."
    ),
    "Original text kept. The answer is in Output text.": (
        "The answer could not be inserted. Use Copy in SaySo Output, "
        "then paste it where needed."
    ),
    LIMIT_REACHED: LIMIT_REACHED,
    LIMIT_REACHED_PRIVATE: LIMIT_REACHED_PRIVATE,
    LOAD_FAILED: LOAD_FAILED,
    MISSING_OR_DAMAGED: MISSING_OR_DAMAGED,
    CACHE_UNUSABLE: CACHE_UNUSABLE,
    DOWNLOAD_FAILED: DOWNLOAD_FAILED,
    INTEGRITY_FAILED: INTEGRITY_FAILED,
    UNCACHED_NOTICE: UNCACHED_NOTICE,
    _MIC_16KHZ: _MIC_16KHZ,
    "Speech engine setting must be 'local' or 'remote'.": (
        "Speech engine setting needs attention. Open Settings."
    ),
    "Speech engine setting is not UTF-8 text.": _ENGINE_UNREADABLE,
    "Speech engine setting is over 64 characters; shorten it.": _ENGINE_UNREADABLE,
}


def safe_status(message: str, identifier: str) -> str:
    if message in (LOOK[True][0], LOOK[False][0]):
        return message
    if message in _KNOWN:
        return _KNOWN[message]
    if _ENGINE_READ_ERROR.fullmatch(message):
        return _ENGINE_UNREADABLE
    if identifier == "cleanup":
        return (
            "Cleanup could not finish automatically. Check the cleanup status "
            "and Output in SaySo; copy any available result."
        )
    if identifier == "settings":
        return "Settings need attention. Open SaySo."
    text = message[:4096].lower()
    if "key" in text:
        return "Speech server API key is missing or was rejected."
    if "server" in text or "connection" in text:
        return "Speech server connection needs attention. See SaySo."
    if "microphone" in text or "capture" in text:
        return "Microphone capture needs attention. See SaySo."
    if "ibus" in text or "input method" in text:
        return "Input method needs attention. See SaySo."
    if "hold to talk" in text or "shortcut" in text:
        return "Hold to talk is unavailable. See SaySo."
    return (
        "Dictation reported a problem. Check Output for missing words, then "
        "check the microphone and speech server before retrying."
    )
