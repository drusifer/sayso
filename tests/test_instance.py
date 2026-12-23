"""Thin real Qt socket integration, confined to short private temporary paths."""

# ruff: noqa: S101
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest
from PySide6.QtCore import QCoreApplication, QEvent, QProcess
from PySide6.QtGui import QGuiApplication
from PySide6.QtNetwork import QLocalServer, QLocalSocket

from sayso.command_protocol import Command, encode_command
from sayso.system.instance import CommandServer, endpoint_name, send_command


@pytest.fixture(autouse=True)
def close_servers(monkeypatch):
    """Release locks even when an assertion fails before its normal cleanup."""
    created = []
    original = CommandServer.__init__

    def initialize(server, **kwargs):
        original(server, **kwargs)
        created.append(server)

    monkeypatch.setattr(CommandServer, "__init__", initialize)
    yield
    for server in created:
        server.close()


@pytest.fixture
def qt_app():
    app = QGuiApplication.instance() or QGuiApplication([])
    yield app
    # A test must finish Qt-owned socket/timer destruction before later UI tests.
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)


@pytest.fixture
def directory():
    with tempfile.TemporaryDirectory(prefix="sayso-ipc-") as name:
        yield Path(name)


def test_absent_owner_does_not_bypass_token_validation(directory):
    with pytest.raises(ValueError, match="token"):
        send_command(Command("show", "x" * 2048), directory=directory)


def pump(app, predicate, seconds=1):
    until = time.monotonic() + seconds
    while not predicate() and time.monotonic() < until:
        app.processEvents()
        time.sleep(0.001)
    assert predicate()


