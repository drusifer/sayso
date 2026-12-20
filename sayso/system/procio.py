"""Bounded subprocess pipes and owned-process shutdown, without select on pipes."""

import contextlib
import os
import signal
import subprocess  # nosec B404
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from queue import Empty, Full, Queue

CHUNK = 65536
QUEUE_CHUNKS = 32


class ProcessClosedError(Exception):
    """A pipe was closed; carries no process output."""


class ProcessOverflowError(Exception):
    """A configured input/output byte bound was exceeded."""


class ProcessTimeoutError(Exception):
    """A deadline expired; carries no argv or process output."""


def remaining(deadline: float) -> float:
    seconds = deadline - time.monotonic()
    if seconds <= 0:
        raise ProcessTimeoutError("Process I/O timed out.")
    return seconds


def terminate(process, *, wait=False) -> None:
    """Signal only the owned process group; callers choose whether to reap now."""
    with contextlib.suppress(ProcessLookupError):
        if os.name == "posix" and isinstance(process.pid, int):
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()  # Windows wrapper closes its job even after parent exit.
    if wait:
        try:
            process.wait(timeout=1)
        except subprocess.TimeoutExpired:
            raise ProcessTimeoutError("Process shutdown timed out.") from None


def spawn(command, *, popen=subprocess.Popen, **options):
    """The process edge selects native ownership; provider code is platform neutral."""
    options.setdefault("stdin", subprocess.PIPE)
    options.setdefault("stdout", subprocess.PIPE)
    options.setdefault("stderr", subprocess.DEVNULL)
    options.setdefault("start_new_session", True)
    if os.name == "nt":
        from sayso.win.processes import spawn as owned_spawn

        return owned_spawn(command, popen=popen, **options)
    return popen(command, **options)


class _Reader:
    def __init__(self, stream, stop, maximum, *, discard=False) -> None:
        self.stream, self.stop, self.maximum = stream, stop, maximum
        self.discard = discard
        self._condition = threading.Condition()
        self._chunks = deque()
        self._size = 0
        self._eof = False
        self._error = None
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self) -> None:
        read = getattr(self.stream, "read1", self.stream.read)
        try:
            while not self.stop.is_set():
                data = read(min(CHUNK, self.maximum + 1))
                if not data:
                    break
                if not self.discard:
                    self._push(data)
        except (OSError, ValueError):
            self._error = ProcessClosedError("Process pipe closed.")
        except ProcessOverflowError as error:
            self._error = error
        finally:
            with self._condition:
                self._eof = True
                self._condition.notify_all()
            with contextlib.suppress(OSError, ValueError):
                self.stream.close()

    def _push(self, data) -> None:
        if len(data) > self.maximum:
            raise ProcessOverflowError("Process output was too large.")
        with self._condition:
            while not self.stop.is_set() and (
                len(self._chunks) >= QUEUE_CHUNKS
                or self._size + len(data) > self.maximum
            ):
                self._condition.wait(0.05)
            if not self.stop.is_set():
                self._chunks.append(data)
                self._size += len(data)
                self._condition.notify_all()

    def next(self, deadline):
        with self._condition:
            while not (self._chunks or self._eof or self.stop.is_set()):
                self._condition.wait(remaining(deadline))
            if self.stop.is_set():
                raise ProcessClosedError("Process pipe closed.")
            if self._error is not None:
                raise self._error
            if not self._chunks:
                return b""
            data = self._chunks.popleft()
            self._size -= len(data)
            self._condition.notify_all()
            return data

    def close(self) -> None:
        with self._condition:
            self._chunks.clear()
            self._size = 0
            self._condition.notify_all()


@dataclass
class _Write:
    payload: bytes
    eof: bool
    done: threading.Event = field(default_factory=threading.Event)
    error: Exception | None = None


