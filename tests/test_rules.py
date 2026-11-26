import json
import unittest
from pathlib import Path

from pollution_screener.rules import load_config, meaningful, normalize, onsite_pounds


ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config(ROOT / "config/pollution.yaml")
FIXTURE = json.loads((ROOT / "tests/fixtures/rules.json").read_text())


class SourceRulesTests(unittest.TestCase):
    def test_normalization(self):
        for raw, expected in FIXTURE["names"]:
            with self.subTest(raw=raw):
                self.assertEqual(normalize(raw, CONFIG["link"]), expected)

    def test_parent_placeholders(self):
        for raw in FIXTURE["missing_parents"]:
            with self.subTest(raw=raw):
                self.assertFalse(meaningful(raw, CONFIG["link"]))

    def test_release_measure(self):
        for raw, unit, form, expected in FIXTURE["forms"]:
            with self.subTest(raw=raw, unit=unit, form=form):
                self.assertEqual(onsite_pounds(raw, unit, form, CONFIG["release"]), expected)

    def test_unrecognized_units_fail(self):
        with self.assertRaises(ValueError):
            onsite_pounds("10", "tons", "R", CONFIG["release"])
