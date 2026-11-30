"""Fixture-only coverage for the amendment and aggregate checkpoints."""

import csv
from datetime import date
from pathlib import Path
import io
import unittest
from unittest.mock import patch

from pollution_screener.backtest.cache import digest
from pollution_screener.backtest.engine import run_real
from pollution_screener.backtest.lock import AMENDMENT_TAG, LockError
from pollution_screener.backtest.locked_checkpoint import decode_private, encode_private, summary_bytes
from pollution_screener.backtest.locked_inputs import LockedInputs, locked_scenarios
from pollution_screener.backtest.locked_stages import headline_rows, stage_headline, stage_secondary, stage_robustness, stage_placebo
from pollution_screener.backtest.synthetic import calendar, fixture_formations, fixture_prices
from pollution_screener.backtest.factors import invented_factors


class LockedAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.lock={"margin_annual_percent":-2,"reference_annual_percent":-.9}
        self.scenarios=locked_scenarios()
        factors=invented_factors(calendar(),420401)
        prices=fixture_prices(factors,-.9)
        self.meta={"ff5_last_modified":"fixture","momentum_last_modified":"fixture"}
        self.inputs=LockedInputs(
            {k:prices for k in ("R6","R5","R6_quality")},
            {s.name:fixture_formations(s) for s,_ in self.scenarios},
            self.scenarios,factors,self.meta,{"ticker_holders":set(prices),"flagged":set(),"returned":set(prices)},
            {True:[],False:[]},[{"filing_table":"b6_exit_coverage","fill_enabled":True,"issuers":0}],
        )

    def test_real_entry_refuses_missing_amendment_before_loaders(self):
        def git_guard(_root,*args):
            if args[0]=="rev-parse":
                self.assertIn(AMENDMENT_TAG,args[-1])
                raise LockError("fixture tag absent")
            raise AssertionError("unexpected guard call")
        with patch("pollution_screener.backtest.lock.assert_locked",return_value=self.lock), patch(
            "pollution_screener.backtest.lock.git",side_effect=git_guard
        ),patch("pollution_screener.backtest.locked_checkpoint.load_locked_inputs") as loader:
            with self.assertRaisesRegex(LockError,"Missing amendment tag"):
                run_real(Path("."),Path("unused"),Path("unused"))
            loader.assert_not_called()

    def test_summary_replays_cached_portfolios_byte_for_byte(self):
        private={}
        tables=stage_headline(self.inputs,self.lock,private)
        recovered=decode_private(encode_private(private))
        replay=headline_rows(recovered["headline"],self.inputs,self.lock,self.scenarios[0][0])
        first=summary_bytes("headline",tables["headline"],self.meta)
        second=summary_bytes("headline",replay,self.meta)
        self.assertEqual(digest(first),digest(second))

    def test_aggregate_contract_blocks_private_columns(self):
        for column in ("cik","ticker","issuer","name","adjusted_close","individual_return","monthly_return"):
            with self.subTest(column=column),self.assertRaises(ValueError):
                summary_bytes("headline",[{"series":"T1",column:"fixture"}],self.meta)
        with self.assertRaisesRegex(ValueError,"identifier"):
            summary_bytes("headline",[{"series":"0000000123"}],self.meta)
        with self.assertRaises(KeyError):
            summary_bytes("monthly_portfolios",[],self.meta)

    def test_t2_uses_only_formations_with_m3(self):
        from dataclasses import replace
        originals=self.inputs.formations["primary"]
        for day,members in list(originals.items()):
            if day.year<2017:
                originals[day]=[replace(member,m3_change=None) for member in members]
        private={}
        stage_headline(self.inputs,self.lock,private)
        result=stage_secondary(self.inputs,self.lock,private)
        t2=next(r for r in result["secondary"] if r["series"]=="T2")
        self.assertEqual(t2["first_month"],date(2018,1,1))
        self.assertEqual(t2["eligible_M3_formations"],9)

    def test_all_stages_publish_only_their_allowed_tables(self):
        private={}
        for stage in (stage_headline,stage_secondary,stage_robustness,stage_placebo):
            tables=stage(self.inputs,self.lock,private)
            for name,rows in tables.items():
                raw=summary_bytes(name,rows,self.meta)
                headers=csv.DictReader(io.StringIO(raw.decode())).fieldnames
                self.assertEqual(set(headers)&{"cik","price","monthly_return","ticker","name"},set())
