"""Bounded, status-only desktop notifications on one private asyncio loop."""

import asyncio
import hashlib
import logging
import threading

from desktop_notifier import DesktopNotifier, Urgency

from sayso.notification_text import safe_status

logger = logging.getLogger("sayso.notify")
KINDS = frozenset(("dictation", "problem", "cleanup", "settings"))
TIMEOUT = 2.0


def desktop_backend():
    # The dependency logs notification objects and backend traceback bodies at
    # debug/warning level. Suppress those; our wrapper emits only error types.
    dependency_log = logging.getLogger("desktop_notifier")
    dependency_log.addHandler(logging.NullHandler())
    dependency_log.propagate = False
    return DesktopNotifier(app_name="SaySo")


class Notifications:
    """Coalesce pending work by kind and serialize clear-old then send-new."""

    def __init__(self, *, factory=desktop_backend) -> None:
        self._factory = factory
        self._lock = threading.Lock()
        self._pending = {}
        self._versions = dict.fromkeys(KINDS, 0)
        self._last = {}
        self._once = {}
        self._closed = False
        self._final = None
        self._loop = self._wake = None
        self._ready = threading.Event()
        self.stopped = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self._ready.wait(0.5)

    def notify(self, message: str, identifier="dictation", high=False, *, once=False):
        if identifier not in KINDS:
            return
        signature = (hashlib.sha256(message[:4096].encode()).digest(), high)
        body = safe_status(message, identifier)
        with self._lock:
            if self._closed or self._last.get(identifier) == signature:
                return
            if once and self._once.get(identifier) == signature:
                return
            if once:
                self._once[identifier] = signature
            self._last[identifier] = signature
            self._enqueue(identifier, body, high)

    def withdraw(self, identifier: str) -> None:
        if identifier not in KINDS:
            return
        with self._lock:
            if self._closed:
                return
            self._last.pop(identifier, None)
            self._enqueue(identifier, None, False)

    def _enqueue(self, identifier, body, high) -> None:
        self._versions[identifier] += 1
        self._pending[identifier] = (self._versions[identifier], body, high)
        self._signal()

    def _signal(self) -> None:
        if self._loop is not None and not self._loop.is_closed():
            try:
                self._loop.call_soon_threadsafe(self._wake.set)
            except RuntimeError:
                pass  # the worker can finish between the closed check and call

    def _run(self) -> None:
        loop = asyncio.new_event_loop()
        try:
            asyncio.set_event_loop(loop)
            self._wake = asyncio.Event()
            self._loop = loop
            backend = self._factory()
            self._ready.set()
            loop.run_until_complete(self._work(backend))
        except Exception as error:
            self._failed(error)
        finally:
            self._ready.set()
            loop.close()
            self.stopped.set()

    async def _work(self, backend) -> None:
        visible = {}
        while True:
            with self._lock:
                if self._closed:
                    break
                if self._pending:
                    identifier = next(iter(self._pending))
                    update = self._pending.pop(identifier)
                else:
                    self._wake.clear()
                    identifier = None
            if identifier is None:
                await self._wake.wait()
                continue
            await self._deliver(backend, visible, identifier, update)
        # Existing statuses may outlive the process, as ordinary desktop notices
        # do. A quit-interrupted replacement must still warn after the window goes.
        if self._final is not None:
            previous = visible.get("cleanup")
            if previous is None or await self._clear(backend, previous):
                await self._send(backend, self._final, "cleanup", True)

    async def _deliver(self, backend, visible, identifier, update) -> None:
        """Apply one generation without losing clear-before-send ordering."""
        generation, body, high = update
        previous = visible.pop(identifier, None)
        if previous is not None:
            if not await self._clear(backend, previous):
                visible[identifier] = previous
                return  # never add a second visible notification on failure
        if body is None or self._stale(identifier, generation):
            return
        native_id = await self._send(backend, body, identifier, high)
        if native_id is None:
            return
        if self._stale(identifier, generation):
            if not await self._clear(backend, native_id):
                visible[identifier] = native_id
        else:
            visible[identifier] = native_id

    def _stale(self, identifier, generation) -> bool:
        with self._lock:
            return self._closed or self._versions[identifier] != generation

    async def _send(self, backend, body, identifier, high):
        dispatched = []
        try:
            native_id = await asyncio.wait_for(
                backend.send(
                    title="SaySo",
                    message=body,
                    urgency=Urgency.Critical if high else Urgency.Normal,
                    thread=identifier,
                    on_dispatched=lambda: dispatched.append(True),
                ),
                TIMEOUT,
            )
            if dispatched:
                return native_id
            logger.warning("Desktop notification failed (BackendUnavailable)")
        except Exception as error:
            self._failed(error)
        return None

    async def _clear(self, backend, native_id):
        try:
            await asyncio.wait_for(backend.clear(native_id), TIMEOUT)
            return True
        except Exception as error:
            self._failed(error)
            return False

    @staticmethod
    def _failed(error):
        logger.warning("Desktop notification failed (%s)", type(error).__name__)

    def close(self, *, final_warning=None, timeout=0.1) -> None:
        with self._lock:
            if not self._closed:
                self._closed = True
                if final_warning:
                    self._final = "Cleanup was interrupted. Check your text field."
                self._pending.clear()
                self._signal()
        self._thread.join(timeout=timeout)