def test_one_owner_roundtrip_token_and_bounded_reply(qt_app, directory):
    received = []
    server = CommandServer(directory=directory)
    assert server.acquire()
    server.serve(lambda command: received.append(command) is None)
    other = CommandServer(directory=directory)
    assert not other.acquire()
    command = Command("show", "opaque activation token")
    code = (
        "import sys\n"
        "from sayso.command_protocol import Command\n"
        "from sayso.system.instance import send_command\n"
        "command = Command('show', 'opaque activation token')\n"
        "print(send_command(command, directory=sys.argv[1]))\n"
    )
    client = subprocess.Popen(
        [sys.executable, "-c", code, str(directory)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        pump(qt_app, lambda: client.poll() is not None, seconds=2)
        output, errors = client.communicate(timeout=1)
        assert client.returncode == 0, errors
        assert output.strip() == "True"
    finally:
        if client.poll() is None:
            client.kill()
            client.wait()
    assert received == [command]
    if os.name == "posix":
        assert server.endpoint.stat().st_mode & 0o077 == 0
    other.close()
    server.close()
    assert not server.endpoint.exists()


@pytest.mark.skipif(os.name != "posix", reason="Unix socket files")
@pytest.mark.parametrize("kind", ["socket-symlink", "lock-symlink", "regular-endpoint"])
def test_planted_resources_are_refused_without_unlink(qt_app, directory, kind):
    target = directory / "keep"
    target.write_text("never change")
    path = directory / ("lock" if kind == "lock-symlink" else "ipc")
    if "symlink" in kind:
        path.symlink_to(target)
    else:
        path.write_text("not a socket")
    server = CommandServer(directory=directory)
    with pytest.raises(ValueError, match="SaySo"):
        server.acquire()
    server.close()
    assert target.read_text() == "never change"
    assert (
        path.is_symlink() if "symlink" in kind else path.read_text() == "not a socket"
    )


@pytest.mark.skipif(os.name != "posix", reason="Unix stale socket inode recovery")
def test_lock_holder_removes_only_a_dead_socket(qt_app, directory):
    endpoint = directory / "ipc"
    native = socket.socket(socket.AF_UNIX)
    native.bind(str(endpoint))
    native.close()
    endpoint.chmod(0o600)
    server = CommandServer(directory=directory)
    assert server.acquire()
    server.serve(lambda _command: True)
    server.close()
    assert not endpoint.exists()


@pytest.mark.skipif(os.name != "posix", reason="Unix live socket inode preservation")
def test_live_uncooperative_endpoint_is_never_removed(qt_app, directory):
    endpoint = directory / "ipc"
    native = socket.socket(socket.AF_UNIX)
    native.bind(str(endpoint))
    endpoint.chmod(0o600)
    native.listen()
    server = CommandServer(directory=directory)
    try:
        with pytest.raises(RuntimeError, match="owner"):
            server.acquire()
        assert endpoint.exists()
    finally:
        server.close()
        native.close()


def test_partial_and_repeated_frames_never_dispatch_and_idle_clients_expire(
    qt_app, directory
):
    received = []
    server = CommandServer(directory=directory, read_timeout_ms=20)
    assert server.acquire()
    server.serve(lambda command: received.append(command) is None)
    client = QLocalSocket()
    client.connectToServer(endpoint_name(server.endpoint))
    assert client.waitForConnected(100)
    client.write(encode_command(Command("toggle")) * 2)
    client.flush()
    pump(qt_app, lambda: client.bytesAvailable() > 0)
    assert bytes(client.readAll()) == b"refused\n"
    assert received == []
    idle = QLocalSocket()
    idle.connectToServer(endpoint_name(server.endpoint))
    assert idle.waitForConnected(100)
    pump(qt_app, lambda: idle.state() == QLocalSocket.LocalSocketState.UnconnectedState)
    assert not server.clients
    server.close()


def test_client_never_waits_forever_for_a_hung_server(qt_app, directory):
    endpoint = directory / "ipc"
    native = QLocalServer()
    native.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)  # as shipped
    assert native.listen(endpoint_name(endpoint))
    try:
        with pytest.raises(TimeoutError):
            send_command(Command("show"), directory=directory, timeout_ms=30)
    finally:
        native.close()


def test_no_more_than_eight_connections_are_retained(qt_app, directory):
    server = CommandServer(directory=directory)
    assert server.acquire()
    server.serve(lambda _command: True)
    clients = []
    try:
        for _ in range(12):
            client = QLocalSocket()
            client.connectToServer(endpoint_name(server.endpoint))
            client.waitForConnected(20)
            clients.append(client)
            qt_app.processEvents()
        assert len(server.clients) == 8
    finally:
        for client in clients:
            client.abort()
        server.close()


def test_dead_process_lock_is_recovered_without_force_removing_live_lock(
    qt_app, directory
):
    code = (
        "import os,sys\nfrom PySide6.QtCore import QLockFile\n"
        "lock=QLockFile(sys.argv[1]);lock.setStaleLockTime(0)\n"
        "assert lock.tryLock(0)\nos._exit(0)\n"
    )
    child = subprocess.run(
        [sys.executable, "-c", code, str(directory / "lock")],
        capture_output=True,
        check=False,
        timeout=2,
    )
    assert child.returncode == 0, child.stderr
    assert (directory / "lock").exists()
    server = CommandServer(directory=directory)
    assert server.acquire()
    server.close()


def test_partial_frame_expires_without_dispatch(qt_app, directory):
    received = []
    server = CommandServer(directory=directory, read_timeout_ms=20)
    assert server.acquire()
    server.serve(lambda command: received.append(command) is None)
    client = QLocalSocket()
    try:
        client.connectToServer(endpoint_name(server.endpoint))
        assert client.waitForConnected(100)
        client.write(b'{"v":1,"verb":"toggle"')
        client.flush()
        pump(
            qt_app,
            lambda: client.state() == QLocalSocket.LocalSocketState.UnconnectedState,
        )
        assert not received
        assert not server.clients
    finally:
        client.abort()
        server.close()


def test_handler_failure_refuses_without_logging_token_or_diagnostics(
    qt_app, directory, caplog
):
    def fail(_command):
        raise RuntimeError("PRIVATE-WORDS API-KEY")

    server = CommandServer(directory=directory)
    assert server.acquire()
    server.serve(fail)
    client = QLocalSocket()
    try:
        client.connectToServer(endpoint_name(server.endpoint))
        assert client.waitForConnected(100)
        client.write(encode_command(Command("show", "SECRET-ACTIVATION-TOKEN")))
        client.flush()
        pump(qt_app, lambda: client.bytesAvailable() > 0)
        assert bytes(client.readAll()) == b"refused\n"
    finally:
        client.abort()
        server.close()
    assert "PRIVATE-WORDS" not in caplog.text
    assert "API-KEY" not in caplog.text
    assert "SECRET-ACTIVATION-TOKEN" not in caplog.text


@pytest.mark.parametrize("reply", [b"ok\nextra", b"x" * 64, b"refused\nok\n"])
def test_client_rejects_malformed_or_oversized_reply(qt_app, directory, reply):
    endpoint = directory / "ipc"
    # Qt's blocking client wait can hold the GIL. A separate responder process
    # exercises real socket bytes without starving a Python server thread.
    code = (
        "import sys\n"
        "from PySide6.QtCore import QCoreApplication,QTimer\n"
        "from PySide6.QtNetwork import QLocalServer\n"
        "app=QCoreApplication([]); server=QLocalServer(); clients=[]\n"
        "server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)\n"
        "def accept():\n"
        "    client=server.nextPendingConnection(); clients.append(client)\n"
        "    def respond():\n"
        "        client.readAll(); client.write(bytes.fromhex(sys.argv[2]))\n"
        "        client.flush(); client.disconnectFromServer()\n"
        "        QTimer.singleShot(50,app.quit)\n"
        "    client.readyRead.connect(respond)\n"
        "server.newConnection.connect(accept)\n"
        "assert server.listen(sys.argv[1]); print('ready',flush=True)\n"
        "QTimer.singleShot(2000,app.quit); app.exec()\n"
    )
    responder = QProcess()
    responder.start(sys.executable, ["-c", code, endpoint_name(endpoint), reply.hex()])
    try:
        assert responder.waitForReadyRead(2000)
        with pytest.raises(RuntimeError, match="response"):
            send_command(Command("show"), directory=directory)
        assert responder.waitForFinished(2000)
        assert responder.exitCode() == 0, bytes(responder.readAllStandardError())
    finally:
        if responder.state() != QProcess.ProcessState.NotRunning:
            responder.kill()
            responder.waitForFinished(1000)
