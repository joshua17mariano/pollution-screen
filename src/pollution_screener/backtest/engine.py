"""Execute preregistered analyses and export only aggregate tables."""

import csv
import io
from pathlib import Path

import duckdb

from ..rules import config_hash, load_config
from .cache import atomic_write
from .events import event_study
from .factors import load_real_factors
from .lock import CACHE_ROOTS, assert_locked
from .placebo import placebo_distribution
from .portfolio import build_portfolios, price_return_months
from .prices import load_real_prices
from .regression import regress_portfolios
from .security import attach_pollution, build_security_tables
from .universe import load_formations, load_settlement_events, market_candidates, scenario_grid


def evaluate(scenarios, formation_sets, prices, factors, lock, mode, events):
    if not factors:
        raise ValueError("No common price and factor months")
    tables = {k: [] for k in ("portfolio_counts", "monthly_portfolios", "regressions", "placebo", "enforcement_events")}
    stop = max(factors)
    for scenario in scenarios:
        formations = formation_sets[scenario.name]
        series, counts, monthly = build_portfolios(formations, prices, scenario, stop, mode)
        tables["portfolio_counts"].extend(counts)
        tables["monthly_portfolios"].extend(row for row in monthly if row["month"] in factors)
        tables["regressions"].extend(regress_portfolios(series, factors, lock, scenario, mode))
        if scenario.name in ("primary","primary_no_fill"):
            tables["placebo"].append(placebo_distribution(formations, prices, factors, series["U"], scenario, mode))
            tables["enforcement_events"].extend(
                event_study(events[scenario.fill], formations, prices, factors, scenario, mode)
            )
    return tables


def write_tables(tables, output, mode):
    # The writer sets the mode even on standalone status and provenance tables.
    for table, rows in sorted(tables.items()):
        keys = {"data_mode"} | {key for row in rows for key in row}
        fields = ["data_mode", *sorted(keys - {"data_mode"})]
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows({**row, "data_mode": mode} for row in rows)
        atomic_write(Path(output) / f"{table}.csv", stream.getvalue().encode("utf-8"))


def validate_output(root, output):
    output = Path(output).resolve()
    for relative in CACHE_ROOTS:
        cache = (Path(root) / relative).resolve()
        if output == cache or cache in output.parents:
            raise ValueError("Aggregate outputs must stay outside market cache directories")
    return output


def run_real(root, pollution_db, output):
    # This is the real entry point. Guard before opening a database or market cache.
    lock = assert_locked(root)
    output = validate_output(root, output)
    config = load_config(Path(root) / "config/pollution.yaml")
    if not config["link"]["fill_enabled"] or config["m3_active"] != "relaxed":
        raise ValueError("The real entry point expects the fill-on and relaxed-M3 base build")
    scenarios = scenario_grid()
    with duckdb.connect() as db:
        attach_pollution(db, pollution_db)
        actual = db.sql("""
            SELECT comment FROM duckdb_tables()
            WHERE database_name='pollution' AND schema_name='main' AND table_name='issuer_year'
        """).fetchall()
        if actual != [("config_sha256=" + config_hash(config),)]:
            raise ValueError("Pollution database config does not match the active build config")
        build_security_tables(db)
        formation_sets = {s.name: load_formations(db, s, config) for s in scenarios}
        candidates = market_candidates(db, formation_sets.values())
        events = {fill: load_settlement_events(db, fill) for fill in (True, False)}
        result = db.sql("""
            SELECT * FROM pollution.b6_exit_coverage ORDER BY fill_enabled,coverage_reason,coverage_detail
        """)
        columns = [col[0] for col in result.description]
        t5_counts = [dict(zip(columns, row)) for row in result.fetchall()]
    prices, price_coverage = load_real_prices(root, candidates)
    write_tables({"prices_coverage": [price_coverage]}, output, "real")
    factors, vintages = load_real_factors(root, price_return_months(prices))
    tables = evaluate(scenarios, formation_sets, prices, factors, lock, "real", events)
    tables["prices_coverage"] = [price_coverage]
    tables["factor_vintages"] = [{"factor_file": key, **meta} for key, meta in sorted(vintages.items())]
    tables["t5_filings_only"] = t5_counts
    write_tables(tables, output, "real")
