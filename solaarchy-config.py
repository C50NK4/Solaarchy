#!/usr/bin/env python3
"""Solaarchy: run `solaar config ARGS...`, without hanging on a stale Solaar app.

Usage: solaarchy-config.py DEVICE SETTING [VALUE...]

`solaar config` writes the setting to the device, prints "Setting <setting> of
<device> to <value>", and then, while the Solaar app runs, hands the same
change to the app and waits for it to finish. An app that has gone stale (seen
after a receiver was replugged and devices re-paired under it) never answers,
so the command hangs although the device already has the new value; the bar
gave up after 15 s and said the switch failed.

So the "Setting" line is watched for. Solaar raises right after printing it
when the write failed, so once it is out and the command is still running
GRACE_S later, the write is done and only the hand-off is waiting: Solaar is
stopped, UNCONFIRMED goes to stderr, and the exit code is 0, so a chain of
these (LED Effects' `a && b`) carries on.

Otherwise Solaar's own exit code, output and errors come through unchanged;
127 when solaar isn't installed. No shell: the arguments reach Solaar as given.
"""

import os
import selectors
import subprocess
import sys
import time

# A Solaar app that answers takes well under a second for the hand-off.
GRACE_S = 3.0
UNCONFIRMED = "solaarchy-config: the Solaar app didn't confirm the change"


def _stop(proc):
    proc.terminate()
    try:
        proc.wait(timeout=1)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def run(args, solaar=("solaar",), grace=GRACE_S, out=None, err=None):
    out = out or (lambda text: None)
    err = err or (lambda text: None)
    # Unbuffered, so the "Setting" line arrives when Solaar prints it, not
    # when it exits.
    env = dict(os.environ, PYTHONUNBUFFERED="1")
    try:
        proc = subprocess.Popen([*solaar, "config", *args], stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    except OSError as e:
        err(f"solaarchy-config: cannot run solaar: {e}\n")
        return 127

    selector = selectors.DefaultSelector()
    selector.register(proc.stdout, selectors.EVENT_READ, out)
    selector.register(proc.stderr, selectors.EVENT_READ, err)
    pending = b""
    written_at = None
    while selector.get_map():
        timeout = None if written_at is None else max(0.0, written_at + grace - time.monotonic())
        events = selector.select(timeout)
        if not events and written_at is not None:
            _stop(proc)
            err(f"{UNCONFIRMED}; the device has it. Restarting Solaar fixes this.\n")
            return 0
        for key, _ in events:
            data = os.read(key.fileobj.fileno(), 4096)
            if not data:
                selector.unregister(key.fileobj)
                continue
            key.data(data.decode(errors="replace"))
            if key.fileobj is proc.stdout and written_at is None:
                pending += data
                if any(line.startswith(b"Setting ") for line in pending.split(b"\n")):
                    written_at = time.monotonic()
    return proc.wait()


def main(argv):
    if len(argv) < 3:
        sys.stderr.write(__doc__.split("\n\n")[1] + "\n")
        return 2

    def write(stream):
        def emit(text):
            stream.write(text)
            stream.flush()
        return emit

    return run(argv[1:], out=write(sys.stdout), err=write(sys.stderr))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
