"""Check the locked, fixture-only paths of the counts-only market gate."""

import io
import shutil
import zipfile
import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock

from pollution_screener.backtest.cache import digest
from pollution_screener.backtest.lock import CACHE_ROOTS, MARKET_CACHE, TAG, LockError, assert_synthetic_cache_free
from pollution_screener.backtest.market_capture import ProxyBlocked, capture_factors, capture_price_counts, capture_prices
from pollution_screener.backtest.market_quality import formation_counts, inspect_price_series, price_quality_counts
from pollution_screener.backtest.prices import Candidate


ROOT = Path(__file__).resolve().parents[1]
HEADER = b"Date,Close,Adj Close\n"


class MarketGateTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.git("init", "-q")
        for file in ("lock.yaml", "lock_manifest.json", ".gitignore"):
            shutil.copyfile(ROOT / file,self.root / file)
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "lock")
        self.git("tag", TAG)

    def git(self, *args):
        subprocess.run(["git","-C",str(self.root),*args],check=True,capture_output=True)

    def test_gate_loaders_require_lock_before_fetch(self):
        self.git("tag","-d",TAG)
        fetch=Mock()
        with self.assertRaises(LockError):
            capture_prices(self.root,[],fetch=fetch)
        with self.assertRaises(LockError):
            capture_factors(self.root,fetch=fetch)
        fetch.assert_not_called()

    def test_neither_input_can_touch_a_tracked_cache_path(self):
        market=self.root/MARKET_CACHE
        yahoo=market/"yahoo_monthly"/(digest(b"FIXA")+".csv")
        french=market/"french_monthly"/"F-F_Research_Data_5_Factors_2x3_CSV.zip"
        for path in (yahoo,french):
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(b"tracked fixture marker")
            self.git("add","-f",str(path))
        fetch=Mock()
        with self.assertRaisesRegex(ValueError,"ignored and untracked"):
            capture_prices(self.root,[Candidate("test","FIXA",True,False,2000,2023)],fetch=fetch)
        with self.assertRaisesRegex(ValueError,"ignored and untracked"):
            capture_factors(self.root,fetch=fetch)
        fetch.assert_not_called()
        self.assertEqual(yahoo.read_bytes(),b"tracked fixture marker")
        self.assertEqual(french.read_bytes(),b"tracked fixture marker")

    def test_cache_symlink_cannot_redirect_a_market_write(self):
        market=self.root/MARKET_CACHE
        market.mkdir(parents=True)
        target=self.root/"somewhere"
        target.mkdir()
        (market/"yahoo_monthly").symlink_to(target,target_is_directory=True)
        fetch=Mock()
        with self.assertRaisesRegex(ValueError,"without symlinks"):
            capture_prices(self.root,[Candidate("test","FIXA",True,False,2000,2023)],fetch=fetch)
        fetch.assert_not_called()
        self.assertEqual(list(target.iterdir()),[])

    def test_retry_once_then_cached_second_read_fetches_nothing(self):
        raw=HEADER+b"2020-12-01,101,100\n2021-01-01,102,101\n"
        candidates=[Candidate("test","FIXA",True,False,2000,2023)]
        pause=Mock()
        fetch=Mock(side_effect=[RuntimeError("invented transient"),raw])
        first=capture_prices(self.root,candidates,fetch=fetch,pause=pause)
        self.assertEqual(fetch.call_count,2)
        self.assertEqual(capture_price_counts(first)["returned_symbols"],1)
        second_fetch=Mock()
        second=capture_prices(self.root,candidates,fetch=second_fetch,pause=pause)
        self.assertEqual(first.raw,second.raw)
        self.assertEqual(second.attempts,0)
        second_fetch.assert_not_called()

    def test_factor_cache_replay_zero_fetches(self):
        raw = io.BytesIO()
        with zipfile.ZipFile(raw,"w") as archive:
            archive.writestr("invented.csv",",Mom\n202101,0\n")
        fetch=Mock(return_value=(raw.getvalue(),"invented vintage"))
        first=capture_factors(self.root,fetch=fetch)
        self.assertEqual(fetch.call_count,2)
        replay=Mock()
        second=capture_factors(self.root,fetch=replay)
        self.assertEqual(first.vintages,second.vintages)
        replay.assert_not_called()

    def test_proxy_tunnel_denial_stops_the_yahoo_capture(self):
        candidates=[Candidate("test"+s,s,True,False,2000,2023) for s in ("FIXA","FIXB")]
        fetch=Mock(side_effect=ProxyBlocked("query2.finance.yahoo.com","Proxy CONNECT tunnel failed with HTTP 403"))
        capture=capture_prices(self.root,candidates,fetch=fetch,pause=Mock())
        self.assertEqual(capture_price_counts(capture)["not_attempted_symbols"],1)
        self.assertEqual(fetch.call_count,1)

    def test_cache_free_gate_allows_synthetic_and_saved_cache_blocks_it(self):
        assert_synthetic_cache_free(self.root)
        for relative in CACHE_ROOTS:
            folder=self.root/relative
            folder.mkdir(parents=True)
            marker=folder/"private.marker"
            marker.touch()
            with self.assertRaises(LockError):
                assert_synthetic_cache_free(self.root)
            marker.unlink()

    def test_quality_report_has_only_counts_and_never_emits_price_changes(self):
        raw=HEADER+b"""2020-12-01,100,100
2021-01-01,200,200
2021-02-01,25,20
2021-03-01,0,0
2021-04-01,30,30
2021-04-01,25,25
2021-06-01,20,20
"""
        as_of=date(2022,1,1)
        quality=inspect_price_series(raw,as_of)
        summary=price_quality_counts({"FIXA":quality})
        for key in ("series_with_duplicate_dates","series_with_nonpositive_prices","series_with_interior_gap",
                    "series_with_increase_beyond_80pct","series_with_decrease_beyond_80pct","series_with_adjustment"):
            self.assertEqual(summary[key],1)
        self.assertEqual(summary["months_with_changes_beyond_80pct"],2)
        self.assertNotIn(date(2021,4,1),quality.observations)
        candidates=[Candidate("issuer-private","FIXA",True,False,2000,2023)]
        capture=capture_prices(self.root,candidates,fetch=Mock(return_value=raw),pause=Mock())
        formation=date(2020,12,31)
        reports,reuse,_,_=formation_counts({(formation,"primary",True):{"issuer-private"}},[{
            "formation_date":formation,"grouping":"primary","fill_enabled":True,
            "with_ticker":1,"no_ticker":1,"comparison_issuers":2,
        }],candidates,capture,{"FIXA":quality},as_of)
        self.assertEqual(reports[0]["no_usable_formation_price"],1)
        for row in (summary,*reports,reuse):
            self.assertFalse({"cik","ticker","issuer","price","return","returns","alpha","beta"}&row.keys())
            self.assertNotIn("issuer-private",str(row))
            self.assertNotIn("FIXA",str(row))
