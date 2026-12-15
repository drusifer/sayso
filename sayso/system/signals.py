"""Quit on SIGHUP/SIGINT/SIGTERM and put the previous handlers back afterwards."""

import signal

QUIT_SIGNALS = tuple(  # Windows has no SIGHUP
    getattr(signal, name)
    for name in ("SIGHUP", "SIGINT", "SIGTERM")
    if hasattr(signal, name)
)


class QuitSignals:
    def __init__(self) -> None:
        self._previous = {}

    def install(self, handler) -> None:
        for number in QUIT_SIGNALS:
            self._previous[number] = signal.getsignal(number)
            signal.signal(number, lambda _number, _frame: handler())

    def restore(self) -> None:
        for number, handler in self._previous.items():
            signal.signal(number, handler)
        self._previous.clear()
