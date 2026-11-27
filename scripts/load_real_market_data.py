#!/usr/bin/env python3
"""Run the preregistered market data gate and write aggregate coverage only."""

import argparse
import csv
import io
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "src"))

import duckdb

from pollution_screener.backtest.cache import atomic_write
from pollution_screener.backtest.lock import LockError, assert_locked
from pollution_screener.backtest.market_capture import capture_factors, capture_price_counts, capture_prices
from pollution_screener.backtest.market_quality import factor_quality, formation_counts, inspect_price_series, price_quality_counts
from pollution_screener.backtest.prices import Candidate


def security_inputs(database):
    with duckdb.connect(str(database),read_only=True) as db:
        candidates = [Candidate(*row) for row in db.sql("""
            SELECT s.cik,s.ticker,bool_or(s.national_exchange),bool_or(s.symbol_claimed_by_multiple_ciks),
                   s.first_10k_year,s.last_10k_year
            FROM security_master s SEMI JOIN priced_universe u USING(cik)
            WHERE NOT s.no_ticker GROUP BY s.cik,s.ticker,s.first_10k_year,s.last_10k_year ORDER BY s.cik,s.ticker
        """).fetchall()]
        rows = db.sql("""
            SELECT * FROM survivorship_gap ORDER BY formation_date,grouping,fill_enabled
        """)
        columns = [c[0] for c in rows.description]
        benchmark = [dict(zip(columns,row)) for row in rows.fetchall()]
        memberships = {(r["formation_date"],r["grouping"],r["fill_enabled"]):set() for r in benchmark}
        for formation,group,fill,cik in db.sql("SELECT formation_date,grouping,fill_enabled,cik FROM priced_universe").fetchall():
            memberships[formation,group,fill].add(cik)
    return candidates,memberships,benchmark

def gate(root, database, *, cache_only=False):
    assert_locked(root)
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    candidates, memberships, benchmark = security_inputs(database)
    factors = capture_factors(root,cache_only=cache_only)
    prices = capture_prices(root,candidates,cache_only=cache_only)
    as_of = datetime.now(ZoneInfo("America/New_York")).date().replace(day=1)
    inspections = {ticker:inspect_price_series(raw,as_of) for ticker,raw in prices.raw.items()
                   if prices.statuses[ticker]=="returned"}
    coverage,reuse,last_prices,price_months = formation_counts(
        memberships,benchmark,candidates,prices,inspections,as_of
    )
    capture_counts = capture_price_counts(prices)
    factor_details,overlap = factor_quality(
        factors,{key[0] for key in memberships},price_months,capture_counts["status"]
    )
    return {
        "price_capture":[capture_counts],"formation_coverage":coverage,
        "series_quality":[price_quality_counts(inspections)],"ticker_reuse":[reuse],
        "factor_quality":factor_details,"overlap":[{**overlap,"last_completed_price_month":last_prices,
                                                   "exclude_price_months_from":as_of}],
        "blocked_hosts":[{"host":b.host,"error":b.error,"status":"NOT VERIFIED"}
                         for b in (*prices.blocks,*factors.blocks)],
    }


def write_reports(tables, output):
    for table,rows in tables.items():
        fields = list(dict.fromkeys(key for row in rows for key in row))
        if not fields:
            fields = ["host","error","status"]
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream,fields,lineterminator="\n",restval="NOT VERIFIED")
        writer.writeheader()
        writer.writerows({k:"NOT VERIFIED" if v is None else v for k,v in row.items()} for row in rows)
        atomic_write(output / (table+".csv"),stream.getvalue().encode())
    atomic_write(output / "summary.json",(json.dumps(tables,indent=2,default=str)+"\n").encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--security-db",type=Path,default=ROOT / "data/build/security_master.duckdb")
    parser.add_argument("--cache-only",action="store_true",help="Inspect existing guarded cache with zero requests")
    args = parser.parse_args()
    try:
        tables = gate(ROOT,args.security_db,cache_only=args.cache_only)
    except LockError as error:
        parser.exit(1,f"Stopped at preregistration guard. {error}\n")
    write_reports(tables, ROOT / "outputs/market_data_gate")
    for row in tables["blocked_hosts"]:
        print(f"{row['host']} {row['error']}. NOT VERIFIED.")
    counts = tables["price_capture"][0]
    print(f"Data gate recorded {counts['returned_symbols']} returned Yahoo symbols and "
          f"{len(tables['factor_quality'])} factor file statuses.")


if __name__ == "__main__":
    main()
