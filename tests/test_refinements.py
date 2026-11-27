"""Check Phase 3c measurement rules and aggregate report boundaries."""

import csv
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

import duckdb

from pollution_screener.panel import build_plant_measurements
from pollution_screener.pounds import POUNDS_EXPORTS, apply_pounds_floor
from pollution_screener.rules import load_config
from pollution_screener.scoring import share_growth_sql
from pollution_screener.signals import build_intensity
from pollution_screener.tickers import TICKER_EXPORTS


ROOT = Path(__file__).resolve().parents[1]


class RefinementTests(unittest.TestCase):
    def setUp(self):
        self.db = duckdb.connect()
        self.addCleanup(self.db.close)

    def test_share_growth_uses_diluted_first_then_a_cover_pair(self):
        pairs = self.db.sql(f"""
            SELECT cik,a10,share_growth_method,a10_previous,a10_reason FROM (
                SELECT v.cik,{share_growth_sql()} FROM (VALUES
                    ('A',12,10,8,10,8,10),('B',NULL,10,12,10,12,10),('C',NULL,10,12,NULL,12,10)
                ) v(cik,shares_diluted,prior_diluted,shares_cover,prior_cover,shares,prior_shares)
            ) ORDER BY cik
        """).fetchall()
        self.assertAlmostEqual(pairs[0][1], .2)
        self.assertAlmostEqual(pairs[0][3], -.2)
        self.assertEqual(pairs[0][2], "diluted")
        self.assertAlmostEqual(pairs[1][1], .2)
        self.assertEqual(pairs[1][2], "cover_page_fallback")
        self.assertIsNone(pairs[2][1])
        self.assertEqual(pairs[2][4], "missing_input")

    def test_exclude_grams_keeps_other_numeric_records(self):
        self.db.execute("""
            CREATE TABLE tri_type1a AS
            SELECT 2022 AS ry,trifid,form,unit,onsite_lb
            FROM (VALUES ('a','R','Pounds',2), ('a','R','Grams',1), ('a','R','Pounds',0),
                         ('a','A',NULL,NULL),('b','R',' grams ',1),('c','R','Pounds',0))
                v(trifid,form,unit,onsite_lb);
        """)
        build_plant_measurements(self.db, exclude_grams=True)
        self.assertEqual(self.db.sql("""
            SELECT trifid,forms,form_a,onsite_lb FROM plant_year_measurements ORDER BY trifid
        """).fetchall(), [("a",4,1,2), ("b",1,0,None), ("c",1,0,0)])

    def test_floor_changes_eligibility_only_below_one_pound(self):
        self.db.execute("""
            CREATE TABLE reporting_calendar AS
            SELECT 2022 AS ry, DATE '2023-12-31' AS formation_date,
                   DATE '2024-01-01' AS hold_start, DATE '2024-12-31' AS hold_end;
            CREATE TABLE issuer_year AS
            SELECT c.ry,c.formation_date,i::VARCHAR AS cik,'26' AS sic2,'USD' AS revenue_unit,
                   CASE WHEN i=0 THEN .5 ELSE i END AS onsite_lb,
                   onsite_lb/100 AS intensity,ln(intensity) AS log_intensity,true AS valid_link,
                   true AS revenue_available_by_formation,true AS positive_pounds,
                   DATE '2023-06-01' AS revenue_filed,DATE '2023-12-01' AS availability_date,false AS fill_used
            FROM reporting_calendar c CROSS JOIN range(12) v(i);
        """)
        apply_pounds_floor(self.db)
        build_intensity(self.db, load_config(ROOT / "config/pollution.yaml"))
        self.assertEqual(self.db.sql("SELECT cik,onsite_lb FROM issuer_year WHERE under_one_pound").fetchall(), [("0", .5)])
        self.assertEqual(self.db.sql("""
            SELECT count(*),count(*) FILTER(WHERE cik='0'),count(*) FILTER(WHERE cik='1') FROM signal_m2
        """).fetchall(), [(11,0,1)])


@unittest.skipUnless(os.environ.get("POLLUTION_VERIFY_BUILD") == "1", "requires make rebuild")
class RefinementBuildTests(unittest.TestCase):
    def test_active_signals_match_phase_3b_bytes(self):
        original = json.loads((ROOT / "tests/fixtures/phase3b_signal_hashes.json").read_text())
        for name,digest in original.items():
            with self.subTest(signal=name):
                self.assertEqual(hashlib.sha256((ROOT / "outputs" / name).read_bytes()).hexdigest(), digest)

    def test_reports_contain_aggregate_fields_only(self):
        forbidden = {"cik","issuer","issuer_name","ticker","log_intensity","intensity","score","rank",
                     "score_percentile","m2_percentile","revenue","onsite_lb"}
        exports = ("c1_share_coverage", "c2_operating_coverage", "c2_tag_coverage", *POUNDS_EXPORTS, *TICKER_EXPORTS)
        for report in exports:
            with self.subTest(report=report), (ROOT / "outputs" / f"{report}.csv").open(newline="") as stream:
                self.assertFalse(forbidden.intersection(csv.DictReader(stream).fieldnames))
        bundle = ROOT / "docs/build/review_bundle_3c.md"
        if bundle.exists():
            text = bundle.read_text()
            self.assertIsNone(re.search(r"\|\s*[0-9]{10}\s*\|", text))
            self.assertIsNone(re.search(r"\|\s*(?:score_percentile|m2_percentile|log_intensity|intensity_rank)\s*\|", text))

    def test_scenario_and_feasibility_counts_reconcile(self):
        with duckdb.connect(str(ROOT / "data/build/pollution.duckdb"), read_only=True) as db:
            self.assertEqual(db.sql("""
                SELECT count(*) FROM c2_operating_coverage
                WHERE scored_with_fallback<>scored_strict+gained_pretax_interest+gained_revenue_costs+gained_scored_peer
            """).fetchall(), [(0,)])
            self.assertEqual(db.sql("""
                SELECT count(*) FROM c4_ticker_feasibility
                WHERE issuers<>with_ticker+no_ticker OR with_cached_symbol_collision>with_ticker
                      OR with_nonnational_snapshot_ticker>with_ticker
            """).fetchall(), [(0,)])
            self.assertEqual(db.sql("SELECT count(DISTINCT config_sha256) FROM c3_pounds_coverage").fetchall(), [(3,)])
