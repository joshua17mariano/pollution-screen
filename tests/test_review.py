"""Focused checks for the review scenarios."""

import csv
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

import duckdb

from pollution_screener.loaders import attach_metadata
from pollution_screener.panel import apply_currency_policy
from pollution_screener.review import (
    REVIEW_EXPORTS,
    build_review_groups,
    report_currency,
    review_hash,
)
from pollution_screener.rules import load_config
from pollution_screener.signals import build_intensity, build_same_plant


ROOT = Path(__file__).resolve().parents[1]


class ReviewRuleTests(unittest.TestCase):
    def setUp(self):
        self.db = duckdb.connect()
        self.addCleanup(self.db.close)
        self.config = load_config(ROOT / "config/pollution.yaml")

    def test_usd_only_excludes_non_usd_intensity(self):
        self.db.execute("""
            CREATE TABLE reporting_calendar AS
            SELECT 2022 AS ry, DATE '2023-12-31' AS formation_date,
                   DATE '2024-01-01' AS hold_start,DATE '2024-12-31' AS hold_end;
            CREATE TABLE issuer_year AS
            SELECT c.ry,c.formation_date, i::VARCHAR AS cik,'10' AS sic2,
                   CASE WHEN i=10 THEN 'CAD' ELSE 'USD' END AS revenue_unit,
                   1 AS revenue, i+1 AS intensity, ln(i+1) AS log_intensity,
                   true AS valid_link, true AS positive_pounds, true AS revenue_available_by_formation,
                   DATE '2023-06-01' AS revenue_filed, DATE '2023-12-01' AS availability_date,false AS fill_used
            FROM reporting_calendar c CROSS JOIN range(11) t(i);
        """)
        apply_currency_policy(self.db, self.config["usd_only"])
        build_intensity(self.db, self.config)
        report_currency(self.db, self.config)
        self.assertEqual(self.db.sql("""
            SELECT revenue_unit,revenue_non_usd,intensity,log_intensity FROM issuer_year WHERE cik='10'
        """).fetchall(), [("CAD", True, None, None)])
        self.assertEqual(self.db.sql("SELECT count(*) FROM signal_m2").fetchall()[0], (10,))
        self.assertEqual(self.db.sql("""
            SELECT usd_only,eligible_issuers FROM s1_currency_eligibility ORDER BY usd_only
        """).fetchall(), [(False, 11), (True, 10)])

    def test_division_merging_respects_boundaries_and_keeps_large_groups(self):
        self.db.execute("""
            CREATE TABLE m2_group_coverage AS
            SELECT 2022 AS ry,DATE '2023-12-31' AS formation_date,sic2,eligible_issuers
            FROM (VALUES ('10',6),('12',6),('13',10),('15',5),('16',4),('99',2)) g(sic2,eligible_issuers);
            CREATE TABLE issuer_year AS
            SELECT g.ry,g.formation_date,sic2,sic2||i AS cik,ln(i+1) AS log_intensity,
                   true AS valid_link,true AS positive_pounds,true AS revenue_available_by_formation,
                   DATE '2023-12-01' AS availability_date
            FROM m2_group_coverage g CROSS JOIN LATERAL range(g.eligible_issuers) r(i);
            CREATE TABLE signal_m2 AS
            SELECT ry,formation_date,sic2,cik,log_intensity,10 AS group_size,'half' AS group_partition,
                   ntile(2) OVER (ORDER BY log_intensity,cik) AS group_bucket
            FROM issuer_year WHERE sic2='13';
            CREATE TABLE m2_formation_summary AS
            SELECT ry,formation_date,sum(eligible_issuers) AS eligible_issuers FROM m2_group_coverage GROUP BY ALL;
        """)
        build_review_groups(self.db, self.config)
        self.assertEqual(self.db.sql("""
            SELECT division,group_size,used,components FROM s2_merged_groups ORDER BY division
        """).fetchall(), [("B", 12, True, "10=6 12=6"), ("C", 9, False, "15=5 16=4")])
        self.assertEqual(self.db.sql("""
            SELECT group_key,count(*) FROM m2_review_membership WHERE grouping='division_merge'
            GROUP BY group_key ORDER BY group_key
        """).fetchall(), [("DIV:B", 12), ("SIC:13", 10)])

    def test_relaxed_m3_requires_each_year_and_same_issuer(self):
        self.db.execute("""
            CREATE TABLE reporting_calendar AS
            SELECT ry::INTEGER AS ry,make_date(ry+1,12,31) AS formation_date,
                   make_date(ry+1,12,1) AS availability_date,
                   make_date(ry+2,1,1) AS hold_start,make_date(ry+2,12,31) AS hold_end
            FROM range(2010,2017) r(ry);
            CREATE TABLE plant_year_measurements AS
            SELECT ry,i::VARCHAR AS trifid,1::DECIMAL(30,9) AS onsite_lb
            FROM reporting_calendar CROSS JOIN range(5) r(i)
            WHERE NOT (ry=2013 AND i=3);
            CREATE TABLE plant_company_links AS
            SELECT ry,trifid,CASE WHEN ry=2013 AND trifid='4' THEN 'B' ELSE 'A' END AS cik,
                   false AS fill_used FROM plant_year_measurements;
            CREATE TABLE issuer_master AS SELECT 'A' AS cik,'10' AS sic2;
        """)
        build_same_plant(self.db, self.config)
        build_same_plant(self.db, self.config, relaxed=True, active=False)
        self.assertEqual(self.db.sql("SELECT count(*) FROM signal_m3").fetchall()[0], (0,))
        self.assertEqual(self.db.sql("""
            SELECT trifid FROM m3_qualified_plants_relaxed WHERE formation_ry=2016 ORDER BY trifid
        """).fetchall(), [("0",), ("1",), ("2",)])
        self.assertEqual(self.db.sql("""
            SELECT qualifying_plants FROM signal_m3_relaxed WHERE ry=2016
        """).fetchall(), [(3,)])

    def test_metadata_omits_temporary_scenario_inputs(self):
        self.db.execute("""
            CREATE TABLE exported(i INTEGER);
            CREATE TEMP TABLE scenario_inputs(i INTEGER);
            CREATE TEMP VIEW scenario_view AS SELECT i FROM scenario_inputs;
        """)
        self.assertEqual(attach_metadata(self.db, self.config)["database_tables"], ["exported"])

    def test_scenario_hashes_are_stable_and_distinct(self):
        cases = [
            {"signal": "M2", "grouping": grouping, "usd_only": usd_only}
            for grouping in ("primary", "division_merge") for usd_only in (False, True)
        ] + [
            {"signal": "M3", "m3_scenario": scenario, "minimum_history": history}
            for scenario, history in (("strict", 10), ("relaxed", 6))
        ] + [{"signal": "M4", "m4_entry_lag_days": lag} for lag in (0, 90)]
        hashes = [review_hash(self.config, **case) for case in cases]
        self.assertEqual(len(set(hashes)), len(cases))
        self.assertEqual(hashes[0], review_hash(self.config, **dict(reversed(list(cases[0].items())))))


