"""A headset on its own Lightspeed dongle (PRO X 2 LIGHTSPEED): Solaar wraps the
dongle in a class that holds the headset like a receiver but is not one, and the
headset's features are only reachable through the dongle's bridge.

Fake `solaar` and `logitech_receiver` packages stand in for Solaar: no hardware
needed. Run from the repository root: python3 -m unittest discover -s tests
"""

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import types
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import solaarchy_common as common  # noqa: E402


class FakeTable(dict):
    """hidpp20.FeaturesArray as far as consistent() looks at it."""


class ConsistentBehindADongle(unittest.TestCase):
    """The dongle's ROOT knows its own features only, the headset's sits behind
    centurion_bridge_request."""

    # ids as in Solaar: 0x0001 and 0x0100 on the dongle, 0x0104 on the headset.
    DONGLE = {0x0001: 1, 0x0100: 2}
    HEADSET = {0x0104: 4}

    def setUp(self):
        hidpp20 = types.SimpleNamespace(FeaturesArray=FakeTable)
        package = types.ModuleType("logitech_receiver")
        package.hidpp20 = hidpp20
        patcher = mock.patch.dict(sys.modules, {"logitech_receiver": package, "logitech_receiver.hidpp20": hidpp20})
        patcher.start()
        self.addCleanup(patcher.stop)

    def headset(self, answers):
        asked = {"dongle": [], "bridge": []}

        def request(request_id, query):
            feature = int.from_bytes(query, "big")
            asked["dongle"].append(feature)
            if feature not in self.DONGLE:
                raise RuntimeError("the dongle rejects a feature it does not have")
            return bytes([self.DONGLE[feature]])

        def bridge(slot, function, high, low):
            self.assertEqual((slot, function), (0, 0))  # the headset's ROOT.GetFeature
            feature = high << 8 | low
            asked["bridge"].append(feature)
            return bytes([answers[feature]])

        dev = types.SimpleNamespace(
            features=FakeTable({**self.DONGLE, **self.HEADSET}),
            _centurion_sub_features=set(self.HEADSET),
            request=request,
            centurion_bridge_request=bridge,
        )
        return dev, asked

    def test_each_feature_is_asked_where_it_lives(self):
        dev, asked = self.headset(self.HEADSET)
        self.assertTrue(common.consistent(dev))
        self.assertEqual(asked, {"dongle": [0x0001, 0x0100], "bridge": [0x0104]})

    def test_features_solaar_has_no_name_for_are_skipped(self):
        # Solaar keys those by a string, in the dongle's table and the headset's.
        dev, asked = self.headset(self.HEADSET)
        dev.features.update({"unknown:0500": 5, "unknown:0600": 6})
        dev._centurion_sub_features.add("unknown:0600")
        self.assertTrue(common.consistent(dev))
        self.assertEqual(asked, {"dongle": [0x0001, 0x0100], "bridge": [0x0104]})

    def test_a_headset_slot_that_moved_is_caught(self):
        dev, _ = self.headset({0x0104: 9})
        self.assertFalse(common.consistent(dev))


