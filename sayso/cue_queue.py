"""Bounded coalescing of status cues; contains no GUI or audio calls."""

from collections import deque

from sayso.sound_cues import CUE_FILES


class CueQueue:
    def __init__(self) -> None:
        self.pending = deque(maxlen=4)
        self.current = None
        self._closed = False

    def offer(self, cue: str) -> str | None:
        if (
            self._closed
            or cue not in CUE_FILES
            or cue == self.current
            or cue in self.pending
        ):
            return None
        self.pending.append(cue)
        return self._next() if self.current is None else None

    def _next(self) -> str | None:
        self.current = self.pending.popleft() if self.pending else None
        return self.current

    def finish(self) -> str | None:
        return self._next()

    def close(self) -> None:
        self._closed = True
        self.pending.clear()
        self.current = None
