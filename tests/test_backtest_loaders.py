"""Exercise both real-mode code paths using injected invented downloads."""

import io
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from datetime import date
from pathlib import Path
from unittest.mock import Mock

from pollution_screener.backtest.factors import FILES, load_real_factors
from pollution_screener.backtest.lock import MARKET_CACHE, TAG, LockError
from pollution_screener.backtest.prices import Candidate, load_real_prices


ROOT = Path(__file__).resolve().parents[1]


def fixture_zip(text):
    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as archive:
        archive.writestr("invented.csv", text)
    return raw.getvalue()


class LoaderFixtureTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name)
        self.git("init", "-q")
        for path in ("lock.yaml", "lock_manifest.json", ".gitignore"):
            shutil.copyfile(ROOT / path, self.repo / path)
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "lock")
        self.git("tag", TAG)

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True)

    def test_price_fixture_adjusted_column_coverage_reuse_and_cache(self):
        good = b"Date,Close,Adj Close\n2020-12-01,80,10\n2021-01-01,90,12\n"
        old = b"Date,Adj Close\n2010-01-01,10\n2021-01-01,12\n"
        replies = {"FIXA": good, "FIXB": old, "FIXC": b"Date,Adj Close\n"}
        pull = Mock(side_effect=replies.__getitem__)
        candidates = [Candidate(str(i), symbol, True, False, 2020, 2021)
                      for i, symbol in enumerate(replies)]
        prices, report = load_real_prices(self.repo, candidates, fetch=pull)
        self.assertEqual(prices, {"0": {date(2020,12,1):10, date(2021,1,1):12}})
        self.assertEqual((report["requested_symbols"], report["returned_symbols"], report["missing_symbols"],
                          report["issuers_flagged_for_reuse_review"]), (3,2,1,1))
        self.assertEqual(pull.call_count, 3)
        self.assertEqual(len(list((self.repo / MARKET_CACHE / "yahoo_monthly").glob("*.json"))), 3)
        again = Mock(side_effect=AssertionError("Cache must satisfy replay"))
        self.assertEqual(load_real_prices(self.repo, candidates, fetch=again), (prices, report))
        again.assert_not_called()

    def test_factor_fixture_monthly_section_units_common_date_and_vintage(self):
        five = fixture_zip("invented source\n,Mkt-RF,SMB,HML,RMW,CMA,RF\n"
                           "202101,1,2,3,4,5,.1\n202102,2,3,4,5,6,.2\n202103,3,4,5,6,7,.3\n"
                           "\n Annual Factors:\n2021,10,10,10,10,10,2\n")
        mom = fixture_zip(",Mom\n202012,3\n202101,4\n202102,5\n202103,6\n")
        pull = Mock(side_effect=lambda url: (five if url.endswith(FILES["ff5"][0]) else mom, "invented vintage"))
        months = [date(2021,1,1), date(2021,2,1)]
        factors, vintages = load_real_factors(self.repo, months, fetch=pull)
        self.assertEqual(list(factors), months)
        self.assertEqual(factors[months[0]]["Mkt-RF"], .01)
        self.assertEqual(factors[months[1]]["Mom"], .05)
        self.assertEqual(vintages["ff5"]["last_modified"], "invented vintage")
        self.assertRegex(vintages["momentum"]["sha256"], r"^[0-9a-f]{64}$")
        replay = Mock(side_effect=AssertionError("Cache must satisfy replay"))
        self.assertEqual(load_real_factors(self.repo, months, fetch=replay), (factors, vintages))
        replay.assert_not_called()

    def test_real_loaders_check_lock_before_fetch_or_cache(self):
        self.git("tag", "-d", TAG)
        pull = Mock()
        with self.assertRaises(LockError):
            load_real_prices(self.repo, [], fetch=pull)
        with self.assertRaises(LockError):
            load_real_factors(self.repo, fetch=pull)
        pull.assert_not_called()
        self.assertFalse((self.repo / MARKET_CACHE).exists())
