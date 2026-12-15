"""Single-owner Qt local command channel with private bounded connections."""

import hashlib
import os
import time
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QLockFile, QTimer
from PySide6.QtNetwork import QLocalServer, QLocalSocket

from sayso.command_protocol import MAX_FRAME, decode_command, encode_command
from sayso.system.paths import owned_file, private_directory, runtime_dir

MAX_CONNECTIONS = 8
READ_TIMEOUT_MS = 500
RESPONSE_LIMIT = 16


@dataclass
class _Client:
    buffer: bytearray
    timer: QTimer
    done: bool = False


def _directory(directory, *, create=False) -> Path:
    path = runtime_dir(create=create) if directory is None else Path(directory)
    if not path.is_absolute() or path.resolve() != path:
        raise ValueError("Unsafe SaySo runtime directory.")
    if path.exists():
        private_directory(path)
    elif create:
        raise ValueError("SaySo runtime directory is missing.")
    return path


def endpoint_name(endpoint: Path) -> str:
    """What Qt listens on: the socket path, or on Windows a flat pipe name."""
    if os.name == "posix":
        return str(endpoint)
    # Pipe names live in one flat namespace and cannot hold a backslash.
    return "sayso-" + hashlib.sha256(str(endpoint).encode()).hexdigest()[:24]


def _endpoint_exists(endpoint: Path) -> bool:
    """A socket file is checked on disk; a Windows pipe has no file to check."""
    return owned_file(endpoint, socket=True) if os.name == "posix" else True


def _connect(endpoint, timeout_ms):
    socket = QLocalSocket()
    socket.setReadBufferSize(RESPONSE_LIMIT + 1)
    socket.connectToServer(endpoint_name(Path(endpoint)))
    if socket.waitForConnected(timeout_ms):
        return socket
    error = socket.error()
    socket.abort()
    if error in (
        QLocalSocket.LocalSocketError.ServerNotFoundError,
        QLocalSocket.LocalSocketError.ConnectionRefusedError,
    ):
        return None
    raise TimeoutError("SaySo command channel is unavailable.")


def owner_present(*, directory=None, timeout_ms=100) -> bool:
    """Read-only setup check; never acquire, remove or repair an instance lock.

    An existing lock may cover startup before the socket listens, so even a
    possibly stale lock refuses setup. Only normal app ownership may repair it.
    """
    path = _directory(directory)
    locked = owned_file(path / "lock")
    endpoint = path / "ipc"
    listening = _endpoint_exists(endpoint)
    if locked:
        return True
    if not listening:
        return False
    socket = _connect(endpoint, timeout_ms)
    if socket is None:
        return False
    socket.abort()  # no frame, activation token, command or response is sent
    return True


