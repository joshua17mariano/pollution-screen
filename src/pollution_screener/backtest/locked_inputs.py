"""Frozen, cache-only inputs for the locked A1 analysis."""

from dataclasses import dataclass,replace
from datetime import date
from hashlib import file_digest
from pathlib import Path
import warnings

import duckdb

from ..rules import config_hash, load_config
from .cache import digest
from .factors import FILES, align_factors, monthly_factors
from .identity_calibration import flags
from .identity_dates import FilingDates
from .market_capture import capture_factors, capture_prices
from .lock import assert_amended
from .market_quality import inspect_price_series
from .portfolio import price_return_months
from .security import attach_pollution, build_security_tables
from .universe import load_formations, market_candidates, scenario_grid, source_for_fill


@dataclass
class LockedInputs:
    policies: dict
    formations: dict
    scenarios: list
    factor_months: dict
    provenance: dict
    identity: dict
    events: dict
    filings: list


def locked_scenarios():
    primary = scenario_grid()[0]
    scenarios = scenario_grid()
    a1 = [(replace(primary,name="identity_R5"),"R5"),(replace(primary,name="exclude_moves_over_80"),"R6_quality")]
    return [(s,"R6") for s in scenarios]+[(s,p) for a,p in a1 for s in (a,replace(a,name=a.name+"_no_fill",fill=False))]


def rows(db, query):
    result=db.sql(query)
    names=[item[0] for item in result.description]
    return [dict(zip(names,row)) for row in result.fetchall()]


def price_policies(candidates, capture, cutoff):
    inspected = {ticker:inspect_price_series(raw,cutoff) for ticker,raw in capture.raw.items()
                 if capture.statuses[ticker]=="returned"}
    selected = {key:{} for key in ("R6","R5","R6_quality")}
    ticker_holders,returned,flagged=set(),set(),set()
    flags_by_symbol=set()
    for c in sorted(candidates,key=lambda c:(c.cik,c.national is not True,c.ticker)):
        ticker_holders.add(c.cik)
        info = inspected.get(c.ticker)
        if info is None:
            continue
        returned.add(c.cik)
        prices = info.observations
        r6 = flags(tuple(prices),FilingDates(c.first_10k_year,c.last_10k_year,None,True),cutoff)
        if r6 is None:
            continue
        if r6["R6"]:
            flagged.add(c.cik)
            flags_by_symbol.add(c.ticker)
        quotes={m:p for m,p in prices.items() if date(2010,1,1)<=m<cutoff}
        if c.collision or not quotes:
            continue
        selected["R5"].setdefault(c.cik,quotes)
        if not r6["R6"]:
            selected["R6"].setdefault(c.cik,quotes)
            if not (info.changes_above_80pct or info.changes_below_minus_80pct):
                selected["R6_quality"].setdefault(c.cik,quotes)
    return selected,{"ticker_holders":ticker_holders,"returned":returned,"flagged":flagged,
                     "flagged_symbols":len(flags_by_symbol),
                     "returned_symbols":len(inspected),"unpriced_symbols":len(capture.statuses)-len(inspected)}


def load_locked_inputs(root, database, amendment):
    _,tagged,_=assert_amended(root)
    if tagged!=amendment:
        raise ValueError("Run amendment differs from tagged A1")
    config=load_config(root/"config/pollution.yaml")
    digest_config=config_hash(config)
    if not config["link"]["fill_enabled"] or config["m3_active"]!="relaxed":
        raise ValueError("The locked build expects fill on and relaxed M3")
    cutoff=date.fromisoformat(amendment["date"]).replace(day=1)
    scenarios=locked_scenarios()
    formations={}
    events={}
    with duckdb.connect() as db, warnings.catch_warnings():
        warnings.filterwarnings("ignore",message="M4 uses the ECHO and FRS snapshot")
        attach_pollution(db,database)
        comments=db.sql("""SELECT comment FROM duckdb_tables()
            WHERE database_name='pollution' AND schema_name='main' AND table_name='issuer_year'""").fetchall()
        if comments!=[("config_sha256="+digest_config,)]:
            raise ValueError("Frozen pollution build config mismatch")
        build_security_tables(db)
        for scenario,policy in scenarios:
            if policy=="R6":
                formations[scenario.name]=load_formations(db,scenario,config)
            else:
                formations[scenario.name]=formations["primary" if scenario.fill else "primary_no_fill"]
        candidates=market_candidates(db,formations.values())
        for fill in (True,False):
            events[fill]=db.sql(f"""
                SELECT cik,event_date,max(assessed_penalty) AS assessed
                FROM {source_for_fill(fill)}.enforcement_case_links
                WHERE date_definition='settlement entered'
                GROUP BY cik,event_date ORDER BY cik,event_date
            """).fetchall()
        filings=[{"filing_table":table,**r} for table in ("b6_exit_coverage","b6_exit_fifths")
                 for r in rows(db,f"SELECT * FROM pollution.{table} ORDER BY ALL")]
    price_capture=capture_prices(root,candidates,cache_only=True)
    policies,identity=price_policies(candidates,price_capture,cutoff)
    captured=capture_factors(root,cache_only=True)
    parsed={k:monthly_factors(captured.raw[k],FILES[k][1]) for k in FILES}
    factor_months=align_factors(parsed["ff5"],parsed["momentum"],price_return_months(policies["R6"]))
    factor_months={m:v for m,v in factor_months.items() if date(2012,1,1)<=m<cutoff}
    if not factor_months:
        raise ValueError("Frozen common factor calendar is empty")
    with Path(database).open("rb") as stream:
        database_hash=file_digest(stream,"sha256").hexdigest()
    # The inputs have already passed their private per-file checksums.
    universe_hash=digest("\n".join(f"{k}:{digest(v)}" for k,v in sorted(price_capture.raw.items())).encode())
    meta={"config_sha256":digest_config,"config_file_sha256":digest((root/"config/pollution.yaml").read_bytes()),
          "pollution_database_sha256":database_hash,"price_inputs_sha256":universe_hash,
          "price_cutoff_exclusive":str(cutoff)}
    for key,v in captured.vintages.items():
        meta[key+"_last_modified"]=v["last_modified"]
        meta[key+"_sha256"]=v["sha256"]
    return LockedInputs(policies,formations,scenarios,factor_months,meta,identity,events,filings)
