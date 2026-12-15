"""SaySo entry point: one Qt app and explicit desktop setup."""

import logging
import os
import sys

from sayso.cli import parse_args, route
from sayso.linux import former_name


def _run_app(initial=None) -> int:
    from sayso.ui.application import run

    former_name.copy_config()
    return run(initial)


def _run_tui() -> int:
    from sayso.ui.terminal import run

    former_name.copy_config()
    return run()


def main() -> int:
    arguments = parse_args(sys.argv[1:])
    if arguments.command == "tui":
        return _run_tui()  # owns the terminal and its own log file
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )
    if arguments.command == "setup":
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
