"""Status-only notification text; arbitrary diagnostics never leave the app."""

from sayso.controller import LOOK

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
}


def safe_status(message: str, identifier: str) -> str:
    if message in (LOOK[True][0], LOOK[False][0]):
        return message
    if message in _KNOWN:
        return _KNOWN[message]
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
