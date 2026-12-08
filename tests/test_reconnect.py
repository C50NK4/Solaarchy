"""solaarchy-reconnect.py: drops the link of a paired Logitech Bluetooth device,
waits for it to come back by itself (it only does once it is moved or
clicked), and reports success only once it is back with its ids.

Run from the repository root: python3 -m unittest discover -s tests
"""

import importlib.util
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

_spec = importlib.util.spec_from_file_location("reconnect", os.path.join(ROOT, "solaarchy-reconnect.py"))
reconnect = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reconnect)

MOUSE = "D2:02:A6:63:82:BE"
MOUSE_PATH = "/org/bluez/hci0/dev_D2_02_A6_63_82_BE"
DEVICE = "org.bluez.Device1"
WITH_IDS = {"/dev/hidraw7": {"address": MOUSE, "zero": False}}
WITHOUT_IDS = {"/dev/hidraw7": {"address": MOUSE, "zero": True}}


def managed(paired=True, modalias="usb:v046DpB042d0019", le_bearer=True):
    interfaces = {DEVICE: {
        "Address": {"type": "s", "data": MOUSE},
        "Name": {"type": "s", "data": "MX Master 4"},
        "Paired": {"type": "b", "data": paired},
        "Connected": {"type": "b", "data": True},
        "Modalias": {"type": "s", "data": modalias},
    }}
    if le_bearer:
        interfaces["org.bluez.Bearer.LE1"] = {"Connected": {"type": "b", "data": True}}
    return {MOUSE_PATH: interfaces}


class FakeBus:
    """A device that is connected until Disconnect, then comes back by itself
    after `back_after` polls (someone moved it), or never (None)."""

    def __init__(self, objects, back_after=2, nodes_after=WITH_IDS, disconnect_error=None):
        self.objects = objects
        self.back_after = back_after
        self.nodes_after = nodes_after
        self.disconnect_error = disconnect_error
        self.calls = []
        self.is_connected = True
        self.polls_since_drop = 0

    def managed_objects(self):
        return self.objects

    def call(self, path, interface, name):
        self.calls.append((interface, name))
        if name == "Disconnect":
            if self.disconnect_error:
                raise reconnect.BusError(self.disconnect_error)
            self.is_connected = False
            self.polls_since_drop = 0

    def connected(self, path):
        if not self.is_connected:
            self.polls_since_drop += 1
            if self.back_after is not None and self.polls_since_drop > self.back_after:
                self.is_connected = True
        return self.is_connected

    def nodes(self):
        return self.nodes_after if self.is_connected else {}


class Reconnect(unittest.TestCase):
    def run_it(self, bus, address=MOUSE):
        self.progress = []
        return reconnect.reconnect(address, bus, sleep=lambda s: None, progress=self.progress.append)

    def test_drops_the_link_and_waits_for_the_device(self):
        bus = FakeBus(managed())
        self.assertEqual(self.run_it(bus), (True, "reconnected"))
        # Connect is never sent: BlueZ already waits for the device, and a
        # Connect to a device that isn't advertising only times out.
        self.assertEqual(bus.calls, [(DEVICE, "Disconnect")])

    def test_says_when_it_is_waiting_for_the_user(self):
        self.run_it(FakeBus(managed()))
        self.assertEqual(self.progress, ["waiting"])

    def test_waits_long_enough_for_someone_to_reach_the_mouse(self):
        # 40 polls of 0.25 s: ten seconds before it is moved.
        self.assertTrue(self.run_it(FakeBus(managed(), back_after=40))[0])

    def test_device1_even_when_bluez_has_an_le_bearer(self):
        # Bearer.LE1 on BlueZ 5.88 answered "already disconnected" for a
        # connected mouse, so it is not used; bluetoothctl doesn't either.
        bus = FakeBus(managed(le_bearer=True))
        self.run_it(bus)
        self.assertTrue(all(interface == DEVICE for interface, _ in bus.calls))

    def test_a_device_that_never_comes_back(self):
        ok, message = self.run_it(FakeBus(managed(), back_after=None))
        self.assertFalse(ok)
        self.assertIn("move or click", message)

    def test_a_failed_disconnect_is_reported_without_waiting(self):
        bus = FakeBus(managed(), disconnect_error="org.bluez.Error.NotConnected: Not Connected")
        ok, message = self.run_it(bus)
        self.assertFalse(ok)
        self.assertIn("Not Connected", message)
        self.assertEqual(self.progress, [])

    def test_back_but_still_without_ids(self):
        ok, message = self.run_it(FakeBus(managed(), nodes_after=WITHOUT_IDS))
        self.assertFalse(ok)
        self.assertIn("without its ids", message)

    def test_back_with_one_node_with_ids_and_a_leftover_without(self):
        nodes = dict(WITH_IDS, **{"/dev/hidraw6": {"address": MOUSE, "zero": True}})
        self.assertFalse(self.run_it(FakeBus(managed(), nodes_after=nodes))[0])

    def test_connected_without_an_input_device_is_a_failure(self):
        ok, message = self.run_it(FakeBus(managed(), nodes_after={}))
        self.assertFalse(ok)
        self.assertIn("no input device", message)

    def test_another_devices_node_does_not_count(self):
        other = {"/dev/hidraw9": {"address": "11:22:33:44:55:66", "zero": False}}
        self.assertFalse(self.run_it(FakeBus(managed(), nodes_after=other))[0])

    def test_rejects_a_malformed_address_without_asking_bluez(self):
        bus = FakeBus(managed())
        ok, _ = self.run_it(bus, "D2:02:A6:63:82:BE; reboot")
        self.assertFalse(ok)
        self.assertEqual(bus.calls, [])

    def test_rejects_an_unknown_device(self):
        bus = FakeBus(managed())
        self.assertFalse(self.run_it(bus, "11:22:33:44:55:66")[0])
        self.assertEqual(bus.calls, [])

    def test_rejects_another_vendors_device(self):
        bus = FakeBus(managed(modalias="bluetooth:v0094p0004d0100"))
        self.assertFalse(self.run_it(bus)[0])
        self.assertEqual(bus.calls, [])

    def test_rejects_an_unpaired_device(self):
        bus = FakeBus(managed(paired=False))
        self.assertFalse(self.run_it(bus)[0])
        self.assertEqual(bus.calls, [])

    def test_rejects_a_disconnected_device(self):
        objects = managed()
        objects[MOUSE_PATH][DEVICE]["Connected"]["data"] = False
        bus = FakeBus(objects)
        ok, message = self.run_it(bus)
        self.assertFalse(ok)
        self.assertEqual(bus.calls, [])


if __name__ == "__main__":
    unittest.main()
