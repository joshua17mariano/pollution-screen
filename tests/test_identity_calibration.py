"""Dates-only rule fixtures. No market values are parsed or written."""

import json
import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

from pollution_screener.backtest.cache import digest
from pollution_screener.backtest.identity_calibration import RULES, calibrate, flags, reasons
from pollution_screener.backtest.identity_dates import FilingDates, project_dates, read_cached_dates
from pollution_screener.backtest.identity_retry import retry_missing_dates
from pollution_screener.backtest.lock import MARKET_CACHE
from pollution_screener.backtest.prices import Candidate


def dates(*years):
    return tuple(date(year,12,1) for year in years)


class IdentityCalibrationTests(unittest.TestCase):
    def test_only_first_column_is_interpreted(self):
        raw = b'Date,Adj Close,Return,Price Change\n2010-01-04,\xff,poison,poison\n2011-12-31,\xff,poison,poison\n'
        result=project_dates(raw)
        self.assertEqual(result.dates,(date(2010,1,1),date(2011,12,1)))
        self.assertEqual(result.observations,2)
        self.assertEqual(set(vars(result)),{"dates","observations"})

    def test_date_categories_overlap_without_value_inputs(self):
        checked=reasons(dates(1985,2010,2020),FilingDates(1995,2022,1994,True),date(2026,11,1))
        self.assertEqual(checked, {
            ("starts_before_first_10k","all"),("starts_before_first_10k","more than 5"),
            ("starts_before_first_filing","all"),("starts_before_first_filing","more than 5"),
            ("ends_before_last_10k","all"),("ends_before_last_10k","2 to 3"),
            ("starts_before_2010","all"),("pre_2010_start_only","all"),
        })

    def test_planted_inside_window_reuse_with_twelve_and_six_year_gaps(self):
        person = FilingDates(2022,2026,2021,True)
        ds=dates(2010,2012,2020)
        cutoff=date(2026,11,1)
        self.assertEqual(flags(ds,person,cutoff),dict.fromkeys(RULES,True))
        dirty=Candidate("test","FIX",True,False,2022,2026)
        formation=date(2012,12,31)
        group=(formation,"primary",True)
        summary,coverage=calibrate({"FIX":ds},[dirty],{"test":person},{group:{"test"}},cutoff,{group:0})
        self.assertTrue(all(row["primary_issuer_formations"]==1 for row in summary))
        self.assertEqual({r["rule"]:r["usable_december"] for r in coverage},
                         {name:int(name=="R5") for name in RULES})

    def test_window_rule_keeps_1985_history_when_filing_starts_1995(self):
        checked=flags(dates(1985,*range(1995,2026)),FilingDates(1995,2025,1995,True),date(2026,11,1))
        self.assertTrue(checked["R0"])
        self.assertFalse(checked["R6"])
        self.assertFalse(checked["R7"])

    def test_projection_and_retry_do_not_remove_or_rewrite_cached_series(self):
        with tempfile.TemporaryDirectory() as scratch:
            root=Path(scratch)
            subprocess.run(["git","-C",scratch,"init","-q"],check=True)
            (root/".gitignore").write_text("/data/\n")
            folder=root/MARKET_CACHE/"yahoo_monthly"
            folder.mkdir(parents=True)
            path=folder/(digest(b"FIX")+".csv")
            raw=b"Date,Close\n2020-01-01,never parsed\n"
            path.write_bytes(raw)
            path.with_suffix(".csv.json").write_text(json.dumps({"ticker":"FIX","sha256":digest(raw)}))
            before={p.name:p.read_bytes() for p in folder.iterdir()}
            with patch("pollution_screener.backtest.identity_dates.assert_locked"), patch(
                "pollution_screener.backtest.identity_retry.assert_locked"
            ):
                observed,missing=read_cached_dates(root,{"FIX","MISSING"})
                fetch=Mock(return_value=dates(2020))
                stats,_=retry_missing_dates(root,missing,observed,fetch=fetch)
            self.assertEqual(stats,[{"retry_outcome":"dates_received","histories":1}])
            fetch.assert_called_once_with("MISSING")
            self.assertEqual(before,{p.name:p.read_bytes() for p in folder.iterdir()})
