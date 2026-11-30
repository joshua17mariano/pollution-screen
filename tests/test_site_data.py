"""Check the frozen 5a export contract and the offline projection."""

from collections import Counter
import copy
import csv
from decimal import Decimal
from hashlib import sha256
import json
import tempfile
from pathlib import Path
import unittest

import duckdb
import numpy as np

from pollution_screener.site_cards import (
    CARD_COUNT, DATABASE, FORMATION, POSITION_BANDS, card_national_listing, card_tickers, ticker_fields,
)
from pollution_screener.site_data import ANALYSIS, DESTINATION, NUMBER_COLUMNS, build_exports, write_exports
from pollution_screener.site_names import (
    APPROVED_ACRONYMS, DISPLAY_NAME_OVERRIDES, TOKEN, company_display_name, normalize_display_name,
    require_unique_override_matches,
)
from pollution_screener.site_placebo import differences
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

    def test_card_symbols_are_sorted_unique_and_bounded(self):
        for row in self.exports["cards_2025"]["records"]:
            symbols = row["tickers"]
            self.assertTrue(symbols == sorted(set(symbols)))
            self.assertLessEqual(len(symbols), 4)
            self.assertTrue(row["ticker"] == (symbols[0] if len(symbols) == 1 else None))
        self.assertEqual(ticker_fields([
            ("FFF", True, False, "snapshot"), ("CCC", True, False, "snapshot"), ("EEE", True, False, "snapshot"),
            ("CCC", True, False, "snapshot"), ("AAA", True, False, "snapshot"), ("DDD", True, False, "snapshot"),
            ("BBB", True, False, "snapshot"), ("AA", None, False, "snapshot"), ("A", False, False, "snapshot"),
        ]), {"ticker": None, "tickers": ["AAA", "BBB", "CCC", "DDD"], "ticker_status": "several symbols",
             "ticker_source": ["snapshot"] * 4})

    def test_card_conflicts_drop_the_symbol_and_keep_uncontested_listings(self):
        listing = ticker_fields([
            ("AAA", True, False, "snapshot"), ("AAA", True, True, "snapshot"), ("BBB", True, False, "snapshot"),
            ("CCC", False, False, "snapshot"), ("DDD", None, False, "snapshot"),
        ])
        self.assertEqual(listing, {"ticker": "BBB", "tickers": ["BBB"], "ticker_status": "symbol conflict",
                                   "ticker_source": ["snapshot"]})
        self.assertEqual(ticker_fields([("AAA", True, True, "snapshot")])["ticker_status"], "symbol conflict")

    def test_cards_use_submissions_exchange_only_when_snapshot_is_missing(self):
        national_exchanges = {"NYSE", "Nasdaq"}
        self.assertTrue(card_national_listing(None, "sec_submissions", "NYSE", national_exchanges))
        self.assertFalse(card_national_listing(False, "sec_submissions", "NYSE", national_exchanges))
        self.assertFalse(card_national_listing(None, "sec_submissions", "OTC", national_exchanges))
        self.assertFalse(card_national_listing(None, "phase1b_exchange_snapshot", "NYSE", national_exchanges))
        self.assertTrue(card_national_listing(True, "sec_submissions", "OTC", national_exchanges))
        fallback = card_national_listing(None, "sec_submissions", "NYSE", national_exchanges)
        self.assertEqual(ticker_fields([("AAA", fallback, True, "snapshot")])["tickers"], [])

    def test_refresh_projects_only_empty_cards_and_blocks_conflicts(self):
        national = {"Nasdaq", "NYSE"}
        owners = {"NEW": {"1"}, "CONFLICT": {"1", "2"}, "OTC": {"1"}}
        self.assertEqual(
            card_tickers([], [("NEW", "NYSE"), ("NEW", "NYSE"), ("OTC", "OTC")], owners, national),
            {"tickers": ["NEW"], "ticker": "NEW", "ticker_status": "one symbol",
             "ticker_source": ["sec_company_tickers_exchange"]},
        )
        self.assertEqual(
            card_tickers([], [("CONFLICT", "Nasdaq")], owners, national),
            {"tickers": [], "ticker": None, "ticker_status": "symbol conflict", "ticker_source": []},
        )
        cached = [("OLD", True, False, "cached_submissions"), ("ALT", True, False, "snapshot")]
        self.assertEqual(card_tickers(cached, [("NEW", "NYSE")], owners, national), ticker_fields(cached))
        self.assertEqual(ticker_fields(cached)["ticker_source"], ["snapshot", "cached_submissions"])
        self.assertEqual(ticker_fields(cached + [("OLD", True, False, "snapshot")])["ticker_source"],
                         ["snapshot", "snapshot"])
        self.assertEqual(card_tickers([], [("OTC", "OTC")], owners, national)["ticker_status"], "none found")

    def test_ticker_sources_align_and_other_fields_match_build_5h(self):
        ignored = {"ticker", "tickers", "ticker_status", "ticker_source"}
        cards = self.exports["cards_2025"]
        for row in cards["records"]:
            self.assertEqual(len(row["ticker_source"]), len(row["tickers"]))
        projection = dict(cards, records=[
            {key: value for key, value in row.items() if key not in ignored} for row in cards["records"]
        ])
        digest = sha256(json.dumps(projection, sort_keys=True).encode()).hexdigest()
        self.assertEqual(digest, "58623230fed8bf3b898bc67b4ee819567d61e19585025d16a0eabc530d0ca759")

    def test_non_ticker_card_fields_match_build_5a3(self):
        # Canonical projection of the 382 records at build 5a3 (58f7a4a).
        excluded = {"ticker", "tickers", "ticker_status", "ticker_source", "display_name", "display_name_changed"}
        records = self.exports["cards_2025"]["records"]
        projection = [{key: value for key, value in row.items() if key not in excluded} for row in records]
        digest = sha256(json.dumps(projection, sort_keys=True).encode()).hexdigest()
        self.assertEqual(len(records), 382)
        self.assertEqual(digest, "3483fa3da3cfb6aefe4521632752bf1561c8938eac1c39c6e5437e84a8aaf022")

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

    @unittest.skipUnless(DATABASE.is_file(), "Frozen offline database unavailable")
    def test_financial_percentile_coverage_matches_source(self):
        records = self.exports["cards_2025"]["records"]
        with duckdb.connect(str(DATABASE), read_only=True) as db:
            scored = {cik for (cik,) in db.execute("""
                SELECT cik FROM financial_score
                WHERE formation_date = ? AND grouping = 'primary' AND fill_enabled AND score IS NOT NULL
            """, [FORMATION]).fetchall()}
        published = {r["cik"] for r in records if r["financial"]["score_percentile_in_group"] is not None}
        self.assertEqual(len(scored), 350)
        self.assertTrue(published == scored, "Published score membership differs from source")
        self.assertTrue(all(0 <= r["financial"]["score_percentile_in_group"] <= 100
                            for r in records if r["cik"] in published))

    def test_financial_reason_codes_match_coverage(self):
        reason_counts = {}
        for card in self.exports["cards_2025"]["records"]:
            financial = card["financial"]
            reason = financial["score_percentile_reason"]
            self.assertIn(reason, {None, "missing_metric", "insufficient_scored_peers"})
            self.assertEqual(financial["score_percentile_in_group"] is None, reason is not None)
            reason_counts[reason] = reason_counts.get(reason, 0) + 1
        self.assertEqual(reason_counts, {None: 350, "missing_metric": 32})

    @unittest.skipUnless(DATABASE.is_file(), "Frozen offline database unavailable")
    def test_source_name_is_present_and_exact(self):
        with duckdb.connect(str(DATABASE), read_only=True) as db:
            expected = dict(db.execute("""
                SELECT cik, issuer FROM signal_m2 JOIN issuer_master USING (cik)
                WHERE formation_date = ?
            """, [FORMATION]).fetchall())
        actual = {r["cik"]: r["name"] for r in self.exports["cards_2025"]["records"]}
        self.assertTrue(all(actual.values()), "A card is missing its source name")
        self.assertTrue(actual == expected, "Published names differ from the cached SEC names")

    def test_display_name_fixtures(self):
        examples = (
            ("ONEOK INC", "ONEOK Inc"),
            ("AAR CORP", "AAR Corp"),
            ("DANAHER CORP /DE/", "Danaher Corp"),
            ("CLEAN SERVICES INC /NEW/", "Clean Services Inc"),
            ("Clean Services Inc /DE/", "Clean Services Inc"),
            ("ABCD SYSTEMS LLC", "Abcd Systems Llc"),
        )
        for source, expected in examples:
            self.assertEqual(company_display_name(source), expected)
        for card in self.exports["cards_2025"]["records"]:
            self.assertEqual(card["display_name_changed"], card["display_name"] != card["name"])

    def test_display_names_have_no_slash_or_double_space(self):
        names = (row["display_name"] for row in self.exports["cards_2025"]["records"])
        self.assertTrue(all("/" not in name and "  " not in name for name in names))

    def test_caps_require_an_approved_acronym_or_exact_spelling(self):
        for row in self.exports["cards_2025"]["records"]:
            source = row["name"]
            if source in DISPLAY_NAME_OVERRIDES:
                self.assertTrue(row["display_name"] == DISPLAY_NAME_OVERRIDES[source],
                                "An override spelling was changed")
            allowed = APPROVED_ACRONYMS | ({"PLC"} if "PLC" in TOKEN.findall(source) else set())
            normalized = normalize_display_name(source)
            for token in TOKEN.findall(normalized):
                if token.isupper() and sum(char.isalpha() for char in token) >= 2:
                    self.assertTrue(token in allowed, "Unexpected uppercase token in normalized name")

    def test_each_override_matches_exactly_one_card(self):
        rows = self.exports["cards_2025"]["records"]
        counts = Counter(row["name"] for row in rows)
        self.assertEqual(len(DISPLAY_NAME_OVERRIDES), 34)
        self.assertTrue(all(counts[key] == 1 for key in DISPLAY_NAME_OVERRIDES))
        by_name = {row["name"]: row for row in rows}
        override_row = by_name[next(iter(DISPLAY_NAME_OVERRIDES))]
        for invalid in ([row for row in rows if row is not override_row], [*rows, override_row]):
            with self.assertRaisesRegex(ValueError, "1 display name override"):
                require_unique_override_matches(invalid)

    def test_display_name_override_and_mixed_case_fixtures(self):
        examples = (
            ("SEALED AIR CORP/DE", "Sealed Air Corp"),
            ("PLUG POWER INC", "Plug Power Inc"),
            ("DOW INC.", "Dow Inc."),
            ("AMETEK INC/", "AMETEK, Inc."),
            ("ONEOK INC /NEW/", "ONEOK Inc"),
            ("Huntsman CORP", "Huntsman Corp"),
            ("PROCTER & GAMBLE Co", "Procter & Gamble Co"),
            ("DONALDSON Co INC", "Donaldson Co Inc"),
            ("EXAMPLE HOLDINGS PLC /OR/", "Example Holdings PLC"),
            ("EXAMPLE HOLDINGS plc", "Example Holdings plc"),
        )
        for name, expected in examples:
            self.assertEqual(company_display_name(name), expected)

    def test_possessive_s_stays_lowercase(self):
        for source, expected in (
            ("EXAMPLE'S CORP", "Example's Corp"),
            ("Example’s Corp", "Example’s Corp"),
            ("EXAMPLE’S CORP", "Example’s Corp"),
        ):
            self.assertEqual(normalize_display_name(source), expected)
        self.assertEqual(company_display_name("CAMPBELL'S Co"), "Campbell's Co")

    def test_cases_total_matches_relabelled_bands(self):
        for card in self.exports["cards_2025"]["records"]:
            cases = card["cases_prior_3y"]
            self.assertNotIn("zero", cases)
            self.assertIn("no penalty assessed", cases)
            self.assertEqual(card["cases_total"], sum(cases.values()))

    def test_small_reported_total_uses_unrounded_pounds(self):
        cards = self.exports["cards_2025"]["records"]
        self.assertTrue(any(row["onsite_lb"] < 1 for row in cards))
        for row in cards:
            self.assertEqual("very_small_reported_total" in row["flags"], row["onsite_lb"] < 1)

    def test_identity_holdout_is_not_an_issuer_field(self):
        for row in self.exports["cards_2025"]["records"]:
            self.assertNotIn("held_out_identity_r6", row)
            self.assertNotIn("held_out_identity_r6", row["flags"])
        self.assertEqual(self.exports["provenance"]["card_identity_r6"]["status"], "NOT VERIFIED")

    def test_placebo_draws_match_the_locked_summary(self):
        exported = self.exports["placebo_draws"]
        summary = self.exports["placebo_summary"]
        self.assertEqual(exported["source_sha256"], summary["source_sha256"])
        for expected in summary["records"]:
            rows = [r for r in exported["records"] if r["fill_enabled"] == expected["fill_enabled"]]
            self.assertEqual(exported["seed"], expected["seed"])
            self.assertEqual([r["draw"] for r in rows], list(range(1, 1001)))
            self.assertEqual(differences(np.array([r["annual_alpha_pct"] for r in rows]), expected), [])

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
