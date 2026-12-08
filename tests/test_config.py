"""solaarchy-config.py: runs `solaar config`, and when Solaar has written the
setting but its hand-off to the running Solaar app never returns, stops
waiting, counts the change as made and says the app didn't confirm it.

Fake `solaar` programs stand in for the real one: no hardware needed.
Run from the repository root: python3 -m unittest discover -s tests
"""

import importlib.util
import json
import os
import sys
import tempfile
import textwrap
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("config", os.path.join(ROOT, "solaarchy-config.py"))
config = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(config)

GRACE = 0.5


class FakeSolaar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.argv_file = os.path.join(self.tmp.name, "argv.json")

    def tearDown(self):
        self.tmp.cleanup()

    def solaar(self, body):
        """A fake `solaar`: records its argv, then runs body."""
        path = os.path.join(self.tmp.name, "solaar")
        with open(path, "w") as f:
            f.write(f"#!{sys.executable}\n")
            f.write("import json, sys, time\n")
            f.write(f"json.dump(sys.argv[1:], open({self.argv_file!r}, 'w'))\n")
            f.write(textwrap.dedent(body))
        os.chmod(path, 0o755)
        return [path]

    def run_it(self, body, args=("A89F816F", "backlight", "lowest")):
        out, err = [], []
        started = time.monotonic()
        code = config.run(list(args), solaar=self.solaar(body), grace=GRACE,
                          out=out.append, err=err.append)
        return code, "".join(out), "".join(err), time.monotonic() - started

    def test_confirmed_change(self):
        code, out, err, _ = self.run_it("""
            print("Setting backlight of MX Keys Mini to Enabled")
        """)
        self.assertEqual(code, 0)
        self.assertIn("Setting backlight of MX Keys Mini to Enabled", out)
        self.assertNotIn(config.UNCONFIRMED, err)

    def test_hand_off_that_never_returns(self):
        # Solaar wrote the setting, then waits for the Solaar app forever.
        code, out, err, took = self.run_it("""
            print("Setting backlight of MX Keys Mini to Enabled")
            time.sleep(60)
        """)
        self.assertEqual(code, 0)
        self.assertIn(config.UNCONFIRMED, err)
        self.assertLess(took, GRACE + 3)

    def test_hand_off_that_ignores_sigterm(self):
        code, _, err, took = self.run_it("""
            import signal
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
            print("Setting backlight of MX Keys Mini to Enabled")
            time.sleep(60)
        """)
        self.assertEqual(code, 0)
        self.assertIn(config.UNCONFIRMED, err)
        self.assertLess(took, GRACE + 4)

    def test_write_that_failed_after_the_setting_line(self):
        # Solaar prints the line, then raises when the write returned nothing.
        code, _, err, _ = self.run_it("""
            print("Setting backlight of MX Keys Mini to Enabled")
            sys.exit("solaar: error: backlight: failed to set value")
        """)
        self.assertEqual(code, 1)
        self.assertIn("failed to set value", err)
        self.assertNotIn(config.UNCONFIRMED, err)

    def test_failure_before_anything_was_written(self):
        code, out, err, _ = self.run_it("""
            sys.exit("solaar: error: no online device found matching 'a89f816f'")
        """)
        self.assertEqual(code, 1)
        self.assertIn("no online device", err)
        self.assertNotIn(config.UNCONFIRMED, err)

    def test_a_slow_device_is_not_cut_short(self):
        # The grace period starts at the "Setting" line, not at the start.
        code, _, err, _ = self.run_it(f"""
            time.sleep({GRACE * 3})
            print("Setting backlight of MX Keys Mini to Enabled")
        """)
        self.assertEqual(code, 0)
        self.assertNotIn(config.UNCONFIRMED, err)

    def test_arguments_reach_solaar_as_they_are(self):
        args = ["MX Keys Mini", "led_zone_Logo", "!LEDEffectSetting {ID: 1, color: 16777215}", "x'; reboot"]
        self.run_it('print("Setting x of y to z")\n', args=args)
        with open(self.argv_file) as f:
            self.assertEqual(json.load(f), ["config"] + args)

    def test_solaar_missing(self):
        out, err = [], []
        code = config.run(["x", "backlight", "lowest"], solaar=[os.path.join(self.tmp.name, "nope")],
                          grace=GRACE, out=out.append, err=err.append)
        self.assertEqual(code, 127)


if __name__ == "__main__":
    unittest.main()
