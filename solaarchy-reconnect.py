#!/usr/bin/env python3
"""Solaarchy: reconnect a Logitech Bluetooth device the kernel got without its ids.

Usage: solaarchy-reconnect.py AA:BB:CC:DD:EE:FF

On the first connection after pairing, BlueZ can hand a device to the kernel
before it has read the device's ids, and Solaar can't see it (see
solaarchy_common.py). BlueZ has the ids by then, so connecting again fixes it.

Only the device can bring the link back: once dropped, a Logitech mouse stays
quiet until it is moved or clicked, and a Connect from this side only times
out. BlueZ reconnects it by itself as soon as it speaks up. So this drops the
link, prints "waiting" (the panel asks the user to move or click the device),
and waits for the device to come back with its ids.

Only a device BlueZ has paired, knows as Logitech and has connected is
touched: the address is looked up in BlueZ, which gives the object to call, so
nothing given on the command line reaches the bus unchecked. Standard library
and busctl only. Exit 0 when the device is back with its ids; otherwise 1,
with the reason on stderr.
"""

import json
import subprocess
import sys
import time

import solaarchy_common as common

# How long the link gets to drop, then how long the user gets to move or click
# the device, then how long its input device gets to appear.
DROP_WAIT_S = 5.0
USER_WAIT_S = 60.0
NODE_WAIT_S = 8.0
POLL_S = 0.25


class BusError(Exception):
    pass


class Bus:
    """BlueZ over the system bus, through busctl, and the kernel's HID nodes."""

    def _busctl(self, *args, timeout=10):
        try:
            done = subprocess.run(
                ["busctl", "--system", "--json=short", f"--timeout={timeout}", *args],
                capture_output=True, text=True, timeout=timeout + 5)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise BusError(str(e))
        if done.returncode != 0:
            raise BusError((done.stderr or done.stdout).strip() or f"busctl exited {done.returncode}")
        return done.stdout

    def managed_objects(self):
        out = self._busctl("call", "org.bluez", "/", "org.freedesktop.DBus.ObjectManager", "GetManagedObjects")
        try:
            return json.loads(out)["data"][0]
        except (ValueError, KeyError, IndexError, TypeError):
            raise BusError("BlueZ sent something unexpected")

    def call(self, path, interface, name):
        self._busctl("call", "org.bluez", path, interface, name)

    def connected(self, path):
        out = self._busctl("get-property", "org.bluez", path, "org.bluez.Device1", "Connected")
        try:
            return json.loads(out)["data"] is True
        except (ValueError, KeyError, TypeError):
            return False

    def nodes(self):
        return common.bluetooth_hid_nodes()


def _wait(check, seconds, sleep):
    """Poll check() until it is true or the time is up; whether it came true."""
    waited = 0.0
    while True:
        try:
            if check():
                return True
        except BusError:
            pass
        if waited >= seconds:
            return False
        sleep(POLL_S)
        waited += POLL_S


def reconnect(address, bus, sleep=time.sleep, progress=lambda stage: None):
    """(ok, message). ok only once the device is connected again and its
    input device has appeared, with its ids."""
    if not common.valid_address(address):
        return False, "not a Bluetooth address"
    try:
        known = common.bluez_logitech(bus.managed_objects())
    except BusError as e:
        return False, f"could not ask BlueZ: {e}"
    device = next((d for d in known if d["address"] == address and d["paired"]), None)
    if device is None:
        return False, "no paired Logitech device with that address"
    if not device["connected"]:
        return False, "it isn't connected"
    path = device["object"]

    # Device1, as bluetoothctl uses. BlueZ 5.88's Bearer.LE1 answered "already
    # disconnected" for a connected mouse and left it connected.
    try:
        bus.call(path, "org.bluez.Device1", "Disconnect")
    except BusError as e:
        return False, f"could not disconnect it: {e}"
    _wait(lambda: not bus.connected(path), DROP_WAIT_S, sleep)

    progress("waiting")
    if not _wait(lambda: bus.connected(path), USER_WAIT_S, sleep):
        return False, "it didn't come back: move or click it to wake it"

    def ours():
        return [n for n in bus.nodes().values() if n["address"] == address]

    _wait(lambda: ours(), NODE_WAIT_S, sleep)
    nodes = ours()
    if not nodes:
        return False, "it connected again, but no input device appeared"
    if any(n["zero"] for n in nodes):
        return False, "it connected again, still without its ids"
    return True, "reconnected"


def main(argv):
    if len(argv) != 2:
        sys.stderr.write(__doc__.split("\n\n")[1] + "\n")
        return 2

    def progress(stage):
        sys.stdout.write(stage + "\n")
        sys.stdout.flush()

    ok, message = reconnect(argv[1], Bus(), progress=progress)
    if not ok:
        sys.stderr.write(message + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
