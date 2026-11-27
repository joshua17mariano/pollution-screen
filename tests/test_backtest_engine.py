"""Validate the locked decision, HAC calendar and aggregate replay."""

import csv
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import duckdb
import numpy as np

from pollution_screener.backtest.engine import run_real
from pollution_screener.backtest.lock import LockError
from pollution_screener.backtest.regression import holm, locked_decision, newey_west
from pollution_screener.backtest.synthetic import run_synthetic
from pollution_screener.backtest.universe import build_total_release_measurements, scenario_grid


ROOT = Path(__file__).resolve().parents[1]


class BacktestEngineTests(unittest.TestCase):
    def test_newey_west_uses_calendar_lags_across_gaps(self):
        y = np.array([1.,2.,5.,3.])
        x = np.ones((4,1))
        periods = [date(2021,m,1) for m in (1,2,4,5)]
        beta, variance, residual = newey_west(y, x, periods, lags=1)
        expected = (residual @ residual + residual[0]*residual[1]+residual[2]*residual[3]) / 16 * (4/3)
        self.assertAlmostEqual(beta[0], 2.75)
        self.assertAlmostEqual(variance[0, 0], expected)

    def test_locked_margin_is_strict_and_holm_is_monotone(self):
        lock = {"margin_annual_percent": -2.5, "reference_annual_percent": -1.5}
        self.assertEqual(locked_decision(-2.5,-1.5,lock), (False,False))
        self.assertEqual(locked_decision(-2.49,-1.6,lock), (True,True))
        self.assertEqual(holm({"T2":.01,"T3":.04,"T4":.03}), {"T2":.03,"T3":.06,"T4":.06})

    def test_real_entry_checks_lock_before_opening_data(self):
        with tempfile.TemporaryDirectory() as tmp, patch("pollution_screener.backtest.locked_inputs.attach_pollution") as attach:
            root = Path(tmp)
            with self.assertRaises(LockError):
                run_real(root, root/"unopened.duckdb", root/"unwritten")
            attach.assert_not_called()

    def test_release_sensitivity_adds_disposal_using_observed_units(self):
        with duckdb.connect() as db:
            db.execute("""
                CREATE TABLE tri_type1a AS SELECT 2010 ry,trifid,form,unit,onsite_lb,offsite_disposal_raw
                FROM (VALUES ('a','R','Pounds',2,'3'),('a','R','Grams',1,'453.59237'),
                             ('a','A','Pounds',NULL,'0'),('b','R','Pounds',4,'NA')) v(
                             trifid,form,unit,onsite_lb,offsite_disposal_raw);
            """)
            build_total_release_measurements(db, 453.59237)
            self.assertEqual(db.sql("""
                SELECT trifid,onsite_lb FROM plant_year_measurements ORDER BY trifid
            """).fetchall(), [("a",7),("b",None)])

    def test_every_robustness_scenario_has_a_no_fill_pair(self):
        pairs = scenario_grid()
        self.assertEqual(len(pairs), 30)
        for yes,no in zip(pairs[::2],pairs[1::2]):
            self.assertTrue(yes.fill)
            self.assertFalse(no.fill)
            self.assertEqual(no.name, yes.name+"_no_fill")

    def test_two_cache_free_synthetic_rebuilds_are_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copyfile(ROOT/"lock.yaml",root/"lock.yaml")
            runs = (root/"original", root/"replay")
            for output in runs:
                run_synthetic(root,output)
            files = sorted(p.name for p in runs[0].glob("*.csv"))
            self.assertEqual(len(files),9)
            self.assertEqual(files,sorted(p.name for p in runs[1].glob("*.csv")))
            forbidden = {"cik","issuer","ticker","log_intensity","price"}
            for name in files:
                with self.subTest(name=name):
                    self.assertEqual((runs[0]/name).read_bytes(), (runs[1]/name).read_bytes())
                    with (runs[0]/name).open(newline="") as stream:
                        reader = csv.DictReader(stream)
                        self.assertFalse(forbidden.intersection(reader.fieldnames))
                        self.assertTrue(all(r["data_mode"]=="synthetic" for r in reader))
