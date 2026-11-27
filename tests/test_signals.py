import json
import math
import tempfile
import unittest
from pathlib import Path

import duckdb

from pollution_screener.rules import load_config
from pollution_screener.signals import (
    assert_no_lookahead,
    build_enforcement,
    build_intensity,
    build_same_plant,
)


ROOT = Path(__file__).resolve().parents[1]


class SignalRuleTests(unittest.TestCase):
    def setUp(self):
        self.db = duckdb.connect()
        self.addCleanup(self.db.close)
        self.config = load_config(ROOT / "config/pollution.yaml")

    def test_broken_fixture_fails_lookahead_check(self):
        self.db.execute((ROOT / "tests/fixtures/lookahead.sql").read_text())
        with self.assertRaisesRegex(ValueError, "signal_m2"):
            assert_no_lookahead(self.db)

    def test_every_signal_rejects_inputs_available_at_formation(self):
        tables = ("signal_m2", "signal_m3", "signal_m4")
        for table in tables:
            self.db.execute(f"CREATE TABLE {table}(formation_date DATE, latest_input_date DATE)")
            self.db.execute(f"INSERT INTO {table} VALUES ('2021-12-31','2021-12-30')")
        assert_no_lookahead(self.db)
        for table in tables:
            with self.subTest(signal=table):
                self.db.execute(f"UPDATE {table} SET latest_input_date=formation_date")
                with self.assertRaisesRegex(ValueError, table):
                    assert_no_lookahead(self.db)
                self.db.execute(f"UPDATE {table} SET latest_input_date=formation_date-1")

    def test_november_30_configuration_is_rejected(self):
        self.config["availability"]["formation_month_day"] = "11-30"
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "early_formation.yaml"
            path.write_text(json.dumps(self.config))
            with self.assertRaisesRegex(ValueError, "strictly after TRI availability"):
                load_config(path)

    def test_m2_grouping_and_dates(self):
        self.db.execute("""
            CREATE TABLE reporting_calendar AS
            SELECT 2020 AS ry, DATE '2021-12-31' AS formation_date,
                   DATE '2022-01-01' AS hold_start, DATE '2022-12-31' AS hold_end;
            CREATE TABLE issuer_year AS
            SELECT 2020 AS ry, DATE '2021-12-31' AS formation_date, lpad(i::VARCHAR, 10, '0') AS cik,
                   CASE WHEN i<10 THEN '10' WHEN i<22 THEN '20' ELSE '30' END AS sic2,
                   i::DOUBLE AS log_intensity, true AS valid_link, true AS revenue_available_by_formation,
                   true AS positive_pounds, 'USD' AS revenue_unit,
                   CASE WHEN i<22 THEN DATE '2021-12-01' ELSE DATE '2021-12-31' END AS availability_date,
                   DATE '2021-03-20' AS revenue_filed, false AS fill_used FROM range(34) AS r(i)
        """)
        build_intensity(self.db, self.config)
        self.assertEqual(self.db.sql("""
            SELECT sic2,count(*),max(group_bucket) FROM signal_m2 GROUP BY sic2 ORDER BY sic2
        """).fetchall(), [("10", 10, 2), ("20", 12, 3)])
        self.assertEqual(self.db.sql("""
            SELECT sic2,eligible_issuers FROM m2_groups_excluded
        """).fetchall(), [("30", 0)])
        self.assertEqual(self.db.sql("SELECT min(intensity_rank),max(intensity_rank) FROM signal_m2").fetchall(), [(1, 12)])

    def test_m3_fixed_cohort_with_history(self):
        self.db.execute("""
            CREATE TABLE reporting_calendar AS
            SELECT ry::INTEGER AS ry, make_date(ry+1,12,31) AS formation_date,
                   make_date(ry+1,12,1) AS availability_date,
                   make_date(ry+2,1,1) AS hold_start, make_date(ry+2,12,31) AS hold_end FROM range(2010,2020) r(ry);
            CREATE TABLE plant_year_measurements AS
            SELECT ry, i::VARCHAR AS trifid, CASE WHEN ry>=2017 THEN 2 ELSE 1 END::DECIMAL(30,9) AS onsite_lb
            FROM reporting_calendar CROSS JOIN range(4) r(i);
            CREATE TABLE plant_company_links AS
            SELECT ry,trifid,CASE WHEN trifid='3' AND ry=2017 THEN 'B' ELSE 'A' END AS cik,
                   ry=2019 AND trifid='0' AS fill_used FROM plant_year_measurements;
            CREATE TABLE issuer_master AS SELECT 'A' AS cik, '28' AS sic2;
        """)
        build_same_plant(self.db, self.config)
        rows = self.db.sql("""
            SELECT ry,qualifying_plants,log_change,fill_used,latest_input_date<formation_date FROM signal_m3
        """).fetchall()
        self.assertEqual(len(rows), 1)
        ry, plants, change, fill, safe = rows[0]
        self.assertEqual((ry, plants, fill, safe), (2019, 3, True, True))
        self.assertAlmostEqual(change, math.log(2))

    def setup_m4(self):
        self.db.execute("""
            CREATE TABLE reporting_calendar(ry INTEGER, formation_date DATE, availability_date DATE, hold_start DATE, hold_end DATE);
            INSERT INTO reporting_calendar VALUES (2018,'2019-12-31','2019-12-01','2020-01-01','2020-12-31'),
                (2019,'2020-12-31','2020-12-01','2021-01-01','2021-12-31'),
                (2020,'2021-12-31','2021-12-01','2022-01-01','2022-12-31');
            CREATE TABLE plant_company_links(ry INTEGER,trifid VARCHAR,cik VARCHAR,fill_used BOOLEAN);
            INSERT INTO plant_company_links VALUES (2018,'a','old',false),(2019,'a','new',true),
                (2019,'b','new',false),(2018,'c','old',false),(2019,'c',NULL,false);
            CREATE TABLE issuer_master(cik VARCHAR,sic2 VARCHAR);
            INSERT INTO issuer_master VALUES ('old','28'),('new','28');
            CREATE TABLE echo_cases(activity_id VARCHAR,case_number VARCHAR);
            INSERT INTO echo_cases VALUES ('1','A'),('2','B');
            CREATE TABLE echo_conclusions(activity_id VARCHAR,case_number VARCHAR,
                settlement_lodged_date VARCHAR,settlement_entered_date VARCHAR);
            INSERT INTO echo_conclusions VALUES ('1','A','03/01/2020','04/01/2020'),('2','B',NULL,'04/01/2020');
            CREATE TABLE echo_milestones(activity_id VARCHAR,case_number VARCHAR,
                sub_activity_type_code VARCHAR,actual_date VARCHAR);
            INSERT INTO echo_milestones VALUES ('1','A','CMF','01/05/2020'),('1','A','CPOA','02/01/2020');
            CREATE TABLE echo_penalties(activity_id VARCHAR,case_number VARCHAR,fed_penalty VARCHAR,st_lcl_penalty VARCHAR);
            INSERT INTO echo_penalties VALUES ('1','A','9000','1000');
            CREATE TABLE echo_facilities(activity_id VARCHAR,case_number VARCHAR,registry_id VARCHAR);
            INSERT INTO echo_facilities VALUES ('1','A','reg1'),('2','B','reg2');
            CREATE TABLE frs_tris(registry_id VARCHAR,trifid VARCHAR);
            INSERT INTO frs_tris VALUES ('reg1','a'),('reg1','b'),('reg2','c');
        """)
    def test_m4_latest_prior_link_snapshot_and_distinct_case(self):
        self.setup_m4()
        with self.assertWarnsRegex(UserWarning, "Historical case entry timing is NOT VERIFIED"):
            build_enforcement(self.db, self.config)
        rows = self.db.sql("""
            SELECT ry,cik,date_definition,penalty_band,cases,fill_used FROM signal_m4 WHERE m4_entry_lag_days=0
            ORDER BY date_definition,ry
        """).fetchall()
        self.assertEqual(rows, [
            (ry, "new", definition, "10000 to under 100000", 1, True)
            for definition in ("complaint filed", "settlement entered", "settlement lodged")
            for ry in (2019, 2020)
        ])


    def test_m4_availability_uses_event_date_and_configured_lag(self):
        self.setup_m4()
        self.db.execute("""
            INSERT INTO echo_cases VALUES ('3','C');
            INSERT INTO echo_conclusions VALUES ('3','C',NULL,'10/02/2020');
            INSERT INTO echo_facilities VALUES ('3','C','reg1');
        """)
        self.config["signals"]["m4_entry_lag_days"] = 1
        with self.assertWarns(UserWarning):
            build_enforcement(self.db, self.config)
        self.assertEqual(self.db.sql("""
            SELECT ry,m4_entry_lag_days,case_available_date-event_date,cast(snapshot_date AS VARCHAR)
            FROM m4_case_formation WHERE case_number='C' ORDER BY ry,m4_entry_lag_days
        """).fetchall(), [
            (2019, 1, 1, "2026-11-25"),
            (2020, 1, 1, "2026-11-25"),
            (2020, 90, 90, "2026-11-25"),
        ])
