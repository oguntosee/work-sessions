"""TEMPLATE. Stops the locally running backend: at the end of every test run, and for restart / crash tests.
Usage: python stop_backend.py [--force]

Default: graceful stop = console Ctrl+C (like pressing Ctrl+C in its terminal), so the framework runs its
shutdown and background workers get their stop signal. --force: hard kill (simulates a crash).
Prints the PID and which method was used. Windows version (tasklist / taskkill / console Ctrl+C);
on Linux or macOS use SIGINT for graceful and SIGKILL for --force.
"""
import ctypes
import subprocess
import sys
import time

# ── Project settings: fill this in ──
PROCESS_NAME = "<backend-process>.exe"   # the image name tasklist shows for the running backend
# ──


def pids():
    out = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {PROCESS_NAME}", "/FO", "CSV", "/NH"],
                         capture_output=True, text=True).stdout
    return [int(line.split(",")[1].strip('"')) for line in out.splitlines() if line.startswith(f'"{PROCESS_NAME}')]


def alive(pid):
    return pid in pids()


def graceful(pid):
    k = ctypes.windll.kernel32
    k.FreeConsole()
    if not k.AttachConsole(pid):
        return False
    k.SetConsoleCtrlHandler(None, True)  # do not stop this script itself
    ok = k.GenerateConsoleCtrlEvent(0, 0)  # CTRL_C_EVENT to the attached console
    k.FreeConsole()
    return bool(ok)


if __name__ == "__main__":
    force = "--force" in sys.argv
    found = pids()
    if not found:
        print("no backend process")
        sys.exit(1)
    pid = found[0]
    method = "force"
    if not force and graceful(pid):
        method = "ctrl-c"
        for _ in range(60):
            if not alive(pid):
                break
            time.sleep(0.5)
    if alive(pid):
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
        method = method + "+force" if method == "ctrl-c" else "force"
    print(f"pid={pid} method={method} stopped={not alive(pid)}")
