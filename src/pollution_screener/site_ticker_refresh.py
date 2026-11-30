"""Read the private SEC ticker refresh for the card export without making requests."""

import json

from .site_data import ROOT, digest


SEC_TICKERS_URL = "https://www.sec.gov/files/company_tickers_exchange.json"
SEC_TICKERS_CACHE = ROOT / "data/raw_samples/sec_ticker_refresh"


def load_sec_ticker_refresh():
    provenance = json.loads((SEC_TICKERS_CACHE / "provenance.json").read_bytes())
    raw = (SEC_TICKERS_CACHE / "company_tickers_exchange.json").read_bytes()
    if (provenance["url"] != SEC_TICKERS_URL or provenance["http_status"] != 200
            or provenance["sha256"] != digest(raw)):
        raise ValueError("Private SEC ticker cache differs from its retrieval provenance")
    data = json.loads(raw)
    fields = data["fields"]
    cik_col, ticker_col, exchange_col = (fields.index(key) for key in ("cik", "ticker", "exchange"))
    listings = [
        (str(row[cik_col]).zfill(10), row[ticker_col].strip().upper(), row[exchange_col])
        for row in data["data"] if row[ticker_col] and row[ticker_col].strip()
    ]
    return listings, provenance
