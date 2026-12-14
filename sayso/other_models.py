"""A one-shot, tool-less Claude CLI call.

Uses the owner's own CLI sign-in. Text goes through stdin, never arguments.
"""

import shutil
import subprocess  # nosec B404
import tempfile
import threading
import time
from pathlib import Path

from sayso import model_names
from sayso.cleanup import (
    MAX_CLI_BYTES,
    MAX_INPUT_CHARS,
    CleanupError,
    instructions,
    request_text,
    validated_text,
)
from sayso.system.procio import (
    ProcessClosedError,
    ProcessOverflowError,
    ProcessTimeoutError,
    communicate_bounded,
    terminate,
)
from sayso.voice_command import CLEANUP, Mode, label, validate_mode

TIMEOUT = 30.0


def _executable() -> str | None:
    return shutil.which("claude") or shutil.which(
        str(Path.home() / ".local" / "bin" / "claude")
    )


class ClaudeCleaner:
    """Run the CLI in an empty temporary directory, one process per passage."""

    name = "Claude"

    def __init__(self, timeout: float = TIMEOUT) -> None:
        self.timeout = timeout
        self._lock = threading.Lock()
        self._processes: set[subprocess.Popen] = set()
        self._cancelled = False

    @property
    def available(self) -> bool:
        return _executable() is not None

    def prepare(self) -> None:
        """Nothing stays warm: each passage starts its own process."""

    def clean(self, text: str, context: str = "", *, mode: Mode = CLEANUP) -> str:
        validate_mode(mode)
        executable = _executable()
        if not executable:
            raise CleanupError("claude is not installed.")
        if len(text) > MAX_INPUT_CHARS:
            raise CleanupError("Dictation is too long for cleanup; original text kept.")
        prompt_body = request_text(text, context, mode)
        arguments = self._arguments(mode)
        with tempfile.TemporaryDirectory(prefix="sayso-compare-") as directory:
            output = self._run([executable, *arguments], prompt_body, directory, mode)
        return validated_text(output, mode)

    @staticmethod
    def _arguments(mode: Mode = CLEANUP) -> list[str]:
        return [
            "-p",
            "--safe-mode",
            "--permission-prompts",
            "none",
            "--tools",
            "",
            "--strict-mcp-config",
            "--setting-sources",
            "",
            "--no-session-persistence",
            "--disable-slash-commands",
            "--model",
            model_names.current("Claude"),
            "--system-prompt",
            instructions(mode),
        ]

    def _run(self, command: list[str], prompt: str, directory: str, mode: Mode) -> str:
        name = label(mode)
        with self._lock:
            if self._cancelled:
                raise CleanupError("Cancelled.")
            process = subprocess.Popen(  # nosec B603
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                cwd=directory,
                start_new_session=True,
            )
            self._processes.add(process)
        try:
            raw = communicate_bounded(
                process,
                prompt.encode("utf-8"),
                time.monotonic() + self.timeout,
                MAX_CLI_BYTES,
            )
        except ProcessOverflowError:
            raise CleanupError(f"{name} response was too large.") from None
        except ProcessTimeoutError:
            raise CleanupError("Timed out.") from None
        except ProcessClosedError:
            raise CleanupError(
                "Claude connection closed; original text kept."
            ) from None
        finally:
            with self._lock:
                self._processes.discard(process)
        if self._cancelled:
            raise CleanupError("Cancelled.")
        if process.returncode:
            raise CleanupError("Claude failed. Check its sign-in or usage limit.")
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            raise CleanupError(f"{name} returned an invalid response.") from None

    def cancel(self) -> None:
        with self._lock:
            self._cancelled = True
            for process in self._processes:
                terminate(process)
