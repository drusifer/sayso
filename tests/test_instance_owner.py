"""Setup's read-only owner check uses private fixture resources only."""

# ruff: noqa: S101
import os
import socket

import pytest
from PySide6.QtGui import QGuiApplication
from PySide6.QtNetwork import QLocalServer

from sayso.system.instance import endpoint_name, owner_present


@pytest.mark.skipif(os.name != "nt", reason="Windows named pipe owner probe")
def test_named_pipe_probe_sends_no_command_and_preserves_listener(tmp_path):
    app = QGuiApplication.instance() or QGuiApplication([])
    listener = QLocalServer()
    assert listener.listen(endpoint_name(tmp_path / "ipc"))
    try:
        assert owner_present(directory=tmp_path)
        app.processEvents()
        listener.waitForNewConnection(100)
        client = listener.nextPendingConnection()
        assert client is not None
        assert bytes(client.readAll()) == b""
        assert listener.isListening()
        client.abort()
    finally:
        listener.close()


def test_absent_owner_does_not_create_runtime_resources(tmp_path):
    directory = tmp_path / "absent"
    assert not owner_present(directory=directory)
    assert not directory.exists()


def test_existing_lock_is_conservatively_preserved_without_takeover(tmp_path):
    lock = tmp_path / "lock"
    lock.write_text("possibly stale lock")
    before = lock.stat()
    assert owner_present(directory=tmp_path)
    assert lock.read_text() == "possibly stale lock"
    assert lock.stat().st_mtime_ns == before.st_mtime_ns


@pytest.mark.skipif(os.name != "posix", reason="Unix socket inode preservation")
def test_endpoint_probe_sends_nothing_and_never_unlinks_live_or_stale_socket(tmp_path):
    app = QGuiApplication.instance() or QGuiApplication([])
    endpoint = tmp_path / "ipc"
    with socket.socket(socket.AF_UNIX) as listener:
        listener.bind(str(endpoint))
        endpoint.chmod(0o600)
        listener.listen()
        listener.settimeout(1)
        assert owner_present(directory=tmp_path)
        client, _ = listener.accept()
        with client:
            client.settimeout(1)
            assert client.recv(1) == b""
        assert endpoint.exists()
    assert not owner_present(directory=tmp_path)
    assert endpoint.exists()
    assert app is not None


def test_planted_resource_is_refused_without_modifying_target(tmp_path):
    target = tmp_path / "keep"
    target.write_text("private target")
    (tmp_path / "lock").symlink_to(target)
    with pytest.raises(ValueError, match="Unsafe"):
        owner_present(directory=tmp_path)
    assert target.read_text() == "private target"
    assert (tmp_path / "lock").is_symlink()
