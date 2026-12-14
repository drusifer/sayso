"""Bounded PCM handoff from a main-thread audio device to a stream reader."""

import threading

CAPACITY = 3840 * 8  # 640 ms; reconnect buffering remains in StreamingSTT
STALL_SECONDS = 2.0


class CaptureBuffer:
    """Stop/stall discards samples and wakes readers without a GUI round trip."""

    def __init__(self, capacity=CAPACITY, stall_seconds=STALL_SECONDS) -> None:
        self._capacity = max(2, capacity // 2 * 2)
        self._stall_seconds = stall_seconds
        self._condition = threading.Condition()
        self._data = bytearray()
        self._closed = False

    @property
    def closed(self) -> bool:
        with self._condition:
            return self._closed

    def feed(self, data: bytes) -> None:
        with self._condition:
            if self._closed:
                return
            excess = max(0, len(self._data) + len(data) - self._capacity)
            drop = (excess + 1) // 2 * 2  # discard whole PCM16 samples only
            if drop <= len(self._data):
                del self._data[:drop]
                self._data.extend(data)
            else:
                # Bound allocations, preserving alignment across a partial sample.
                offset = drop - len(self._data)
                self._data.clear()
                self._data.extend(data[offset:])
            self._condition.notify_all()

    def read(self, size: int) -> bytes:
        with self._condition:
            ready = self._condition.wait_for(
                lambda: self._closed or len(self._data) >= 2,
                timeout=self._stall_seconds,
            )
            if not ready:
                self._closed = True
            if self._closed:
                self._data.clear()
                return b""
            count = min(size, len(self._data)) // 2 * 2
            data = bytes(self._data[:count])
            del self._data[:count]
            return data

    def clear(self) -> None:
        with self._condition:
            self._data.clear()

    def close(self) -> None:
        with self._condition:
            self._closed = True
            self._data.clear()
            self._condition.notify_all()
