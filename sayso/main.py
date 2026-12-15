"""SaySo entry point: one Qt app and explicit desktop setup."""

import logging
import os
import sys

from sayso.cli import parse_args, route
from sayso.linux import former_name
from sayso.system.host import WINDOWS


def _copy_former_config() -> None:
    if not WINDOWS:  # there was no Nerd-Dock on Windows
        former_name.copy_config()


def _run_app(initial=None) -> int:
    from sayso.ui.application import run

    _copy_former_config()
    return run(initial)


def _run_tui() -> int:
    from sayso.ui.terminal import run

    _copy_former_config()
    return run()


def _log_handlers() -> list[logging.Handler]:
    """The console; on Windows also a file, since a background app has none."""
    handlers: list[logging.Handler] = []
    if sys.stdout is not None:
        handlers.append(logging.StreamHandler(sys.stdout))
    if WINDOWS:
        from sayso.system.paths import log_file

        handlers.append(logging.FileHandler(log_file("sayso.log"), encoding="utf-8"))
    return handlers


def main() -> int:
    arguments = parse_args(sys.argv[1:])
    if arguments.command == "tui":
        return _run_tui()  # owns the terminal and its own log file
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=_log_handlers(),
    )
    if arguments.command == "setup":
        if WINDOWS:
            print("Nothing to set up on Windows yet: run `sayso`.")
            return 0
        from sayso.linux import desktop_setup

        return desktop_setup.run()
    from sayso.system.instance import send_command
    from sayso.system.launch import launch

    return route(
        arguments,
        os.environ.get("XDG_ACTIVATION_TOKEN", ""),
        send=send_command,
        launch=launch,
        run=_run_app,
    )


if __name__ == "__main__":
    sys.exit(main())
