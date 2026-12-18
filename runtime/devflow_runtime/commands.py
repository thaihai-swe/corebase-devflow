"""Bounded subprocess output and timeout handling."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class CommandCapture:
    stdout: bytes
    stderr: bytes
    exit_code: int | None
    interruption: str | None


def bounded_command(command, cwd, *, timeout: int, maximum: int, merge: bool = False, env=None) -> CommandCapture:
    """Run an argv command with a shared byte budget for stdout and stderr."""
    import signal
    import subprocess
    import threading
    import time

    deadline = time.monotonic() + timeout
    proc = subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT if merge else subprocess.PIPE,
                            shell=False, start_new_session=os.name != 'nt', bufsize=0)
    stdout, stderr = bytearray(), bytearray()
    guard = threading.Lock()
    interrupted = threading.Event()
    activity = threading.Event()
    reason = None

    def drain(stream, output):
        nonlocal reason
        try:
            with stream:
                while chunk := stream.read(65536):
                    with guard:
                        if interrupted.is_set():
                            return
                        remaining = maximum - len(stdout) - len(stderr)
                        output.extend(chunk[:remaining])
                        if len(chunk) > remaining:
                            reason = 'OUTPUT_LIMIT'
                            interrupted.set()
                            return
        except OSError:
            with guard:
                if not interrupted.is_set():
                    reason = 'OUTPUT_ERROR'
                    interrupted.set()
        finally:
            activity.set()

    def stop():
        try:
            if os.name == 'nt':
                proc.kill()
            else:
                os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    readers = [threading.Thread(target=drain, args=(stream, output), daemon=True)
               for stream, output in ((proc.stdout, stdout), (proc.stderr, stderr)) if stream is not None]
    try:
        for reader in readers:
            reader.start()
        while not interrupted.is_set():
            if proc.poll() is not None and all(not reader.is_alive() for reader in readers):
                break
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                with guard:
                    if not interrupted.is_set():
                        reason = 'TIMEOUT'
                        interrupted.set()
                break
            activity.wait(min(0.01, remaining))
            activity.clear()
    finally:
        if interrupted.is_set() or proc.poll() is None:
            stop()
        proc.wait(timeout=5)
    with guard:
        return CommandCapture(bytes(stdout), bytes(stderr), proc.returncode if not reason else None, reason)
