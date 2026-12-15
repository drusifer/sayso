"""Exact bounded local commands, independent of Qt and the desktop backend."""

import json
from dataclasses import dataclass

VERBS = frozenset(("show", "toggle", "hold-to-talk", "quit"))
MAX_FRAME = 2048
MAX_TOKEN = 1024


@dataclass(frozen=True)
class Command:
    verb: str
    token: str = ""


def dispatch(command: Command, host) -> bool:
    """Apply a verb to a host with show/toggle_mic/toggle_hold/quit_soon."""
    if command.verb == "show":
        host.show(command.token)
    elif command.verb == "toggle":
        return host.toggle_mic()
    elif command.verb == "hold-to-talk":
        host.toggle_hold()
    elif command.verb == "quit":
        host.quit_soon()
    else:
        return False
    return True


def _unique(pairs):
    values = {}
    for key, value in pairs:
        if key in values:
            raise ValueError("Duplicate command key.")
        values[key] = value
    return values


def _command(document) -> Command:
    if not isinstance(document, dict) or set(document) - {"v", "verb", "token"}:
        raise ValueError("Invalid SaySo command.")
    if type(document.get("v")) is not int or document["v"] != 1:
        raise ValueError("Invalid SaySo command version.")
    verb, token = document.get("verb"), document.get("token", "")
    if not isinstance(verb, str) or verb not in VERBS:
        raise ValueError("Invalid SaySo command.")
    _token(verb, token)
    return Command(verb, token)


def _token(verb, token) -> None:
    if not isinstance(token, str):
        raise ValueError("Invalid SaySo activation token.")
    if (
        len(token.encode("utf-8")) > MAX_TOKEN
        or "\x00" in token
        or (token and verb != "show")
    ):
        raise ValueError("Invalid SaySo activation token.")


def decode_command(frame: bytes) -> Command:
    if len(frame) > MAX_FRAME or not frame.endswith(b"\n") or frame.count(b"\n") != 1:
        raise ValueError("Invalid SaySo command frame.")
    try:
        return _command(json.loads(frame.decode("utf-8"), object_pairs_hook=_unique))
    except (ValueError, UnicodeError, TypeError, RecursionError):
        raise ValueError("Invalid SaySo command.") from None


def encode_command(command: Command) -> bytes:
    document = {"v": 1, "verb": command.verb, "token": command.token}
    _command(document)
    frame = (
        json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
    )
    if len(frame) > MAX_FRAME:
        raise ValueError("SaySo command is too large.")
    return frame
