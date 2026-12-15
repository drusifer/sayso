"""Host clipboard for the terminal: wl-copy when present, else the terminal's OSC 52."""

import shutil
import subprocess  # nosec B404


def copy(text: str, fallback) -> None:
    """Copy `text`; `fallback(text)` is the terminal's own clipboard escape."""
    program = shutil.which("wl-copy")
    if program:
        try:
            subprocess.run(  # nosec B603 - fixed argv, text on stdin
                [program], input=text.encode(), timeout=2, check=True
            )
            return
        except (OSError, subprocess.SubprocessError):
            pass
    fallback(text)
