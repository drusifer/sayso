"""Contain provider children before they run; close only their owned job tree."""

import ctypes
import subprocess  # nosec B404 - fixed argv, suspended child under an owned job
import threading
from ctypes import (
    POINTER,
    byref,
    c_int32,
    c_int64,
    c_size_t,
    c_uint32,
    c_uint64,
    c_void_p,
    sizeof,
)

DWORD, HANDLE = c_uint32, c_void_p
SUSPENDED, NO_WINDOW, KILL_ON_CLOSE = 4, 0x08000000, 0x2000


class Limits(ctypes.Structure):
    _fields_ = [
        ("process_time", c_int64),
        ("job_time", c_int64),
        ("flags", DWORD),
        ("minimum", c_size_t),
        ("maximum", c_size_t),
        ("active", DWORD),
        ("affinity", c_size_t),
        ("priority", DWORD),
        ("scheduling", DWORD),
    ]


class ExtendedLimits(ctypes.Structure):
    _fields_ = [
        ("basic", Limits),
        ("io", c_uint64 * 6),
        ("process_memory", c_size_t),
        ("job_memory", c_size_t),
        ("peak_process", c_size_t),
        ("peak_job", c_size_t),
    ]


class ThreadEntry(ctypes.Structure):
    _fields_ = [
        ("size", DWORD),
        ("usage", DWORD),
        ("thread", DWORD),
        ("process", DWORD),
        ("base", c_int32),
        ("delta", c_int32),
        ("flags", DWORD),
    ]


class Jobs:
    def __init__(self, kernel=None):
        self.kernel = kernel or ctypes.WinDLL("kernel32", use_last_error=True)
        declarations = {
            "CreateJobObjectW": (HANDLE, (c_void_p, c_void_p)),
            "SetInformationJobObject": (c_int32, (HANDLE, c_int32, c_void_p, DWORD)),
            "AssignProcessToJobObject": (c_int32, (HANDLE, HANDLE)),
            "CloseHandle": (c_int32, (HANDLE,)),
            "CreateToolhelp32Snapshot": (HANDLE, (DWORD, DWORD)),
            "Thread32First": (c_int32, (HANDLE, POINTER(ThreadEntry))),
            "Thread32Next": (c_int32, (HANDLE, POINTER(ThreadEntry))),
            "OpenThread": (HANDLE, (DWORD, c_int32, DWORD)),
            "ResumeThread": (DWORD, (HANDLE,)),
        }
        for name, (result, arguments) in declarations.items():
            function = getattr(self.kernel, name)
            function.restype, function.argtypes = result, arguments

    def create(self):
        handle = self.kernel.CreateJobObjectW(None, None)
        if not handle:
            raise OSError("Cannot create provider process job.")
        limits = ExtendedLimits()
        limits.basic.flags = KILL_ON_CLOSE
        if not self.kernel.SetInformationJobObject(
            handle, 9, byref(limits), sizeof(limits)
        ):
            self.close(handle)
            raise OSError("Cannot constrain provider process job.")
        return handle

    def assign(self, job, process):
        if not self.kernel.AssignProcessToJobObject(job, int(process._handle)):
            raise OSError("Cannot contain provider process.")

    def resume(self, process):
        snapshot = self.kernel.CreateToolhelp32Snapshot(4, 0)
        if snapshot in (None, c_void_p(-1).value):
            raise OSError("Cannot locate suspended provider thread.")
        try:
            entry = ThreadEntry(size=sizeof(ThreadEntry))
            found = self.kernel.Thread32First(snapshot, byref(entry))
            while found:
                if entry.process == process.pid:
                    return self._resume_thread(entry.thread)
                entry.size = sizeof(ThreadEntry)
                found = self.kernel.Thread32Next(snapshot, byref(entry))
            raise OSError("Suspended provider thread disappeared.")
        finally:
            self.close(snapshot)

    def _resume_thread(self, identifier):
        thread = self.kernel.OpenThread(2, False, identifier)
        if not thread:
            raise OSError("Cannot open suspended provider thread.")
        try:
            if self.kernel.ResumeThread(thread) != 1:
                raise OSError("Cannot resume contained provider process.")
        finally:
            self.close(thread)

    def close(self, handle):
        self.kernel.CloseHandle(handle)


class OwnedProcess:
    """Popen interface with idempotent job closure, including after parent exit."""

    def __init__(self, process, job, jobs):
        self._process, self._job, self._jobs = process, job, jobs
        self._lock = threading.Lock()

    def __getattr__(self, name):
        return getattr(self._process, name)

    def kill(self):
        with self._lock:
            if self._job is not None:
                self._jobs.close(self._job)
                self._job = None


def spawn(command, *, popen=subprocess.Popen, jobs=None, **options):
    """Suspension prevents descendants escaping before assignment to the job."""
    jobs = jobs or Jobs()
    job = jobs.create()
    process = None
    try:
        options.pop("start_new_session", None)
        options["creationflags"] = (
            options.get("creationflags", 0) | SUSPENDED | NO_WINDOW
        )
        process = popen(command, **options)
        jobs.assign(job, process)
        jobs.resume(process)
        return OwnedProcess(process, job, jobs)
    except BaseException:
        jobs.close(job)
        if process is not None:
            process.kill()
            process.wait(timeout=1)
            for pipe in (process.stdin, process.stdout, process.stderr):
                if pipe is not None:
                    pipe.close()
        raise
