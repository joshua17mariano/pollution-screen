"""Guarded monthly factor loader for the French Data Library."""

import csv
import io
import re
import zipfile
from datetime import date
from pathlib import Path
from urllib.request import urlopen

import numpy as np

from .cache import cached_blob
from .lock import MARKET_CACHE, assert_locked


FTP = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = {
    "ff5": ("F-F_Research_Data_5_Factors_2x3_CSV.zip", ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "RF")),
    "momentum": ("F-F_Momentum_Factor_CSV.zip", ("Mom",)),
}
FIVE = FILES["ff5"][1][:-1]


def monthly_factor_rows(raw, expected):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = [entry for entry in archive.namelist() if entry.lower().endswith(".csv")]
        if len(members) != 1:
            raise ValueError("Expected one factor CSV archive member")
        content = archive.read(members[0]).decode("utf-8-sig", errors="replace")
    columns = None
    result = {}
    for row in csv.reader(io.StringIO(content)):
        row = [v.strip() for v in row]
        if not row or not any(row):
            continue
        if not columns:
            if len(row) == len(expected) + 1 and tuple(row[1:]) == expected:
                columns = row[1:]
            continue
        if not re.fullmatch(r"[0-9]{6}", row[0]):
            if result:
                break
            continue
        if len(row) != len(expected) + 1:
            raise ValueError("Wrong number of monthly factor columns")
        period = date(int(row[0][:4]), int(row[0][4:]), 1)
        values = [float(v) if v.upper() not in ("", "NA", "N/A") else float("nan") for v in row[1:]]
        if period in result:
            raise ValueError("Duplicate calendar month in factor file")
        result[period] = dict(zip(columns, (
            v / 100 if np.isfinite(v) and v not in (-99.99, -999, -999.99) else None for v in values
        )))
    if not columns or not result:
        raise ValueError("Missing expected monthly factor section")
    return result


def monthly_factors(raw, expected):
    return {period: row for period, row in monthly_factor_rows(raw, expected).items()
            if all(value is not None for value in row.values())}


def align_factors(five, momentum, market_months=None):
    common = set(five) & set(momentum)
    if market_months is not None:
        common &= set(market_months)
    return {when: {**five[when], **momentum[when]} for when in sorted(common)}


def load_real_factors(root, market_months=None, *, fetch=None):
    assert_locked(root)
    cache = Path(root) / MARKET_CACHE / "french_monthly"

    def download(url):
        with urlopen(url, timeout=30) as response:
            return response.read(), response.headers.get("Last-Modified")

    downloader = download if fetch is None else fetch
    observations, vintages = {}, {}
    for name, (filename, columns) in FILES.items():
        url = FTP + filename

        def pull():
            raw, last_modified = downloader(url)
            return raw, {"url": url, "last_modified": last_modified or "NOT VERIFIED"}

        raw, vintage = cached_blob(cache / filename, pull, root=root)
        if vintage.get("url") != url:
            raise ValueError("Wrong factor source in cache manifest")
        observations[name] = monthly_factors(raw, columns)
        vintages[name] = vintage
    result = align_factors(observations["ff5"], observations["momentum"], market_months)
    return result, vintages


def invented_factors(months, seed):
    """Independent mean-zero invented factors, plus a fixed synthetic risk-free rate."""
    rng = np.random.default_rng(seed)
    keys = (*FIVE, "Mom")
    return {
        when: {**dict(zip(keys, rng.normal(0, .026, len(keys)).tolist())), "RF": .001}
        for when in sorted(months)
    }