class _Writer:
    def __init__(self, stream, stop, maximum) -> None:
        self.stream, self.stop, self.maximum = stream, stop, maximum
        self.queue = Queue(maxsize=1)
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def submit(self, payload, deadline, *, eof=False):
        remaining(deadline)
        if len(payload) > self.maximum:
            raise ProcessOverflowError("Process input was too large.")
        request = _Write(payload, eof)
        try:
            self.queue.put(request, timeout=remaining(deadline))
        except Full:
            raise ProcessTimeoutError("Process write timed out.") from None
        return request

    def wait(self, request, deadline) -> None:
        while not request.done.wait(min(0.05, remaining(deadline))):
            if self.stop.is_set():
                raise ProcessClosedError("Process pipe closed.")
        if request.error is not None:
            raise request.error

    def _run(self) -> None:
        try:
            while not self.stop.is_set():
                try:
                    request = self.queue.get(timeout=0.05)
                except Empty:
                    continue
                self._write(request)
                if request.eof or request.error is not None:
                    return
        finally:
            with contextlib.suppress(OSError, ValueError):
                self.stream.close()

    def _write(self, request) -> None:
        try:
            offset = 0
            while offset < len(request.payload):
                if self.stop.is_set():
                    raise ProcessClosedError("Process pipe closed.")
                written = self.stream.write(request.payload[offset : offset + 4096])
                if not written:
                    raise ProcessClosedError("Process pipe closed.")
                offset += written
            self.stream.flush()
            if request.eof:
                self.stream.close()
        except (OSError, ValueError, ProcessClosedError):
            request.error = ProcessClosedError("Process pipe closed.")
        finally:
            request.payload = b""
            request.done.set()


class ProcessPipes:
    """Serialized RPC or one-shot I/O; reads and writes have independent workers."""

    def __init__(self, process, maximum_bytes) -> None:
        self.process, self.maximum = process, maximum_bytes
        self._stop = threading.Event()
        self._stdout = _Reader(process.stdout, self._stop, maximum_bytes)
        self._writer = _Writer(process.stdin, self._stop, maximum_bytes)
        self.threads = [self._stdout.thread, self._writer.thread]
        self._stderr = None
        self._buffer = bytearray()
        if process.stderr is not None:
            self._stderr = _Reader(
                process.stderr, self._stop, maximum_bytes, discard=True
            )
            self.threads.append(self._stderr.thread)

    def write(self, payload: bytes, deadline: float) -> None:
        self._writer.wait(self._writer.submit(payload, deadline), deadline)

    def readline(self, deadline: float) -> bytes:
        remaining(deadline)
        while b"\n" not in self._buffer:
            chunk = self._stdout.next(deadline)
            if not chunk:
                raise ProcessClosedError("Process response ended before a newline.")
            self._buffer.extend(chunk)
            if len(self._buffer) > self.maximum:
                raise ProcessOverflowError("Process output was too large.")
        line, _, rest = self._buffer.partition(b"\n")
        self._buffer = bytearray(rest)
        return bytes(line)

    def communicate(self, payload, deadline) -> bytes:
        writing = self._writer.submit(payload, deadline, eof=True)
        output = bytearray()
        while chunk := self._stdout.next(deadline):
            output.extend(chunk)
            if len(output) > self.maximum:
                raise ProcessOverflowError("Process output was too large.")
        self._writer.wait(writing, deadline)
        try:
            self.process.wait(timeout=remaining(deadline))
        except subprocess.TimeoutExpired:
            raise ProcessTimeoutError("Process exit timed out.") from None
        return bytes(output)

    def close(self) -> None:
        if self._stop.is_set():
            return
        self._stop.set()
        self._buffer.clear()
        self._stdout.close()
        if self._stderr is not None:
            self._stderr.close()
        try:
            terminate(self.process, wait=True)
        finally:
            for thread in self.threads:
                thread.join(timeout=0.2)


def communicate_bounded(process, payload, deadline, max_bytes) -> bytes:
    pipes = ProcessPipes(process, max_bytes)
    try:
        return pipes.communicate(payload, deadline)
    finally:
        pipes.close()
