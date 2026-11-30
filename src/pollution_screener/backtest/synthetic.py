"""Invented inputs and acceptance checks for the preregistered engine."""

from datetime import date
from math import log

import numpy as np

from .engine import evaluate, validate_output, write_tables
from .factors import align_factors, invented_factors
from .lock import LOCK, assert_synthetic_cache_free, read_lock
from .portfolio import Member, Scenario, assignments, build_portfolios, price_return_months
from .prices import invented_prices, next_month
from .regression import regress_portfolios
from .universe import scenario_grid


FACTOR_SEED = 420401
PRICE_LEVEL_SEED = 420402
NOISE_SEED = 420403
TOLERANCE = .12
PLACEBO_TOLERANCE = .08
LOOKAHEAD_MINIMUM = .5
LAST_MONTH = date(2026, 9, 1)


def calendar():
    current = date(2012,1,1)
    dates = []
    while current <= LAST_MONTH:
        dates.append(current)
        current = next_month(current)
    return dates


def rank(year, ordinal):
    return (ordinal + 4 * (year-2011)) % 12


def members_for(year, scenario, shift_intensity=False):
    members = []
    for group in range(3):
        for index in range(13 if scenario.link_rule == "first_filing" else 12):
            if not scenario.fill and year >= 2022 and index == 11:
                continue
            position = rank(year + shift_intensity, index)
            mass = .6 if position == 0 else 2. + position**3
            if scenario.release == "min_pounds_floor" and mass < 1:
                continue
            if scenario.release == "exclude_gram_records" and position in (10,11):
                mass *= .2
            if scenario.release == "total_releases":
                mass += 3 * (index % 5)
            group_key = f"SIC:{20+group}" if scenario.grouping=="primary" or group==0 else "DIV:SYN"
            change = -(index % 5) / 10 if scenario.m3_rule=="relaxed" or index%4 != 0 else None
            case = (index+group)%4==0 and (scenario.lag==0 or index%2==0)
            members.append(Member(f"SYN{group:02}{index:02}", group_key, log(mass), change, case,
                                  2 if index==8 else 4, .3 if index==6 else 0.))
    return members


def fixture_formations(scenario, *, shifted=False):
    return {date(y,12,31): members_for(y, scenario, shifted) for y in range(2011,2026)}


