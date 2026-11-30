#!/usr/bin/env python3
"""Compare filing-year identity rules using cached date columns only."""

import argparse
import json
import logging
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))

from load_real_market_data import security_inputs, write_reports
from pollution_screener.backtest.identity_calibration import calibrate, reason_counts
from pollution_screener.backtest.identity_dates import filing_bounds, read_cached_dates
from pollution_screener.backtest.identity_retry import missing_counts, retry_missing_dates
from pollution_screener.backtest.lock import assert_locked


def filing_summary(filings,ciks):
    rows=[filings[c] for c in ciks]
    return {"issuers":len(rows),"earliest_filing_after_2001":sum(x.first_filing is not None and x.first_filing>2001 for x in rows),
            "incomplete_cached_filing_lists":sum(not x.complete for x in rows),
            "after_2001_or_incomplete":sum(not x.complete or (x.first_filing is not None and x.first_filing>2001) for x in rows),
            "unknown_first_filing":sum(x.first_filing is None for x in rows)}


def diagnostic(root,*,retry_missing=False):
    assert_locked(root)
    candidates,memberships,_=security_inputs(root/"data/build/security_master.duckdb")
    previous=json.loads((root/"outputs/market_data_gate/summary.json").read_text())
    cutoff=date.fromisoformat(previous["overlap"][0]["exclude_price_months_from"])
    baseline={(date.fromisoformat(row["formation_date"]),row["grouping"],row["fill_enabled"]): row["with_formation_price"]
              for row in previous["formation_coverage"]}
    ciks={c.cik for c in candidates}
    filings,with_older=filing_bounds(root,root/"data/build/pollution.duckdb",ciks)
    dated,missing=read_cached_dates(root,{c.ticker for c in candidates})
    dates={symbol:history.dates for symbol,history in dated.items()}
    reasons,reason_summary=reason_counts(dates,candidates,filings,memberships,cutoff)
    rule_summary,coverage=calibrate(dates,candidates,filings,memberships,cutoff,baseline)
    retry,blocks = [],[]
    if retry_missing:
        logging.getLogger("yfinance").setLevel(logging.CRITICAL)
        retry,blocks = retry_missing_dates(root,missing,dated)
    return {
        "missing_coverage":missing_counts(missing,candidates,memberships),
        "retry_outcomes":retry,"blocked_hosts":blocks,
        "filing_evidence":[
            {"population":"completed issuer pool",**filing_summary(filings,filings)},
            {"population":"candidate issuers",**filing_summary(filings,ciks),"issuers_with_older_pages":with_older},
        ],
        "date_cache":[{"histories":len(dated),"missing":len(missing),"observations":sum(d.observations for d in dated.values()),
                       "exclude_months_from":cutoff}],
        "reason_summary":[reason_summary],"reason_counts":reasons,
        "rule_summary":rule_summary,"rule_coverage":coverage,
    }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retry-missing",action="store_true",
                        help="Probe only absent histories once and retain no new series")
    args=parser.parse_args()
    result=diagnostic(ROOT,retry_missing=args.retry_missing)
    write_reports(result,ROOT/"outputs/market_identity_dates")
    print(f"Date-only diagnostics checked {result['date_cache'][0]['histories']} cached histories.")


if __name__=="__main__":
    main()
