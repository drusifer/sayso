"""Parse and route commands; neither configuration nor GUI is loaded here."""

import argparse
import sys

from sayso.command_protocol import VERBS, Command


def parse_args(arguments):
    parser = argparse.ArgumentParser(
        prog="sayso",
        description="Show SaySo or send a command to its running instance. "
        "`tui` runs the terminal UI instead of the window.",
        epilog="Success means command accepted. Check microphone status in SaySo.",
    )
    parser.add_argument("command", nargs="?", choices=sorted((*VERBS, "setup", "tui")))
    parser.add_argument(
        "--background", action="store_true", help="Start without showing a window."
    )
    return parser.parse_args(arguments)


def route(arguments, token, *, send, launch, run) -> int:
    try:
        return _route(arguments, token, send=send, launch=launch, run=run)
    except TimeoutError:
        print("SaySo did not respond in time.", file=sys.stderr)
    except (OSError, ValueError, RuntimeError):
        print(
            "SaySo could not use its private command channel or start the app.",
            file=sys.stderr,
        )
    return 1


def _route(arguments, token, *, send, launch, run) -> int:
    if arguments.background and arguments.command is None:
        return run(None)
    verb = arguments.command or "show"
    command = Command(verb, token if verb == "show" else "")
    result = send(command)
    if result is True:
        return 0
    if result is False:
        print(
            "SaySo could not apply the command. Open the app for details.",
            file=sys.stderr,
        )
        return 1
    if verb == "quit":
        return 0
    if arguments.background or arguments.command is None:
        return run(command)
    launch(command)
    return 0
