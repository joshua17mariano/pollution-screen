"""Guarded monthly Yahoo adjusted-close loader and invented price fixture."""

import csv
import io
from dataclasses import dataclass
from datetime import date, datetime, timezone
from math import isfinite
from pathlib import Path

import numpy as np

from .cache import cached_blob, digest
from .lock import MARKET_CACHE, assert_locked
from .security import series_identity_flag


YFINANCE_VERSION = "1.8.0"


@dataclass(frozen=True)
class Candidate:
    cik: str
    ticker: str
    national: bool | None
    collision: bool
    first_10k_year: int | None
    last_10k_year: int | None


def month(day):
    return day.replace(day=1)


def next_month(day):
    return date(day.year + (day.month == 12), day.month % 12 + 1, 1)


def price_months(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    if not {"Date", "Adj Close"}.issubset(reader.fieldnames or []):
        raise ValueError("Monthly Yahoo fixture needs Date and Adj Close")
    prices = {}
    for row in reader:
        if row["Adj Close"] in (None, ""):
            continue
        when = month(date.fromisoformat(row["Date"][:10]))
        value = float(row["Adj Close"])
        if not isfinite(value) or value <= 0:
            continue
        if when in prices:
            raise ValueError("Duplicate exchange calendar month in adjusted-close series")
        prices[when] = value
    return dict(sorted(prices.items()))


def _yahoo_downloader(root):
    assert_locked(root)
    from importlib.metadata import version

    if version("yfinance") != YFINANCE_VERSION:
        raise RuntimeError(f"yfinance must be pinned to {YFINANCE_VERSION}")
    import yfinance

    def download(ticker):
        frame = yfinance.Ticker(ticker).history(period="max", interval="1mo", auto_adjust=False, raise_errors=True)
        if frame.empty:
            return b"Date,Adj Close\n"
        if "Adj Close" not in frame.columns:
            raise ValueError("Adjusted close is absent from the Yahoo response")
        return frame.to_csv(index_label="Date").encode("utf-8")

    return download


def choose_price_series(candidates, by_symbol):
    series, flagged, unverified = {}, set(), set()
    for candidate in sorted(candidates, key=lambda c: (c.cik, c.national is not True, c.ticker)):
        observations = by_symbol.get(candidate.ticker, {})
        if candidate.collision:
            flagged.add(candidate.cik)
            continue
        if not observations:
            continue
        verdict = series_identity_flag(min(observations), max(observations),
                                       candidate.first_10k_year, candidate.last_10k_year)
        if verdict == "possible ticker reuse":
            flagged.add(candidate.cik)
        elif verdict == "NOT VERIFIED":
            unverified.add(candidate.cik)
        else:
            series.setdefault(candidate.cik, observations)
    return series, flagged, unverified


class PriceDownloadError(RuntimeError):
    pass


def load_real_prices(root, candidates, *, fetch=None):
    assert_locked(root)
    cache = Path(root) / MARKET_CACHE / "yahoo_monthly"
    downloader = _yahoo_downloader(root) if fetch is None else fetch
    symbols = sorted({c.ticker for c in candidates})
    by_symbol = {}
    errors = 0
    for ticker in symbols:
        def pull():
            try:
                downloaded = downloader(ticker)
            except Exception as error:
                raise PriceDownloadError(f"Yahoo download failed: {ticker}") from error
            return downloaded, {
                "ticker": ticker, "provider": "Yahoo Finance", "yfinance": YFINANCE_VERSION,
                "interval": "1mo", "auto_adjust": False, "fetched_at": datetime.now(timezone.utc).isoformat(),
            }

        filename = digest(ticker.encode()) + ".csv"
        try:
            raw, meta = cached_blob(cache / filename, pull, root=root)
        except PriceDownloadError:
            errors += 1
            continue
        if meta.get("ticker") != ticker or meta.get("yfinance") != YFINANCE_VERSION:
            raise ValueError("Yahoo cache provenance does not match the requested series")
        by_symbol[ticker] = price_months(raw)
    series, flagged, unverified = choose_price_series(candidates, by_symbol)
    returned = sum(bool(s) for s in by_symbol.values())
    return series, {
        "requested_symbols": len(symbols), "returned_symbols": returned, "missing_symbols": len(symbols) - returned,
        "download_errors": errors, "priced_issuers": len(series),
        "issuers_flagged_for_reuse_review": len(flagged), "issuers_with_unverified_filing_bounds": len(unverified),
    }


def invented_prices(monthly_returns, seed):
    """Compound supplied invented returns from independently seeded initial prices."""
    rng = np.random.default_rng(seed)
    result = {}
    for key in sorted(monthly_returns):
        returns = monthly_returns[key]
        if not returns:
            result[key] = {}
            continue
        first = min(returns)
        start = date(first.year - (first.month == 1), (first.month - 2) % 12 + 1, 1)
        price = float(rng.uniform(20, 80))
        observations = {start: price}
        for period, change in sorted(returns.items()):
            if period != next_month(max(observations)) or change <= -1 or not isfinite(change):
                raise ValueError("Synthetic returns need consecutive months and finite values above -100%")
            price *= 1 + change
            observations[period] = price
        result[key] = observations
    return result
