"""A Logitech device BlueZ connected without its ids (vendor and product 0000)
is found, so the panel can offer to reconnect it.

Run from the repository root: python3 -m unittest discover -s tests
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import solaarchy_common as common  # noqa: E402


MOUSE = "D2:02:A6:63:82:BD"
MOUSE_PATH = "/org/bluez/hci0/dev_D2_02_A6_63_82_BD"


def bluez_device(address, name, modalias, paired=True, connected=True, alias=None):
    """One org.bluez.Device1 entry the way busctl --json=short prints it."""
    dev = {
        "Address": {"type": "s", "data": address},
        "Name": {"type": "s", "data": name},
        "Paired": {"type": "b", "data": paired},
        "Connected": {"type": "b", "data": connected},
    }
    if alias is not None:
        dev["Alias"] = {"type": "s", "data": alias}
    if modalias is not None:
        dev["Modalias"] = {"type": "s", "data": modalias}
    return {"org.bluez.Device1": dev}


def objects(**devices):
    """GetManagedObjects' data: object path to interfaces, with the adapter too."""
    out = {"/org/bluez/hci0": {"org.bluez.Adapter1": {}}}
    out.update(devices)
    return out


class ParseUevent(unittest.TestCase):
    def test_keys_and_values(self):
        text = "DRIVER=hid-generic\nHID_ID=0005:00000000:00000000\nHID_NAME=MX Master 4\n"
        self.assertEqual(
            common.parse_uevent(text),
            {"DRIVER": "hid-generic", "HID_ID": "0005:00000000:00000000", "HID_NAME": "MX Master 4"},
        )

    def test_value_with_equals_sign_and_junk_lines(self):
        self.assertEqual(common.parse_uevent("A=b=c\n\nnot a pair\n"), {"A": "b=c"})


class ZeroIdNodes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def node(self, name, uevent):
        os.makedirs(os.path.join(self.root, name, "device"))
        with open(os.path.join(self.root, name, "device", "uevent"), "w") as f:
            f.write(uevent)

    def test_finds_only_bluetooth_nodes_without_ids(self):
        self.node("hidraw6", "HID_ID=0005:00000000:00000000\nHID_UNIQ=d2:02:a6:63:82:bd\n")
        # The same mouse after a reconnect: Logitech ids, not wanted.
        self.node("hidraw7", "HID_ID=0005:0000046D:0000B042\nHID_UNIQ=d2:02:a6:63:82:bc\n")
        # A touchpad on I2C with zero ids is not a Bluetooth device.
        self.node("hidraw0", "HID_ID=0018:00000000:00000000\nHID_UNIQ=\n")
        # A Bluetooth node with no address to match it by.
        self.node("hidraw8", "HID_ID=0005:00000000:00000000\n")
        self.assertEqual(
            common.zero_id_bluetooth_nodes(self.root),
            {"/dev/hidraw6": "D2:02:A6:63:82:BD"},
        )

    def test_lists_every_bluetooth_node_with_or_without_ids(self):
        self.node("hidraw6", "HID_ID=0005:00000000:00000000\nHID_UNIQ=d2:02:a6:63:82:bd\n")
        self.node("hidraw7", "HID_ID=0005:0000046D:0000B042\nHID_UNIQ=d2:02:a6:63:82:bd\n")
        self.node("hidraw0", "HID_ID=0018:000006CB:0000CEB2\nHID_UNIQ=\n")
        self.assertEqual(common.bluetooth_hid_nodes(self.root), {
            "/dev/hidraw6": {"address": "D2:02:A6:63:82:BD", "zero": True},
            "/dev/hidraw7": {"address": "D2:02:A6:63:82:BD", "zero": False},
        })

    def test_unreadable_node_is_skipped(self):
        os.makedirs(os.path.join(self.root, "hidraw3"))  # no device/uevent
        self.assertEqual(common.zero_id_bluetooth_nodes(self.root), {})

    def test_missing_root(self):
        self.assertEqual(common.zero_id_bluetooth_nodes(os.path.join(self.root, "nope")), {})


