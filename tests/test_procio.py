"""Real synthetic children verify bounded cross-platform pipe behavior."""

# ruff: noqa: S101
import subprocess
import sys
import threading
import time

import pytest

from sayso.system import procio
from sayso.system.procio import (
    ProcessClosedError,
    ProcessOverflowError,
    ProcessPipes,
    ProcessTimeoutError,
)


def child(code):
    return procio.spawn(
        [sys.executable, "-u", "-c", code],
        popen=subprocess.Popen,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )


def test_stderr_flood_and_no_newline_stdout_do_not_deadlock():
    process = child(
        "import sys;sys.stderr.write('x'*200000);sys.stderr.flush();"
        "body=sys.stdin.buffer.read();sys.stdout.buffer.write(body.upper())"
    )
    pipes = ProcessPipes(process, 300000)
    try:
        assert pipes.communicate(b"hello", time.monotonic() + 2) == b"HELLO"
        assert process.returncode == 0
    finally:
        pipes.close()


def test_blocked_stdin_times_out_and_close_unblocks_workers():
    process = child("import time;time.sleep(10)")
    pipes = ProcessPipes(process, 2000000)
    try:
        with pytest.raises(ProcessTimeoutError):
            pipes.write(b"x" * 1000000, time.monotonic() + 0.05)
    finally:
        pipes.close()
    assert process.poll() is not None
    assert all(not thread.is_alive() for thread in pipes.threads)


def test_stdout_flood_is_rejected_by_byte_limit_without_returning_body():
    process = child(
        "import sys;sys.stdout.buffer.write(b'secret'*100000);sys.stdout.flush()"
    )
    pipes = ProcessPipes(process, 1000)
    try:
        with pytest.raises(ProcessOverflowError) as error:
            pipes.communicate(b"", time.monotonic() + 1)
        assert "secret" not in str(error.value)
    finally:
        pipes.close()


def test_line_protocol_preserves_buffered_lines_but_refuses_unterminated_tail():
    process = child(
        "import sys;sys.stdout.buffer.write(b'one\\ntwo\\ntail');sys.stdout.flush()"
    )
    pipes = ProcessPipes(process, 1000)
    deadline = time.monotonic() + 1
    try:
        assert pipes.readline(deadline) == b"one"
        assert pipes.readline(deadline) == b"two"
        with pytest.raises(ProcessClosedError):
            pipes.readline(deadline)
    finally:
        pipes.close()


def test_descendant_holding_pipe_is_killed_and_parent_reaped_on_timeout():
    process = child(
        "import subprocess,sys;subprocess.Popen([sys.executable,'-c',"
        "'import time;time.sleep(10)']);sys.exit(0)"
    )
    pipes = ProcessPipes(process, 1000)
    try:
        with pytest.raises(ProcessTimeoutError):
            pipes.communicate(b"", time.monotonic() + 0.1)
    finally:
        pipes.close()
    assert process.poll() is not None
    assert all(not thread.is_alive() for thread in pipes.threads)


def test_close_wakes_reader_waiting_with_long_deadline():
    process = child("import time;time.sleep(10)")
    pipes = ProcessPipes(process, 1000)
    ended = threading.Event()

    def read():
        with pytest.raises(ProcessClosedError):
            pipes.readline(time.monotonic() + 10)
        ended.set()

    reader = threading.Thread(target=read)
    reader.start()
    pipes.close()
    assert ended.wait(0.5)
    reader.join(0.5)
