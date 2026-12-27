"""Tests of the freezer logic, with a device dump from the Hubspace integration."""

import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import unittest

ROOT = Path(__file__).parent.parent
SPEC = importlib.util.spec_from_file_location(
    "freezer", ROOT / "custom_components/hubspace_freezer/freezer.py"
)
fz = importlib.util.module_from_spec(SPEC)
sys.modules["freezer"] = fz
SPEC.loader.exec_module(fz)


def load():
    raw = json.loads((ROOT / "tests/freezer.json").read_text())[0]
    return NS(
        device_class=raw["device_class"],
        functions=raw["functions"],
        states=[NS(**state) for state in raw["states"]],
    )


class FreezerTest(unittest.TestCase):
    def setUp(self):
        self.dev = load()

    def test_reads_the_app_values(self):
        self.assertTrue(fz.is_freezer(self.dev))
        self.assertEqual(fz.get_state(self.dev, fz.MODE), "freezer")
        self.assertEqual(fz.get_state(self.dev, fz.FREEZER_TARGET), -20)
        self.assertEqual(fz.get_state(self.dev, fz.SUPER), "off")
        self.assertCountEqual(
            fz.get_options(self.dev, fz.MODE), ["freezer", "refrigerator"]
        )
        self.assertTrue(fz.supports(self.dev, fz.SUPER))

    def test_celsius_range(self):
        limits = fz.get_range(self.dev, fz.FREEZER_TARGET, False)
        self.assertEqual((limits.minimum, limits.maximum), (-24, -12))

    def test_celsius_limits_are_converted(self):
        limits = fz.get_range(self.dev, fz.FREEZER_TARGET, True)
        self.assertEqual((limits.minimum, limits.maximum), (-11, 10))
        limits = fz.get_range(self.dev, fz.FRIDGE_TARGET, True)
        self.assertEqual((limits.minimum, limits.maximum), (34, 50))

    def test_fahrenheit_limits_are_kept(self):
        for function in self.dev.functions:
            if function.get("functionInstance") == "freezer-target":
                function["values"][0]["range"] = {"min": -11, "max": 10, "step": 1}
        limits = fz.get_range(self.dev, fz.FREEZER_TARGET, True)
        self.assertEqual((limits.minimum, limits.maximum), (-11, 10))

    def test_send_and_store(self):
        sent = fz.build_state(fz.SUPER, "on")
        self.assertEqual(
            (sent["functionClass"], sent["functionInstance"], sent["value"]),
            ("super-cold", "super-cold", "on"),
        )
        fz.apply_state(self.dev, fz.SUPER, "on")
        self.assertEqual(fz.get_state(self.dev, fz.SUPER), "on")
        self.assertEqual(fz.get_state(self.dev, fz.FREEZER_TARGET), -20)


if __name__ == "__main__":
    unittest.main()
