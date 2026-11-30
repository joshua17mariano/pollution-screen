"""Capture market inputs under the locked, ignored cache with no portfolio calculations."""

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import urlopen

from .cache import cached_blob, digest, guard_private_cache
from .lock import MARKET_CACHE, assert_locked


class ProxyBlocked(RuntimeError):
    def __init__(self, host, error):
        self.host, self.error = host, error
        super().__init__(f"{host}: {error}")


def proxy_block(host, error):
    if isinstance(error, ProxyBlocked):
        return error
    headers = getattr(error, "headers", None)
    if headers and headers.get("X-Mitmproxy-Blocked-Reason"):
        reason = headers["X-Mitmproxy-Blocked-Reason"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,50}", reason):
            reason = "denied"
        return ProxyBlocked(host, f"Proxy HTTP denial ({reason})")
    match = re.search(r"(?:CONNECT tunnel failed, response|Tunnel connection failed:)\s*(\d{3})",
                      str(error), re.IGNORECASE)
    if match:
        return ProxyBlocked(host, f"Proxy CONNECT tunnel failed with HTTP {match[1]}")
    if "egress policy" in str(error).lower():
        return ProxyBlocked(host, "Proxy denied by egress policy")
    return None


def yahoo_batch_downloader(root, *, dates_only=False):
    assert_locked(root)
    from importlib.metadata import version
    from curl_cffi.requests import Session
    from .prices import YFINANCE_VERSION

    if version("yfinance") != YFINANCE_VERSION:
        raise RuntimeError(f"yfinance must be pinned to {YFINANCE_VERSION}")
    import yfinance

    class ObservedSession(Session):
        denial = None

        def request(self, method, url, *args, **kwargs):
            if self.denial:
                raise self.denial
            host = urlsplit(url).hostname
            try:
                response = super().request(method, url, *args, **kwargs)
            except Exception as error:
                self.denial = proxy_block(host, error)
                if self.denial:
                    raise self.denial from error
                raise
            if response.headers.get("X-Mitmproxy-Blocked-Reason"):
                self.denial = proxy_block(host, response)
                raise self.denial
            return response

    client_state = Path(root) / MARKET_CACHE / "yahoo_client_state"
    guard_private_cache(root, client_state)
    for filename in ("cookies.db", "cookies.db-wal", "cookies.db-shm", "tkr-tz.db", "tkr-tz.db-wal",
                     "tkr-tz.db-shm", "isin-tkr.db", "isin-tkr.db-wal", "isin-tkr.db-shm"):
        guard_private_cache(root, client_state / filename)
    yfinance.set_tz_cache_location(str(client_state))
    session = ObservedSession(impersonate="chrome")
    yfinance.config.network.retries = 0

    def fetch(ticker):
        try:
            history = yfinance.Ticker(ticker, session=session).history(
                period="max", interval="1mo", auto_adjust=False, raise_errors=True, timeout=20
            )
        except yfinance.exceptions.YFPricesMissingError:
            if session.denial:
                raise session.denial
            # A missing-history result without a proxy denial is an empty result.
            return () if dates_only else b"Date,Close,Adj Close\n"
        finally:
            if session.denial:
                raise session.denial
        if history.empty:
            return () if dates_only else b"Date,Close,Adj Close\n"
        if dates_only:
            return tuple(timestamp.date() for timestamp in history.index)
        if "Adj Close" not in history.columns:
            raise ValueError("Yahoo response lacks adjusted close")
        return history.to_csv(index_label="Date").encode("utf-8")

    return fetch


class DownloadFailure(RuntimeError):
    pass


@dataclass
class PriceCapture:
    # Raw responses are kept in memory for the counts only. CSV export never sees them.
    raw: dict = field(default_factory=dict)
    statuses: dict = field(default_factory=dict)
    blocks: list = field(default_factory=list)
    attempts: int = 0
    attempted_symbols: int = 0