def fixture_prices(factors, annual_cost):
    rng = np.random.default_rng(NOISE_SEED)
    dirty_per_month = .04/12
    middle_per_month = 2 * (dirty_per_month + 3*annual_cost/1200)
    levels = (0., middle_per_month, dirty_per_month)
    changes = {}
    beta = {"Mkt-RF": .65, "SMB": .20, "HML": -.10, "RMW": .15, "CMA": -.08}
    for group in range(3):
        for index in range(13):
            returns = {}
            for when, row in factors.items():
                shared = row["RF"] + sum(row[k]*weight for k,weight in beta.items())
                position = rank(when.year-1,index)
                returns[when] = shared + levels[position//4] + float(rng.normal(0, .001))
            changes[f"SYN{group:02}{index:02}"] = returns
    return invented_prices(changes, PRICE_LEVEL_SEED)


def fit_primary(formations, prices, factors, lock):
    scenario = Scenario()
    series, _, _ = build_portfolios(formations, prices, scenario, max(factors), "synthetic")
    return {r["series"]: r for r in regress_portfolios(series, factors, lock, scenario, "synthetic")}


def validation_rows(lock, factors, tables, formations, prices):
    headline = next(r for r in tables["regressions"] if r["scenario"]=="primary" and r["series"]=="T1")
    dirty = next(r for r in tables["regressions"] if r["scenario"]=="primary" and r["series"]=="T3")
    placebo = next(r for r in tables["placebo"] if r["scenario"]=="primary")
    checks = []

    def close_to(label, expected, observed, tolerance, **details):
        checks.append({"check": label, "expected_pct": expected, "observed_pct": observed,
                       "tolerance_pct_points": tolerance, "passed": abs(expected-observed)<=tolerance, **details})

    close_to("planted T1 screen cost", -.9, headline["annual_alpha_pct"], TOLERANCE)
    close_to("planted dirty minus clean", 4., dirty["annual_alpha_pct"], TOLERANCE)
    for planted, expected in ((0.,True),(-1.,True),(-3.,False)):
        result = fit_primary(formations, fixture_prices(factors, planted), factors, lock)["T1"]
        observed = result["passes_locked_margin"]
        close_to(f"locked margin at planted {planted:g}%", planted, result["annual_alpha_pct"], TOLERANCE,
                 expected_margin_pass=expected, observed_margin_pass=observed,
                 lower_ci_pct=result["ci_lower_pct"], upper_ci_pct=result["ci_upper_pct"])
        checks[-1]["passed"] = checks[-1]["passed"] and expected == observed
    close_to("placebo centered at zero", 0., placebo["mean_alpha_pct"], PLACEBO_TOLERANCE,
             draws=placebo["estimated_draws"])
    checks[-1]["passed"] = checks[-1]["passed"] and placebo["estimated_draws"]==1000

    shifted = fit_primary(fixture_formations(Scenario(), shifted=True), prices, factors, lock)["T1"]
    difference = abs(shifted["annual_alpha_pct"]-headline["annual_alpha_pct"])
    disjoint = (shifted["ci_lower_pct"]>headline["ci_upper_pct"]
                or headline["ci_lower_pct"]>shifted["ci_upper_pct"])
    checks.append({"check":"one-year forward signal changes T1", "observed_pct":shifted["annual_alpha_pct"],
                   "absolute_change_pct_points":difference,"minimum_change_pct_points":LOOKAHEAD_MINIMUM,
                   "lower_ci_pct":shifted["ci_lower_pct"], "upper_ci_pct":shifted["ci_upper_pct"],
                   "passed":difference>=LOOKAHEAD_MINIMUM and disjoint})

    first = min(formations)
    selected = sorted(assignments(formations[first],Scenario())["S"])
    incomplete = {cik: values.copy() for cik,values in prices.items()}
    incomplete[selected[0]].pop(date(2011,12,1))
    incomplete[selected[1]].pop(date(2012,7,1))
    _, coverage, months = build_portfolios(formations, incomplete, Scenario(), max(factors), "synthetic")
    first_counts = [r for r in coverage if r["formation"]==first and r["portfolio"] in ("S","U")]
    valid = all(r["no_formation_price"]==1 and r["exited"]==1 for r in first_counts)
    for r in first_counts:
        valid &= all(m["issuer_count"] == r["started"] - (m["month"].month >= 7)
                     for m in months if m["formation"] == first and m["portfolio"]==r["portfolio"])
    checks.append({"check":"formation drop and permanent holding-year exit in S and U",
                   "formation_drops_s":next(r["no_formation_price"] for r in first_counts if r["portfolio"]=="S"),
                   "formation_drops_u":next(r["no_formation_price"] for r in first_counts if r["portfolio"]=="U"),
                   "holding_exits_s":next(r["exited"] for r in first_counts if r["portfolio"]=="S"),
                   "holding_exits_u":next(r["exited"] for r in first_counts if r["portfolio"]=="U"),
                   "passed":valid})
    return checks


def run_synthetic(root, output):
    # Inspect only cache path metadata. Synthetic mode never opens the pollution or market cache.
    assert_synthetic_cache_free(root)
    output = validate_output(root, output)
    lock = read_lock(root / LOCK)
    scenarios = scenario_grid()
    formation_sets = {s.name:fixture_formations(s) for s in scenarios}
    factors = invented_factors(calendar(), FACTOR_SEED)
    prices = fixture_prices(factors, -.9)
    factors = align_factors(factors, {m:{"Mom":x["Mom"]} for m,x in factors.items()}, price_return_months(prices))
    events = {fill:[(f"SYN{group:02}{i:02}",date(year,6,17))
                    for year in range(2012,2027) for group in range(3) for i in (0,4,8)]
              for fill in (True,False)}
    tables = evaluate(scenarios, formation_sets, prices, factors, lock, "synthetic", events)
    checks = validation_rows(lock,factors,tables,formation_sets["primary"],prices)
    tables["validation"] = checks
    tables["prices_coverage"] = [{"requested_symbols": len(prices), "returned_symbols": len(prices),
                                "missing_symbols":0, "price_level_seed":PRICE_LEVEL_SEED, "noise_seed":NOISE_SEED}]
    tables["factor_vintages"] = [{"source":"invented", "factor_seed":FACTOR_SEED,
                                "first_month":min(factors), "last_month":max(factors), "months":len(factors)}]
    tables["t5_filings_only"] = [{"status":"NOT STARTED: no invented exit filings are required for this validation"}]
    write_tables(tables, output, "synthetic")
    if not all(check["passed"] for check in checks):
        raise ValueError("Synthetic validation has a failed acceptance check")
