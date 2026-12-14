"""Status-only notification text; arbitrary diagnostics never leave the app."""

from sayso.controller import LOOK


def safe_status(message: str, identifier: str) -> str:
    if message in (LOOK[True][0], LOOK[False][0]):
        return message
    if identifier == "cleanup":
        return "Cleanup needs attention. See SaySo."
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
    return "SaySo needs attention. Open the app for details."
