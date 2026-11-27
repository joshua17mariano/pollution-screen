"""Integration checks for the frozen audited inputs and default configuration."""

import csv
import hashlib
import json
import os
import unittest
from pathlib import Path

import duckdb

from pollution_screener.rules import config_hash, load_config
from pollution_screener.signals import assert_no_lookahead


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.environ.get("POLLUTION_VERIFY_BUILD") == "1", "requires make rebuild")
class CachedBuildTests(unittest.TestCase):
    def setUp(self):
        self.db = duckdb.connect(str(ROOT / "data/build/pollution.duckdb"), read_only=True)
        self.addCleanup(self.db.close)

    def scalar(self, sql):
        return self.db.sql(sql).fetchall()[0][0]

    def test_reconciliation_exact_counts(self):
        # Counts have zero tolerance. Pound totals are not used as count tolerances.
        self.assertEqual(self.scalar("SELECT count(*) FROM load_reconciliation WHERE difference<>0"), 0)
        self.assertEqual(self.db.sql("""
            SELECT issuers,issuer_years,issuers_revenue_and_positive,issuer_years_revenue_and_positive
            FROM panel_scenarios WHERE scenario='phase2e_diagnostic'
        """).fetchall(), [(827, 8136, 730, 6716)])
        self.assertEqual(self.db.sql("""
            SELECT issuers,issuer_years,issuers_revenue_and_positive,issuer_years_revenue_and_positive
            FROM panel_scenarios WHERE scenario='build' AND lower_offset=0 AND fill_enabled
        """).fetchall(), [(816, 8211, 726, 6807)])

    def test_active_link_integrity_and_r3_panel(self):
        self.assertEqual(self.scalar("""
            SELECT count(*) FROM plant_company_links l JOIN issuer_master i USING(cik)
            WHERE NOT coalesce(l.ry BETWEEN i.first_10k_year AND i.last_10k_year,false)
        """), 0)
        self.assertEqual(self.scalar("""
            SELECT count(*) FROM plant_company_links WHERE (ambiguous AND cik IS NOT NULL)
               OR (fill_used AND (ry<2021 OR parent_source IS DISTINCT FROM 'type1a_reported_fill'))
               OR (parent_source='type1a_reported_fill' AND NOT fill_used)
        """), 0)
        self.assertEqual(self.scalar("SELECT count(*) FROM approved_aliases"), 0)
        self.assertEqual(self.scalar("SELECT count(*) FROM alias_ledger"), 15)
        self.assertEqual(self.scalar("""
            SELECT count(*) FROM (
                SELECT p.cik,p.ry FROM issuer_year p
                LEFT JOIN (SELECT cik,ry,count(*) n FROM plant_company_links WHERE NOT ambiguous AND cik IS NOT NULL GROUP BY ALL) a USING(cik,ry)
                WHERE a.n IS DISTINCT FROM p.plant_count
            )
        """), 0)

    def test_housekeeping_report_sizes(self):
        for name, count in (
            ("ambiguity_dropped_issuers", 16),
            ("ambiguity_parent_counts", 21),
            ("companyfacts_gaps", 600),
            ("companyfacts_requests", 14),
            ("unrecognized_tri_units", 3),
        ):
            with self.subTest(report=name), (ROOT / "outputs" / f"{name}.csv").open() as stream:
                self.assertEqual(sum(1 for _ in csv.DictReader(stream)), count)

    def test_companyfacts_http_404_gaps_match_cached_request_log(self):
        with (ROOT / "outputs/companyfacts_requests.csv").open(newline="") as stream:
            expected = {row["cik"] for row in csv.DictReader(stream) if row["http_status"] == "404"}
        self.assertEqual(len(expected), 14)
        actual = self.db.sql("""
            SELECT cik FROM sec_revenue_cache_gaps WHERE status='no Company Facts at the SEC (HTTP 404)'
        """).fetchall()
        self.assertEqual({cik for (cik,) in actual}, expected)
        self.assertEqual(self.scalar("SELECT count(*) FROM sec_revenue_cache_gaps WHERE status='NOT VERIFIED'"), 586)

    def test_release_units_and_form_a(self):
        self.assertEqual(self.scalar("SELECT count(*) FROM tri_type1a WHERE form='A' AND onsite_lb IS NOT NULL"), 0)
        self.assertEqual(self.db.sql("""
            SELECT count(*),count(onsite_lb) FROM tri_type1a WHERE conversion_status='unverified unit'
        """).fetchall(), [(3, 0)])
        self.assertGreater(self.scalar("SELECT count(*) FROM tri_type1a WHERE form='R' AND onsite_lb=0"), 0)

    def test_no_lookahead_and_hash_metadata(self):
        assert_no_lookahead(self.db)
        self.assertEqual(self.scalar("SELECT count(*) FROM reporting_calendar WHERE availability_date>=formation_date"), 0)
        self.assertEqual(self.scalar("SELECT count(DISTINCT formation_date) FROM signal_formation_counts"), 15)
        self.assertEqual(self.scalar("SELECT count(*) FROM signal_formation_counts"), 60)
        self.assertGreater(self.scalar("SELECT min(rows_by_signal) FROM (SELECT sum(rows) AS rows_by_signal FROM signal_formation_counts GROUP BY signal,m4_entry_lag_days)"), 0)
        digest = config_hash(load_config(ROOT / "config/pollution.yaml"))
        self.assertEqual(self.db.sql("SELECT DISTINCT comment FROM duckdb_tables() WHERE schema_name='main'").fetchall(),
                         [("config_sha256=" + digest,)])
        metadata = json.loads((ROOT / "outputs/table_metadata.json").read_text())
        self.assertEqual(metadata["config_sha256"], digest)
        for path in (ROOT / "outputs").glob("*.csv"):
            if path.name in metadata["csv_tables"]:
                self.assertEqual(metadata["csv_tables"][path.name], digest)
            else:
                with path.open() as stream:
                    rows = csv.DictReader(stream)
                    self.assertIn("config_sha256", rows.fieldnames)
                    for row in rows:
                        self.assertRegex(row["config_sha256"], r"^[0-9a-f]{64}$")

    def test_signal_holding_periods(self):
        for table in ("signal_m2", "signal_m3", "signal_m4"):
            with self.subTest(signal=table):
                self.assertEqual(self.scalar(f"""
                    SELECT count(*) FROM {table} WHERE hold_start IS NULL OR hold_end IS NULL
                        OR hold_start<=formation_date OR hold_start<>make_date(ry+2,1,1)
                        OR hold_end<>make_date(ry+2,12,31)
                """), 0)

    @unittest.skipUnless(os.environ.get("POLLUTION_REPLAY_OUTPUTS"), "requires a second independent rebuild")
    def test_rebuild_output_hashes(self):
        output = ROOT / "outputs"
        replay = Path(os.environ["POLLUTION_REPLAY_OUTPUTS"])
        metadata = json.loads((output / "table_metadata.json").read_text())
        for name in sorted([*metadata["csv_tables"], "table_metadata.json"]):
            with self.subTest(file=name):
                self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(),
                                 hashlib.sha256((replay / name).read_bytes()).hexdigest())
