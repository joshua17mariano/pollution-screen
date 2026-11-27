"""Check cached financial timing, calculations, and report boundaries."""

import csv
import os
import re
import unittest
from pathlib import Path

import duckdb

from pollution_screener.altman import ALTMAN_EXPORTS, build_altman
from pollution_screener.diagnostics import DIAGNOSTIC_EXPORTS
from pollution_screener.financial import FINANCIAL_EXPORTS, build_financial_inputs
from pollution_screener.scoring import SCORE_EXPORTS, build_metrics, build_scores_from_comparison
from pollution_screener.survivorship import EXIT_EXPORTS


ROOT = Path(__file__).resolve().parents[1]


class FinancialRuleTests(unittest.TestCase):
    def setUp(self):
        self.db = duckdb.connect()
        self.addCleanup(self.db.close)

    def prepare_facts(self):
        self.db.execute("""
            CREATE TABLE reporting_calendar(ry INTEGER,formation_date DATE);
            INSERT INTO reporting_calendar VALUES (2020,'2021-12-31'), (2021,'2022-12-31');
            CREATE TABLE sec_annual_filings(cik VARCHAR,accession VARCHAR,form VARCHAR,filed DATE,report_date DATE);
            CREATE TABLE financial_observations(
                cik VARCHAR,field VARCHAR,taxonomy VARCHAR,tag VARCHAR,tag_priority INTEGER,unit VARCHAR,
                value DOUBLE,accession VARCHAR,form VARCHAR,filed DATE,period_start DATE,observation_end DATE
            );
        """)

    def fact(self, field, tag, value, accession="original", day="2021-03-01", form="10-K", start=None,
             end="2020-12-31", unit="USD", taxonomy="us-gaap"):
        self.db.execute("INSERT INTO financial_observations VALUES ('A',?,?,?,0,?,?,?,?,?,?,?)",
                        [field, taxonomy, tag, unit, value, accession, form, day, start, end])

    def test_restatement_only_enters_after_its_own_filing(self):
        self.prepare_facts()
        self.fact("revenue", "Revenues", 100, start="2020-01-01")
        self.fact("revenue", "Revenues", 105, "cutoff", "2021-12-31", "10-K/A", start="2020-01-01")
        self.fact("revenue", "Revenues", 110, "restated", "2022-01-01", "10-K/A", start="2020-01-01")
        build_financial_inputs(self.db)
        self.assertEqual(self.db.sql("""
            SELECT ry,value,accession FROM financial_inputs WHERE field='revenue' ORDER BY ry
        """).fetchall(), [(2020, 105, "cutoff"), (2021, 110, "restated")])

    def test_liability_derivations_and_share_fallback_are_flagged(self):
        self.prepare_facts()
        self.db.execute("INSERT INTO sec_annual_filings VALUES ('A','original','10-K','2021-03-01','2020-12-31')")
        self.fact("assets", "Assets", 200)
        self.fact("equity", "StockholdersEquity", 125)
        self.fact("current_liabilities", "LiabilitiesCurrent", 15)
        self.fact("noncurrent_liabilities", "LiabilitiesNoncurrent", 40, "other_filing")
        self.fact("diluted_shares", "WeightedAverageNumberOfDilutedSharesOutstanding", 9,
                  start="2020-01-01", unit="shares")
        build_financial_inputs(self.db)
        self.assertEqual(self.db.sql("""
            SELECT field,value,derivation,derived_liabilities,fallback_shares FROM financial_inputs
            WHERE ry=2020 AND field IN ('liabilities','shares') ORDER BY field
        """).fetchall(), [
            ("liabilities", 75, "assets_minus_equity", True, False),
            ("shares", 9, "reported", False, True),
        ])
        self.db.execute("DROP TABLE financial_inputs; DROP TABLE financial_candidates; DROP TABLE financial_share_cover_status")
        self.fact("noncurrent_liabilities", "LiabilitiesNoncurrent", 40)
        build_financial_inputs(self.db)
        self.assertEqual(self.db.sql("""
            SELECT value,derivation FROM financial_inputs WHERE ry=2020 AND field='liabilities'
        """).fetchall(), [(55, "sum_components")])

    def test_score_orients_liabilities_and_shares_and_requires_six_metrics(self):
        self.db.execute("""
            CREATE TABLE financial_metrics AS
            SELECT 2020 ry,DATE '2021-12-31' formation_date,cik,a5,a6,a7,a8,a9,a10
            FROM (VALUES ('A',1,1,1,1,1,1),('B',2,2,2,2,2,3),('C',3,3,3,2,3,2),('D',4,4,4,4,NULL,4))
                v(cik,a5,a6,a7,a8,a9,a10);
            CREATE TABLE financial_comparison AS
            SELECT ry,formation_date,'primary' grouping,'SIC:26' group_key,cik,true fill_enabled,'g' grouping_sha256
            FROM financial_metrics;
            CREATE TABLE issuer_master AS SELECT cik,cik AS issuer FROM financial_metrics;
            CREATE TABLE financial_score_scenarios AS SELECT 'g' grouping_sha256,'s' config_sha256;
        """)
        build_scores_from_comparison(self.db)
        results = self.db.sql("""
            SELECT cik,a8_percentile,a10_percentile,score,score_equal_metric,score_without_growth
            FROM financial_score ORDER BY cik
        """).fetchall()
        self.assertEqual([row[:3] for row in results], [("A", 1, 1), ("B", .25, 0), ("C", .25, .5)])
        self.assertAlmostEqual(results[0][3], .4)
        self.assertAlmostEqual(results[0][4], 1 / 3)
        self.assertAlmostEqual(results[0][5], .5)

    def test_operating_fallback_is_flagged_and_yields_to_reported_income(self):
        self.prepare_facts()
        self.db.execute("INSERT INTO reporting_calendar VALUES (2022,'2023-12-31')")
        for year in (2020, 2021, 2022):
            common = {
                "accession": str(year), "day": f"{year+1}-03-01",
                "start": f"{year}-01-01", "end": f"{year}-12-31",
            }
            self.fact("revenue", "Revenues", 100, **common)
            self.fact("costs_expenses", "CostsAndExpenses", 80, **common)
            if year < 2022:
                self.fact("pretax_income",
                          "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                          10, **common)
                self.fact("interest_expense", "InterestExpense", 5, **common)
            if year == 2020:
                self.fact("operating_income", "OperatingIncomeLoss", 30, **common)
        build_financial_inputs(self.db)
        build_metrics(self.db)
        self.assertEqual(self.db.sql("""
            SELECT ry,a6,a6_strict,operating_income_derived,operating_income_rule
            FROM financial_metrics ORDER BY ry
        """).fetchall(), [
            (2020,.30,.30,False,"reported"),
            (2021,.15,None,True,"pretax_plus_interest"),
            (2022,.20,None,True,"revenue_minus_costs"),
        ])

    def test_altman_matches_hand_calculation(self):
        self.db.execute("""
            CREATE TABLE financial_inputs AS
            SELECT 2020 ry,2020 fiscal_year,'A' cik,DATE '2021-12-31' formation_date,
                   DATE '2021-02-01' availability_date,DATE '2020-12-31' period_end,false derived_liabilities,
                   field,value
            FROM (VALUES ('current_assets',80),('current_liabilities',30),('assets',200),
                         ('retained_earnings',40),('operating_income',20),('altman_equity',100),('liabilities',100))
                 v(field,value);
        """)
        build_altman(self.db)
        result = self.db.sql("SELECT x1,x2,x3,x4,zdp FROM altman_zdp").fetchall()[0]
        self.assertEqual(result[:4], (.25, .2, .1, 1))
        self.assertAlmostEqual(result[4], 4.014)


@unittest.skipUnless(os.environ.get("POLLUTION_VERIFY_BUILD") == "1", "requires make rebuild")
class FinancialBuildTests(unittest.TestCase):
    def test_financial_availability_and_no_fill_sources(self):
        with duckdb.connect(str(ROOT / "data/build/pollution.duckdb"), read_only=True) as db:
            for table in ("financial_inputs", "financial_score", "altman_zdp"):
                for dt in ("availability_date",):
                    with self.subTest(table=table):
                        self.assertEqual(db.sql(f"""
                            SELECT count(*) FROM {table} WHERE {dt} IS NULL OR {dt}>formation_date
                        """).fetchall(), [(0,)])
            self.assertEqual(db.sql("""
                SELECT count(*) FROM alternate_fill.plant_company_links WHERE fill_used
                    OR (parent_source IS NOT NULL AND parent_source<>'type4_submitted')
            """).fetchall(), [(0,)])
            self.assertEqual(db.sql("SELECT count(*) FROM alternate_fill.issuer_year WHERE fill_used").fetchall(), [(0,)])
            self.assertEqual(db.sql("""
                SELECT count(*) FROM financial_score
                WHERE a5 IS NULL OR a6 IS NULL OR a7 IS NULL OR a8 IS NULL OR a9 IS NULL OR a10 IS NULL
            """).fetchall(), [(0,)])
            self.assertEqual(db.sql("""
                SELECT count(*) FROM t5_exited WHERE formation_date>latest_10k OR latest_10k>=DATE '2024-01-01'
            """).fetchall(), [(0,)])

    def test_reports_and_bundle_keep_issuer_values_private(self):
        forbidden = {"cik", "issuer", "log_intensity", "intensity", "score", "score_percentile", "m2_percentile", "zdp"}
        for table in (*FINANCIAL_EXPORTS, *SCORE_EXPORTS, *ALTMAN_EXPORTS, *DIAGNOSTIC_EXPORTS, *EXIT_EXPORTS,
                      "b1_fill_counts"):
            with self.subTest(table=table), (ROOT / "outputs" / f"{table}.csv").open() as stream:
                self.assertFalse(forbidden.intersection(csv.DictReader(stream).fieldnames))
        bundle_path = ROOT / "docs/build/review_bundle_3b.md"
        if bundle_path.exists():
            text = bundle_path.read_text()
            sections = re.split(r"(?m)^## ", text)
            diagnostic = next(section for section in sections if section.startswith("B5."))
            cik_cell = r"\|\s*[0-9]{10}\s*\|"
            self.assertLessEqual(len(re.findall(cik_cell, diagnostic)), 5)
            for section in sections:
                if section != diagnostic:
                    self.assertIsNone(re.search(cik_cell, section))
                    self.assertIsNone(re.search(r"\|\s*(?:score_percentile|m2_percentile|log_intensity|intensity_rank)\s*\|", section))