@unittest.skipUnless(os.environ.get("POLLUTION_VERIFY_BUILD") == "1", "requires make rebuild")
class ReviewBuildTests(unittest.TestCase):
    def test_review_exports_contain_only_aggregate_data(self):
        forbidden = {"cik", "issuer", "issuer_name", "trifid", "intensity", "log_intensity",
                     "intensity_rank", "log_change", "revenue", "revenue_accession"}
        for table in REVIEW_EXPORTS:
            with self.subTest(report=table), (ROOT / "outputs" / f"{table}.csv").open(newline="") as stream:
                rows = csv.DictReader(stream)
                self.assertFalse(forbidden.intersection(rows.fieldnames))
                self.assertIn("config_sha256", rows.fieldnames)
                for row in rows:
                    self.assertRegex(row["config_sha256"], r"^[0-9a-f]{64}$")

    @unittest.skipUnless(os.environ.get("POLLUTION_F6_OUTPUTS"), "requires a pre-review compatibility rebuild")
    def test_pre_review_outputs_are_byte_identical(self):
        replay = Path(os.environ["POLLUTION_F6_OUTPUTS"])
        expected = json.loads((ROOT / "tests/fixtures/f6_output_hashes.json").read_text())
        for name, digest in expected.items():
            with self.subTest(file=name):
                self.assertEqual(hashlib.sha256((replay / name).read_bytes()).hexdigest(), digest)
        for name in ("signal_m2.csv", "signal_m4.csv"):
            with self.subTest(active_signal=name):
                active = ROOT / "outputs" / name
                self.assertEqual(hashlib.sha256(active.read_bytes()).hexdigest(), expected[name])
        with tempfile.TemporaryDirectory() as tmp, duckdb.connect(
            str(ROOT / "data/build/pollution.duckdb"), read_only=True
        ) as db:
            strict = Path(tmp) / "strict.csv"
            db.execute("COPY (SELECT * FROM signal_m3_strict ORDER BY formation_date,sic2,cik) TO ? (HEADER)",
                       [str(strict)])
            self.assertEqual(hashlib.sha256(strict.read_bytes()).hexdigest(), expected["signal_m3.csv"])

    def test_coverage_and_signal_scenarios_reconcile(self):
        with duckdb.connect(str(ROOT / "data/build/pollution.duckdb"), read_only=True) as db:
            self.assertEqual(db.sql("""
                SELECT count(*) FROM s1_currency_eligibility r JOIN m2_formation_summary m USING(ry)
                WHERE r.usd_only AND r.eligible_issuers<>m.eligible_issuers
            """).fetchall()[0], (0,))
            self.assertEqual(db.sql("""
                SELECT count(*) FROM s5_screen_population
                WHERE highest_bucket_issuers+retained_issuers<>comparison_issuers
                   OR comparison_issuers+issuers_outside_used_groups<>eligible_issuers
            """).fetchall()[0], (0,))
            self.assertEqual(db.sql("""
                SELECT count(*) FROM s6_enforcement_comparison
                WHERE issuers_with_case+issuers_without_case<>comparison_issuers
            """).fetchall()[0], (0,))
            self.assertEqual(db.sql("""
                SELECT count(DISTINCT config_sha256) FROM (
                    SELECT config_sha256 FROM s1_currency_eligibility
                    UNION SELECT config_sha256 FROM s2_grouping_summary
                    UNION SELECT config_sha256 FROM s3_m3_coverage
                    UNION SELECT config_sha256 FROM s6_enforcement_comparison
                )
            """).fetchall()[0], (9,))
