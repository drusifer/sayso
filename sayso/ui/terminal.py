"""Run the terminal UI on Qt's GLib loop (ADR-0024): the same runtime, another view."""

import logging
import sys

from sayso.startup_error import StartupError

INSTALL_HINT = "The terminal UI needs Textual: pip install 'sayso[tui]'"


async def serve(app, factory, instance=None, guard=None) -> int:
    from sayso.tui.session import TuiSession
    from sayso.ui.application import owned_session

    with owned_session(
        app, factory, TuiSession, instance=instance, guard=guard
    ) as session:
        if session is None:
            print(
                "SaySo is already running. Quit it before starting the terminal UI.",
                file=sys.stderr,
            )
            return 1
        await session.run()
    return 0


def run() -> int:
    try:
        import textual  # noqa: F401
    except ImportError:
        print(INSTALL_HINT, file=sys.stderr)
        return 1
    from PySide6 import QtAsyncio
    from PySide6.QtCore import QCoreApplication

    from sayso.runtime import create_runtime
    from sayso.system.host import desktop
    from sayso.system.paths import log_file
    from sayso.ui.application import prepare_environment

    # The terminal belongs to the screen: log to a file, never stdout/stderr.
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        filename=log_file("tui.log"),
        force=True,
    )
    prepare_environment()
    result = []

    async def main() -> None:
        try:
            result.append(
                await serve(
                    QCoreApplication.instance(),
                    lambda: create_runtime(desktop),
                    guard=desktop.guard_owner,
                )
            )
        except StartupError as error:
            print(f"SaySo could not start: {error}", file=sys.stderr)
            result.append(1)

    # Ending the coroutine stops the loop; QCoreApplication.exit() inside it hangs.
    QtAsyncio.run(main(), keep_running=False)
    return result[0] if result else 1