def capture_prices(root, candidates, *, fetch=None, pause=sleep, batch_size=20, cache_only=False):
    assert_locked(root)
    from .prices import YFINANCE_VERSION
    if batch_size < 1:
        raise ValueError("Expected a positive batch size")
    cache = Path(root) / MARKET_CACHE / "yahoo_monthly"
    capture = PriceCapture()
    downloader = fetch
    symbols = sorted({c.ticker for c in candidates})
    denied = None
    for begin in range(0, len(symbols), batch_size):
        preceding_attempts = capture.attempts
        for ticker in symbols[begin:begin+batch_size]:
            raw_path = cache / (digest(ticker.encode()) + ".csv")
            if (denied or cache_only) and not raw_path.exists():
                capture.statuses[ticker] = "not_attempted"
                continue

            def pull():
                nonlocal downloader
                if downloader is None:
                    downloader = yahoo_batch_downloader(root)
                capture.attempted_symbols += 1
                for attempt in range(2):
                    if capture.attempts:
                        pause(10 if attempt else 1)
                    capture.attempts += 1
                    try:
                        raw = downloader(ticker)
                    except ProxyBlocked:
                        raise
                    except Exception as error:
                        block = proxy_block("Yahoo Finance provider host NOT VERIFIED", error)
                        if block:
                            raise block from error
                        if attempt == 1:
                            raise DownloadFailure(type(error).__name__) from error
                    else:
                        return raw, {
                            "ticker": ticker, "provider": "Yahoo Finance", "yfinance": YFINANCE_VERSION,
                            "interval": "1mo", "auto_adjust": False, "fetched_at": datetime.now(timezone.utc).isoformat(),
                        }

            try:
                raw, meta = cached_blob(raw_path, pull, root=root)
            except ProxyBlocked as block:
                denied = block
                capture.blocks.append(block)
                capture.statuses[ticker] = "errored"
                continue
            except DownloadFailure:
                capture.statuses[ticker] = "errored"
                continue
            if meta.get("ticker") != ticker or meta.get("yfinance") != YFINANCE_VERSION:
                raise ValueError("Yahoo cache provenance does not match the requested ticker")
            capture.raw[ticker] = raw
            capture.statuses[ticker] = "returned" if len(raw.splitlines()) > 1 else "empty"
        if denied is None and capture.attempts > preceding_attempts and begin + batch_size < len(symbols):
            pause(5)
    return capture


def capture_price_counts(capture):
    counts = Counter(capture.statuses.values())
    return {
        "requested_symbols": len(capture.statuses), "symbols_attempted_live": capture.attempted_symbols,
        "live_attempts": capture.attempts, "returned_symbols": counts["returned"],
        "empty_symbols": counts["empty"], "errored_symbols": counts["errored"],
        "not_attempted_symbols": counts["not_attempted"],
        "status": "NOT VERIFIED" if counts["errored"] or counts["not_attempted"] else "observed",
    }


@dataclass
class FactorCapture:
    raw: dict = field(default_factory=dict)
    vintages: dict = field(default_factory=dict)
    statuses: dict = field(default_factory=dict)
    blocks: list = field(default_factory=list)


def capture_factors(root, *, fetch=None, cache_only=False):
    assert_locked(root)
    from .factors import FILES, FTP

    def download(url):
        with urlopen(url, timeout=30) as response:
            return response.read(), response.headers.get("Last-Modified")

    result = FactorCapture()
    cache = Path(root) / MARKET_CACHE / "french_monthly"
    downloader = download if fetch is None else fetch
    denied = None
    for name, (filename, _) in FILES.items():
        path = cache / filename
        url = FTP + filename
        if (denied or cache_only) and not path.exists():
            result.statuses[name] = "not_attempted"
            continue

        def pull():
            try:
                raw, last_modified = downloader(url)
            except HTTPError as error:
                block = proxy_block(urlsplit(url).hostname, error)
                if block:
                    raise block from error
                raise DownloadFailure(f"HTTP {error.code}") from error
            except (OSError, RuntimeError) as error:
                block = proxy_block(urlsplit(url).hostname, error)
                if block:
                    raise block from error
                raise DownloadFailure(type(error).__name__) from error
            return raw, {"url": url, "last_modified": last_modified or "NOT VERIFIED"}

        try:
            raw, meta = cached_blob(path, pull, root=root)
        except ProxyBlocked as block:
            denied = block
            result.blocks.append(block)
            result.statuses[name] = "errored"
            continue
        except DownloadFailure as error:
            result.statuses[name] = f"errored ({error})"
            continue
        if meta.get("url") != url:
            raise ValueError("Wrong French Data Library URL in cache manifest")
        result.raw[name] = raw
        result.vintages[name] = meta
        result.statuses[name] = "received"
    return result
