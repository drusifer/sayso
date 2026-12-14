"""The single Qt application, with native commands and neutral services."""

import logging
import os
import sys

from sayso.startup_error import StartupError


def prepare_environment() -> None:
    """An input-method server must not also be a direct IBus client."""
    for variable in ("QT_IM_MODULE", "QT_IM_MODULES"):
        os.environ.pop(variable, None)


def run_application(app, factory, *, initial=None, instance=None) -> int:
    if "Glib" not in app.eventDispatcher().metaObject().className():
        raise StartupError("SaySo requires Qt's GLib event dispatcher.")
    from sayso.linux.startup import desktop_preferences, guard_owner
    from sayso.system.instance import CommandServer
    from sayso.system.launch import send_when_ready
    from sayso.ui.app import AppSession

    server = instance if instance is not None else CommandServer()
    runtime = session = None
    try:
        if not server.acquire():
            if initial is not None:
                send_when_ready(initial)
            return 0
        guard_owner()
        runtime = factory()
        session = AppSession(runtime, app, preferences=desktop_preferences())
        server.serve(session.command)
        app.aboutToQuit.connect(server.close)
        session.start(show=False)
        if initial is not None:
            session.command(initial)
        return app.exec()
    finally:
        try:
            if session is not None:
                session.close()
            elif runtime is not None:
                runtime.close()
        finally:
            server.close()


def run(initial=None) -> int:
    prepare_environment()
    from PySide6.QtGui import QGuiApplication

    from sayso.runtime import create_runtime

    logging.basicConfig(level=logging.INFO)
    app = QGuiApplication(sys.argv)
    try:
        return run_application(
            app,
            create_runtime,
            initial=initial,
        )
    except StartupError as error:
        logging.getLogger("sayso.app").error("SaySo could not start: %s", error)
        return 1
    except Exception as error:
        logging.getLogger("sayso.app").error(
            "SaySo could not start (%s).", type(error).__name__
        )
        return 1


if __name__ == "__main__":
    sys.exit(run())