FAKE_SOLAAR = {
    "solaar/__init__.py": "",
    "solaar/configuration.py": "",
    "solaar/cli/__init__.py": """
        import json, os
        from logitech_receiver.centurion_fake import Dongle

        def _receivers_and_devices(path=None):
            yield Dongle(path, json.loads(os.environ["FAKE_HEADSET"]))
    """,
    "logitech_receiver/__init__.py": "",
    "logitech_receiver/base.py": """
        import types

        def receivers_and_devices():
            yield types.SimpleNamespace(path="/dev/fake-hidraw5", vendor_id="046d", product_id="0af7")

        find_paired_node = None
    """,
    "logitech_receiver/hidpp20.py": """
        class FeaturesArray(dict):
            def __init__(self, device):
                self.sub_inverse = dict(enumerate(device.own_features))
                self.flags = {}
                self.count = 1

            def __bool__(self):
                return True
    """,
    "logitech_receiver/hidpp20_constants.py": """
        import enum

        class SupportedFeature(enum.IntEnum):
            ROOT = 0x0000
            FEATURE_SET = 0x0001
            BACKLIGHT2 = 0x1982
            UNIFIED_BATTERY = 0x1004
            BATTERY_STATUS = 0x1000
            BATTERY_VOLTAGE = 0x1001
            ADC_MEASUREMENT = 0x1F20
            CENTURION_BATTERY_SOC = 0x0104
    """,
    "logitech_receiver/common.py": """
        import enum

        class BatteryLevelApproximation(enum.IntEnum):
            EMPTY = 0

        class BatteryStatus(enum.IntEnum):
            DISCHARGING = 0
            FULL = 3
    """,
    "logitech_receiver/receiver.py": """
        class Receiver:
            pass
    """,
    # The headset and its dongle. In a module of its own so that a Solaar
    # without `centurion` (older) can be faked too.
    "logitech_receiver/centurion_fake.py": """
        import types

        from logitech_receiver.common import BatteryStatus
        from logitech_receiver.hidpp20_constants import SupportedFeature

        class Headset:
            centurion = True
            number = 1
            protocol = 2.6
            features = {}
            codename = name = "PRO X 2 LIGHTSPEED"
            kind = "headset"
            own_features = [SupportedFeature.ROOT, SupportedFeature.CENTURION_BATTERY_SOC]

            def __init__(self, dongle, on):
                self.receiver, self.on = dongle, on
                self.serial = self.unitId = "FAKE0001" if on else None

            def ping(self):
                return self.on

            def battery(self):
                return types.SimpleNamespace(level=59, status=BatteryStatus.DISCHARGING, charging=lambda: False)

        class Dongle:
            name = "Lightspeed Headset Receiver"

            def __init__(self, path, state):
                self.path = path
                self.children = [] if state == "unheard" else [Headset(self, state == "on")]

            def __iter__(self):
                return iter(self.children)
    """,
}

CENTURION = """
    from logitech_receiver.centurion_fake import Dongle as CenturionReceiver
"""


class StatusWithADongle(unittest.TestCase):
    def status(self, headset, *args, supported=True):
        """solaarchy-status.py's answer with the fake dongle plugged in."""
        with tempfile.TemporaryDirectory() as tmp:
            files = dict(FAKE_SOLAAR)
            if supported:
                files["logitech_receiver/centurion.py"] = CENTURION
            for name, body in files.items():
                path = os.path.join(tmp, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w") as f:
                    f.write(textwrap.dedent(body))
            env = {
                "PYTHONPATH": tmp,
                "PATH": tmp,  # no busctl: Bluetooth stays out of it
                "XDG_RUNTIME_DIR": tmp,  # the status lock
                "FAKE_HEADSET": json.dumps(headset),
            }
            out = subprocess.run(
                [sys.executable, "-B", os.path.join(ROOT, "solaarchy-status.py"), *args],
                env=env, capture_output=True, text=True, timeout=30)
            self.assertTrue(out.stdout, out.stderr)
            return json.loads(out.stdout)

    def test_the_headset_is_read_behind_its_dongle(self):
        doc = self.status("on", "--known=")
        self.assertEqual(doc["receivers"], ["Lightspeed Headset Receiver"])
        self.assertEqual(doc["listed"], ["/dev/fake-hidraw5"])
        [device] = doc["devices"]
        self.assertEqual(
            {key: device[key] for key in ("id", "name", "kind", "receiver", "number", "online", "oneSlot")},
            {"id": "FAKE0001", "name": "PRO X 2 LIGHTSPEED", "kind": "headset",
             "receiver": "Lightspeed Headset Receiver", "number": 1, "online": True, "oneSlot": True})
        self.assertEqual(device["battery"]["level"], 59)
        self.assertEqual(device["features"], ["CENTURION_BATTERY_SOC"])

    def test_switched_off_it_keeps_its_name_under_a_stand_in_id(self):
        [device] = self.status("off")["devices"]
        self.assertEqual(
            (device["id"], device["name"], device["kind"], device["online"]),
            ("/dev/fake-hidraw5:1", "PRO X 2 LIGHTSPEED", "headset", False))

    def test_a_dongle_that_has_not_heard_its_headset_unpairs_nothing(self):
        doc = self.status("unheard")
        self.assertEqual((doc["devices"], doc["listed"]), ([], []))

    def test_a_solaar_without_headset_support_still_answers(self):
        doc = self.status("on", supported=False)
        self.assertNotIn("error", doc)
        self.assertEqual(doc["receivers"], [])


if __name__ == "__main__":
    unittest.main()