class CommandServer:
    """A lock holder alone owns/removes its endpoint; no takeover or shutdown."""

    def __init__(self, *, directory=None, read_timeout_ms=READ_TIMEOUT_MS) -> None:
        self.directory = _directory(directory, create=True)
        self.endpoint = self.directory / "ipc"
        self._lock_path = self.directory / "lock"
        self._lock = QLockFile(str(self._lock_path))
        self._lock.setStaleLockTime(0)
        self._server = QLocalServer()
        self._server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
        self._server.setMaxPendingConnections(MAX_CONNECTIONS)
        self._server.newConnection.connect(self._accept)
        self._held = self._listening = False
        self._read_timeout = read_timeout_ms
        self._handler = None
        self.clients = {}

    def acquire(self) -> bool:
        owned_file(self._lock_path)
        _endpoint_exists(self.endpoint)
        if not self._lock.tryLock(0):
            return False
        self._held = True
        try:
            self._lock_path.chmod(0o600)
            if _endpoint_exists(self.endpoint):
                live = _connect(self.endpoint, 100)
                if live is not None:
                    live.abort()
                    raise RuntimeError("Another owner is using the SaySo endpoint.")
                # A Windows pipe goes away with its owner: nothing stale to remove.
                # Revalidate immediately before cleanup; never remove a planted
                # regular file/symlink or a live owner's endpoint.
                if os.name == "posix":
                    owned_file(self.endpoint, socket=True)
                    if not QLocalServer.removeServer(str(self.endpoint)):
                        raise RuntimeError("SaySo stale endpoint could not be removed.")
            return True
        except Exception:
            self.close()
            raise

    def serve(self, handler) -> None:
        if not self._held:
            raise RuntimeError("SaySo instance lock is not held.")
        self._handler = handler
        if not self._server.listen(endpoint_name(self.endpoint)):
            raise RuntimeError("SaySo command channel could not start.")
        self._listening = True
        if os.name == "posix":
            self.endpoint.chmod(0o600)

    def _accept(self) -> None:
        while self._server.hasPendingConnections():
            socket = self._server.nextPendingConnection()
            if len(self.clients) >= MAX_CONNECTIONS:
                socket.abort()
                socket.deleteLater()
                continue
            socket.setReadBufferSize(MAX_FRAME + 1)
            timer = QTimer(socket)
            timer.setSingleShot(True)
            timer.timeout.connect(lambda current=socket: self._drop(current))
            socket.readyRead.connect(lambda current=socket: self._read(current))
            socket.disconnected.connect(lambda current=socket: self._drop(current))
            self.clients[socket] = _Client(bytearray(), timer)
            timer.start(self._read_timeout)
            if socket.bytesAvailable():
                self._read(socket)

    def _read(self, socket) -> None:
        state = self.clients.get(socket)
        if state is None or state.done:
            return
        buffer = state.buffer
        buffer.extend(bytes(socket.read(MAX_FRAME + 1 - len(buffer))))
        if len(buffer) > MAX_FRAME:
            self._reply(socket, False)
        elif b"\n" in buffer:
            try:
                command = decode_command(bytes(buffer))
                accepted = self._handler(command) is True
            except Exception:
                accepted = False  # neither request/token nor diagnostics are logged
            self._reply(socket, accepted)

    def _reply(self, socket, accepted: bool) -> None:
        state = self.clients.get(socket)
        if state is None:
            return
        state.done = True
        state.timer.start(self._read_timeout)  # bounded response drain too
        socket.write(b"ok\n" if accepted else b"refused\n")
        socket.flush()
        socket.disconnectFromServer()
        if socket.state() == QLocalSocket.LocalSocketState.UnconnectedState:
            self._drop(socket)

    def _drop(self, socket) -> None:
        state = self.clients.pop(socket, None)
        if state is not None:
            state.timer.stop()
            # Release callbacks capturing the parent socket before Qt destroys
            # its child timer during deferred deletion (PySide ownership cycle).
            state.timer.timeout.disconnect()
            socket.readyRead.disconnect()
            socket.disconnected.disconnect()
            socket.abort()
            socket.deleteLater()

    def close(self) -> None:
        for socket in list(self.clients):
            self._drop(socket)
        if self._listening:
            self._server.close()
            self._listening = False
        if self._held:
            self._lock.unlock()
            self._held = False


def send_command(command, *, directory=None, timeout_ms=1000) -> bool | None:
    """True=accepted, False=refused, None=no owner. Never report mic success."""
    frame = encode_command(command)
    path = _directory(directory)
    endpoint = path / "ipc"
    if not _endpoint_exists(endpoint):
        return None
    owned_file(path / "lock")
    deadline = time.monotonic() + timeout_ms / 1000

    socket = _connect(endpoint, _remaining(deadline))
    if socket is None:
        return None
    try:
        if socket.write(frame) != len(frame):
            raise RuntimeError("SaySo command write failed.")
        if socket.bytesToWrite() and not socket.waitForBytesWritten(
            _remaining(deadline)
        ):
            raise TimeoutError("SaySo command write timed out.")
        return _read_reply(socket, deadline)
    finally:
        socket.abort()


def _remaining(deadline) -> int:
    return max(1, int((deadline - time.monotonic()) * 1000))


def _read_reply(socket, deadline) -> bool:
    response = bytearray()
    while time.monotonic() < deadline:
        if not socket.bytesAvailable() and not socket.waitForReadyRead(
            _remaining(deadline)
        ):
            break
        response.extend(bytes(socket.read(RESPONSE_LIMIT + 1 - len(response))))
        if len(response) > RESPONSE_LIMIT or b"\n" in response:
            if response not in (b"ok\n", b"refused\n"):
                raise RuntimeError("Invalid SaySo command response.")
            return response == b"ok\n"
    raise TimeoutError("SaySo command response timed out.")
