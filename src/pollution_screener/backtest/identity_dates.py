"""Project cached Yahoo dates and verify cached SEC filing bounds."""

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import hashlib
import json
import zipfile

import duckdb

from .cache import cached_blob, digest
from .lock import MARKET_CACHE, assert_locked
from .prices import month


WINDOW_START = date(2010, 1, 1)


@dataclass(frozen=True)
class FilingDates:
    first_10k: int | None
    last_10k: int | None
    first_filing: int | None
    complete: bool


@dataclass(frozen=True)
class SeriesDates:
    dates: tuple
    observations: int

    @property
    def first(self):
        return self.dates[0]

    @property
    def last(self):
        return self.dates[-1]


def project_dates(raw):
    lines = raw.splitlines()
    if not lines or lines[0].removeprefix(b"\xef\xbb\xbf").split(b",", 1)[0] != b"Date":
        raise ValueError("The guarded Yahoo cache needs Date as its first column")
    counts = {}
    observation_count = 0
    for line in lines[1:]:
        if line:
            token = line.split(b",", 1)[0].strip(b'"')
            period = month(date.fromisoformat(token[:10].decode("ascii")))
            counts[period] = counts.get(period, 0) + 1
            observation_count += 1
    return SeriesDates(tuple(sorted(d for d,n in counts.items() if n==1)),observation_count)


def read_cached_dates(root, symbols):
    assert_locked(root)
    folder = Path(root) / MARKET_CACHE / "yahoo_monthly"
    result = {}
    missing = set()
    for symbol in sorted(symbols):
        path = folder / (digest(symbol.encode()) + ".csv")
        if not path.exists() and not path.with_suffix(".csv.json").exists():
            missing.add(symbol)
            continue

        def cache_only():
            raise AssertionError("Date projection may only read existing cache files")

        raw, meta = cached_blob(path, cache_only, root=root)
        if meta.get("ticker") != symbol:
            raise ValueError("Yahoo manifest does not match the candidate symbol")
        result[symbol] = project_dates(raw)
    return result, missing


def year(value):
    return int(str(value)[:4]) if value else None


def filing_bounds(root, database, scope):
    archive_path = Path(root) / "data/raw_samples/phase1b/submissions.zip"
    with duckdb.connect(str(database),read_only=True) as db:
        records = db.sql("""
            SELECT cik,first_filing,last_filing,first_10k,last_10k FROM issuer_master ORDER BY cik
        """).fetchall()
        (count, source_hash), = db.sql("""
            SELECT row_count,sha256 FROM load_manifest WHERE table_name='sec_issuers'
        """).fetchall()
    with archive_path.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=source_hash or count!=len(records):
            raise ValueError("Cached SEC filing archive does not match the completed build")
    scope = set(scope)
    result = {}
    with_older = 0
    with zipfile.ZipFile(archive_path) as archive:
        for cik,first,last,first_10k,last_10k in records:
            complete = True  # The completed loader reads every referenced older page for this archive.
            if cik in scope:
                filings = json.loads(archive.read(f"CIK{cik}.json"))["filings"]
                blocks = [filings["recent"]]
                with_older += bool(filings["files"])
                for page in filings["files"]:
                    if page["name"] not in archive.NameToInfo:
                        complete = False
                        continue
                    blocks.append(json.loads(archive.read(page["name"])))
                rows = sorted((day,form) for b in blocks for day,form in zip(b["filingDate"],b["form"]) if day)
                ks = [day for day,form in rows if form=="10-K"]
                observed = (rows[0][0],rows[-1][0],ks[0] if ks else None,ks[-1] if ks else None) if rows else (None,)*4
                complete &= observed==tuple(str(v) if v else None for v in (first,last,first_10k,last_10k))
            result[cik] = FilingDates(year(first_10k),year(last_10k),year(first),complete)
    if not scope<=result.keys():
        raise ValueError("Candidate issuers are missing from the cached issuer master")
    return result,with_older
