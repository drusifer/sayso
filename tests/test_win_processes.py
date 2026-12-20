"""Containment happens before execution; every failed stage releases ownership."""

import ctypes
import os
import subprocess
import sys
import time
from unittest.mock import MagicMock

import pytest

from sayso.win.processes import (
    NO_WINDOW,
    SUSPENDED,
    ExtendedLimits,
    Jobs,
    Limits,
    ThreadEntry,
    spawn,
)

# pytest assertions describe test contracts.
# ruff: noqa: S101


def test_suspended_child_is_assigned_before_resume_and_job_close_is_idempotent():
    order = []
    jobs = MagicMock()
    jobs.create.return_value = 9
    jobs.assign.side_effect = lambda *_: order.append("assign")
    jobs.resume.side_effect = lambda *_: order.append("resume")
    child = MagicMock()

    def popen(command, **options):
        assert options["creationflags"] & SUSPENDED
        assert options["creationflags"] & NO_WINDOW
        assert "start_new_session" not in options
        order.append("spawn")
        return child

    owned = spawn(["provider.exe"], popen=popen, jobs=jobs, start_new_session=True)
    assert order == ["spawn", "assign", "resume"]
    owned.kill()
    owned.kill()
    jobs.close.assert_called_once_with(9)


@pytest.mark.parametrize("failure", ["spawn", "assign", "resume"])
def test_failure_never_leaves_an_unowned_suspended_process(failure):
    jobs = MagicMock()
    jobs.create.return_value = 9
    child = MagicMock()
    popen = MagicMock(return_value=child)
    if failure == "spawn":
        popen.side_effect = OSError("spawn")
    else:
        getattr(jobs, failure).side_effect = OSError(failure)
    with pytest.raises(OSError, match=failure):
        spawn(["provider.exe"], popen=popen, jobs=jobs)
    jobs.close.assert_called_once_with(9)
    if failure != "spawn":
        child.kill.assert_called_once()
        child.wait.assert_called_once_with(timeout=1)
    if failure != "resume":
        jobs.resume.assert_not_called()


def test_native_job_layout_and_kill_on_close_flag():
    if ctypes.sizeof(ctypes.c_void_p) == 8:
        assert ctypes.sizeof(Limits) == 64
        assert ctypes.sizeof(ExtendedLimits) == 144
    assert ctypes.sizeof(ThreadEntry) == 28
    kernel = MagicMock()
    kernel.CreateJobObjectW.return_value = 123

    def set_limits(handle, kind, pointer, size):
        limits = ctypes.cast(pointer, ctypes.POINTER(ExtendedLimits)).contents
        assert handle == 123
        assert kind == 9
        assert size == ctypes.sizeof(ExtendedLimits)
        assert limits.basic.flags == 0x2000
        return 1

    kernel.SetInformationJobObject.side_effect = set_limits
    jobs = Jobs(kernel)
    assert jobs.create() == 123
    kernel.AssignProcessToJobObject.return_value = 0
    with pytest.raises(OSError, match="contain"):
        jobs.assign(123, MagicMock(_handle=456))
    kernel.ResumeThread.return_value = 0xFFFFFFFF
    with pytest.raises(OSError, match="resume"):
        jobs._resume_thread(7)
    kernel.CloseHandle.assert_called_with(kernel.OpenThread.return_value)


@pytest.mark.skipif(
    os.name != "nt", reason="Windows job containment uses native kernel APIs"
)
def test_real_synthetic_parent_and_descendant_are_contained():
    from sayso.system.procio import ProcessTimeoutError, communicate_bounded

    # Only Python sleepers: no provider, network, UI, microphone or input.
    code = (
        "import subprocess,sys,time; "
        "subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)']); "
        "print('ready',flush=True); time.sleep(30)"
    )
    process = spawn(
        [sys.executable, "-c", code],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    started = time.monotonic()
    try:
        with pytest.raises(ProcessTimeoutError):
            communicate_bounded(process, b"", started + 0.5, 1024)
        assert process.poll() is not None
        assert time.monotonic() - started < 3
    finally:
        process.kill()
        process.wait(timeout=1)
        for stream in (process.stdin, process.stdout, process.stderr):
            stream.close()