class BluezLogitech(unittest.TestCase):
    def test_keeps_logitech_devices_only(self):
        found = common.bluez_logitech(objects(**{
            MOUSE_PATH: bluez_device(MOUSE, "MX Master 4", "usb:v046DpB042d0019"),
            "/org/bluez/hci0/dev_4C_D7_3A_E9_F2_6B":
                bluez_device("4C:D7:3A:E9:F2:6B", "Fairbuds 2", "bluetooth:v0094p0004d0100"),
            "/org/bluez/hci0/dev_11_22_33_44_55_66":
                bluez_device("11:22:33:44:55:66", "No modalias", None),
        }))
        self.assertEqual(found, [{
            "object": MOUSE_PATH, "address": MOUSE, "name": "MX Master 4",
            "paired": True, "connected": True,
        }])

    def test_bluetooth_modalias_counts_too(self):
        found = common.bluez_logitech(objects(**{
            MOUSE_PATH: bluez_device(MOUSE, "K380", "bluetooth:v046Dpb342d0001"),
        }))
        self.assertEqual([d["name"] for d in found], ["K380"])

    def test_alias_wins_over_name(self):
        found = common.bluez_logitech(objects(**{
            MOUSE_PATH: bluez_device(MOUSE, "MX Master 4", "usb:v046DpB042d0019", alias="Work mouse"),
        }))
        self.assertEqual(found[0]["name"], "Work mouse")

    def test_name_is_cleaned_and_bounded(self):
        found = common.bluez_logitech(objects(**{
            MOUSE_PATH: bluez_device(MOUSE, "Evil\n\x1b[31m  name\t" + "x" * 200, "usb:v046DpB042d0019"),
        }))
        name = found[0]["name"]
        self.assertTrue(name.startswith("Evil [31m name x"))
        self.assertLessEqual(len(name), common.NAME_MAX)
        self.assertFalse(any(ord(c) < 32 or ord(c) == 127 for c in name))

    def test_empty_name_falls_back(self):
        found = common.bluez_logitech(objects(**{MOUSE_PATH: bluez_device(MOUSE, "  ", "usb:v046DpB042d0019")}))
        self.assertEqual(found[0]["name"], "Logitech device")

    def test_odd_paths_and_addresses_are_dropped(self):
        found = common.bluez_logitech(objects(**{
            "/org/bluez/hci0/dev_D2_02_A6_63_82_BD/extra": bluez_device(MOUSE, "a", "usb:v046Dp1"),
            "/org/bluez/hci0/dev_11_22_33_44_55_66": bluez_device("11:22:33:44:55:66; rm", "b", "usb:v046Dp1"),
            # Address and object path disagree.
            "/org/bluez/hci0/dev_AA_AA_AA_AA_AA_AA": bluez_device(MOUSE, "c", "usb:v046Dp1"),
        }))
        self.assertEqual(found, [])

    def test_garbage_input(self):
        self.assertEqual(common.bluez_logitech(None), [])
        self.assertEqual(common.bluez_logitech({"/x": "not a dict"}), [])
        self.assertEqual(common.bluez_logitech({MOUSE_PATH: {"org.bluez.Device1": {"Address": 5}}}), [])


class Unrecognized(unittest.TestCase):
    def bluez(self, **kw):
        return common.bluez_logitech(objects(**{
            MOUSE_PATH: bluez_device(MOUSE, "MX Master 4", "usb:v046DpB042d0019", **kw),
        }))

    def test_connected_logitech_device_on_a_zero_id_node(self):
        self.assertEqual(
            common.unrecognized(self.bluez(), {"/dev/hidraw6": MOUSE}),
            [{"address": MOUSE, "name": "MX Master 4"}],
        )

    def test_not_while_disconnected_or_unpaired(self):
        self.assertEqual(common.unrecognized(self.bluez(connected=False), {"/dev/hidraw6": MOUSE}), [])
        self.assertEqual(common.unrecognized(self.bluez(paired=False), {"/dev/hidraw6": MOUSE}), [])

    def test_not_when_the_node_has_its_ids(self):
        self.assertEqual(common.unrecognized(self.bluez(), {}), [])

    def test_zero_id_node_of_another_vendor_is_ignored(self):
        self.assertEqual(common.unrecognized(self.bluez(), {"/dev/hidraw9": "4C:D7:3A:E9:F2:6B"}), [])

    def test_one_entry_per_device_even_with_two_nodes(self):
        found = common.unrecognized(self.bluez(), {"/dev/hidraw6": MOUSE, "/dev/hidraw7": MOUSE})
        self.assertEqual(len(found), 1)


class ValidAddress(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(common.valid_address(MOUSE))

    def test_invalid(self):
        for bad in ("", "d2:02:a6:63:82:bd", "D2:02:A6:63:82", "D2:02:A6:63:82:BD; reboot", None, 5):
            self.assertFalse(common.valid_address(bad), bad)


if __name__ == "__main__":
    unittest.main()
