"""Run a TUI script in a pseudo-terminal, send keys, report exit code and stderr tail."""
import os, pty, select, sys, time

def run(argv, keys=b"q", delay=3.0, timeout=20.0):
    pid, fd = pty.fork()
    if pid == 0:
        os.environ.update(TERM="xterm-256color", COLUMNS="80", LINES="24")
        os.execvp(argv[0], argv)
    out, sent, start = b"", False, time.time()
    while time.time() - start < timeout:
        r, _, _ = select.select([fd], [], [], 0.1)
        if r:
            try:
                data = os.read(fd, 65536)
            except OSError:
                _, status = os.waitpid(pid, 0)
                return os.waitstatus_to_exitcode(status), out
            if not data:
                _, status = os.waitpid(pid, 0)
                return os.waitstatus_to_exitcode(status), out
            out += data
        if not sent and time.time() - start > delay:
            os.write(fd, keys); sent = True
        done, status = os.waitpid(pid, os.WNOHANG)
        if done:
            return os.waitstatus_to_exitcode(status), out
    try:
        done, status = os.waitpid(pid, os.WNOHANG)
        if done:
            return os.waitstatus_to_exitcode(status), out
        os.kill(pid, 9)
        os.waitpid(pid, 0)
    except ChildProcessError:
        pass
    return "TIMEOUT", out

if __name__ == "__main__":
    code, out = run(sys.argv[1:])
    print("exit:", code, "| bytes:", len(out), "| rendered 'spike':", b"spike" in out)
    print(out[-400:].decode(errors="replace").replace("\x1b", "<ESC>")[-400:])
