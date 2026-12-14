"""Give Qt an opaque activation token for a single window-focus request."""

import os


def show_window(window, token: str | None = None) -> None:
    previous = os.environ.get("XDG_ACTIVATION_TOKEN")
    if token:
        os.environ["XDG_ACTIVATION_TOKEN"] = token
    try:
        window.show()
        window.raise_()
        window.requestActivate()
    finally:
        if previous is None:
            os.environ.pop("XDG_ACTIVATION_TOKEN", None)
        else:
            os.environ["XDG_ACTIVATION_TOKEN"] = previous
