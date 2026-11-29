"""Check the frozen 5a export contract and the offline projection."""

import copy
import csv
from decimal import Decimal
import json
import tempfile
from pathlib import Path
import unittest

from pollution_screener.site_cards import CARD_COUNT, DATABASE, FORMATION, POSITION_BANDS
from pollution_screener.site_data import ANALYSIS, DESTINATION, NUMBER_COLUMNS, build_exports, write_exports
from pollution_screener.site_validation import EXPORT_NAMES, load_schemas, validate_directory, validate_exports


class SiteDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exports = {name: json.loads((DESTINATION / f"{name}.json").read_bytes()) for name in EXPORT_NAMES}
        cls.schemas = load_schemas(DESTINATION)

    def test_every_export_validates_and_directory_size_includes_schemas(self):
        self.assertEqual(len(self.schemas), len(self.exports))
        size = validate_directory()
        self.assertGreater(size, 0)
        self.assertEqual(size, sum(path.stat().st_size for path in DESTINATION.rglob("*.json")))

    def test_identifier_injection_in_any_non_card_export_is_rejected(self):
        example = self.exports["cards_2025"]["records"][0]
        name = next(item["name"] for item in self.exports["cards_2025"]["records"] if item["name"])
        ticker = next(item["ticker"] for item in self.exports["cards_2025"]["records"] if item["ticker"])
        for export_name in EXPORT_NAMES - {"cards_2025"}:
            for value in (name, ticker, example["cik"]):
                with self.subTest(export=export_name):
                    payloads = self.exports | {export_name: self.exports[export_name] | {"source_file": value}}
                    with self.assertRaises(ValueError):
                        validate_exports(payloads, self.schemas)

    def test_protected_fields_and_monthly_series_are_rejected(self):
        for export_name in EXPORT_NAMES:
            for field, value in (("price", 100), ("return", 0), ("ret", 0), ("monthly_values", [0, 1])):
                with self.subTest(export=export_name, field=field):
                    payloads = self.exports | {export_name: self.exports[export_name] | {field: value}}
                    with self.assertRaises(ValueError):
                        validate_exports(payloads, self.schemas)
        payloads = dict(self.exports)
        headline = copy.deepcopy(payloads["results_headline"])
        headline["records"][0]["annual_alpha_pct"] = [0, 1]
        payloads["results_headline"] = headline
        with self.assertRaises(ValueError):
            validate_exports(payloads, self.schemas)

    def test_cards_match_comparison_count_and_percentile_bounds(self):
        cards = self.exports["cards_2025"]["records"]
        expected, = [row["comparison_set"] for row in self.exports["coverage_by_formation"]["records"]
                     if row["formation"] == FORMATION]
        self.assertEqual(CARD_COUNT, expected)
        self.assertEqual(len(cards), expected)
        self.assertEqual(len({row["cik"] for row in cards}), expected)
        for row in cards:
            self.assertTrue(0 <= row["intensity_percentile_in_group"] <= 100)
            score = row["financial"]["score_percentile_in_group"]
            self.assertTrue(score is None or 0 <= score <= 100)
        examples = copy.deepcopy(self.exports["cards_2025"])
        examples["records"][0]["intensity_percentile_in_group"] = 101
        with self.assertRaises(ValueError):
            validate_exports(self.exports | {"cards_2025": examples}, self.schemas)

    def test_position_bands_and_evaluative_terms(self):
        for row in self.exports["cards_2025"]["records"]:
            partition = "half" if row["group_size"] <= 11 else "tercile"
            self.assertIn(row["position_band"], POSITION_BANDS[partition])
        for word in ("Polluter", "Offender", "Clean", "Dirty", "Good", "Bad", "Best", "Worst"):
            payload = self.exports["glossary"] | {"source_file": word}
            with self.assertRaisesRegex(ValueError, "prohibited wording"):
                validate_exports(self.exports | {"glossary": payload}, self.schemas)

    @unittest.skipUnless(DATABASE.is_file(), "Frozen offline database unavailable")
    def test_regenerate_twice_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            for _ in range(2):
                write_exports(build_exports(), output)
                for name in EXPORT_NAMES:
                    filename = f"{name}.json"
                    self.assertTrue((output / filename).read_bytes() == (DESTINATION / filename).read_bytes(),
                                    name)

    def test_headline_numbers_equal_source_decimals(self):
        headline = json.loads((DESTINATION / "results_headline.json").read_bytes(), parse_float=Decimal)
        with (ANALYSIS / "headline.csv").open(newline="") as source:
            original = list(csv.DictReader(source))
        self.assertEqual(len(headline["records"]), len(original))
        for record, row in zip(headline["records"], original):
            self.assertEqual(record["series"], row["series"])
            for column, cell in record.items():
                if type(cell) in (int, Decimal):
                    self.assertEqual(cell, Decimal(row[column]), column)
                elif column in NUMBER_COLUMNS:
                    self.assertIsNone(cell)
                    self.assertEqual(row[column], "NULL")
        t1, = [record for record in headline["records"] if record["series"] == "T1"]
        for key in ("margin_annual_pct", "reference_annual_pct"):
            self.assertEqual(headline[key], t1[key])
