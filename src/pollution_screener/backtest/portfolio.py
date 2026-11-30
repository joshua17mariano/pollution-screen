"""Equal-weight annual formations and buy-and-hold monthly portfolio returns."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from math import fsum

from .prices import month, next_month


PORTFOLIOS = ("U", "S", "clean", "dirty", "improver", "worsener", "enforcement", "no_enforcement")
SPREADS = {
    "T1": ("S", "U"), "T2": ("improver", "worsener"), "T3": ("dirty", "clean"),
    "T3_T1_reverse": ("U", "S"), "T4": ("enforcement", "no_enforcement"),
}


@dataclass(frozen=True)
class Scenario:
    name: str = "primary"
    grouping: str = "primary"
    fill: bool = True
    m3_rule: str = "relaxed"
    lag: int = 0
    quintiles: bool = False
    first_formation_year: int = 2011
    min_plants: int = 0
    max_form_a: float = 1.0
    release: str = "onsite"
    link_rule: str = "original_10k"
    last_return_year: int = 9999
    momentum: bool = False


@dataclass(frozen=True)
class Member:
    cik: str
    group: str
    intensity: float
    m3_change: float | None
    enforcement: bool
    plants: int
    form_a: float | None


def buckets(ranked, number):
    """Match NTILE ordering and assign the first remainder buckets one extra name."""
    quotient, remainder = divmod(len(ranked), number)
    result = []
    start = 0
    for i in range(number):
        end = start + quotient + (i < remainder)
        result.append(ranked[start:end])
        start = end
    return result


def formation_groups(members, scenario):
    groups = defaultdict(list)
    for m in members:
        if m.plants < scenario.min_plants:
            continue
        if m.form_a is not None and m.form_a > scenario.max_form_a:
            continue
        groups[m.group].append(m)
    return {key: group for key, group in sorted(groups.items()) if len(group) >= 10}


def assignments(members, scenario):
    portfolios = {name: set() for name in PORTFOLIOS}
    for group in formation_groups(members, scenario).values():
        ranked = sorted(group, key=lambda m: (m.intensity, m.cik))
        if scenario.quintiles:
            partitions = 5
        else:
            partitions = 3 if len(group) >= 12 else 2
        intensity_groups = buckets(ranked, partitions)
        portfolios["U"].update(m.cik for m in group)
        portfolios["S"].update(m.cik for part in intensity_groups[:-1] for m in part)
        if len(group) >= 12:
            terciles = buckets(ranked, 3)
            portfolios["clean"].update(m.cik for m in terciles[0])
            portfolios["dirty"].update(m.cik for m in terciles[-1])
        improvement = sorted((m for m in group if m.m3_change is not None),
                             key=lambda m: (m.m3_change, m.cik))
        if len(improvement) >= 3:
            terciles = buckets(improvement, 3)
            portfolios["improver"].update(m.cik for m in terciles[0])
            portfolios["worsener"].update(m.cik for m in terciles[-1])
        for m in group:
            key = "enforcement" if m.enforcement else "no_enforcement"
            portfolios[key].add(m.cik)
    return portfolios


def formation_months(formation, last_month):
    if formation.month != 12 or formation.day != 31:
        raise ValueError("Expected a December 31 formation")
    return [date(formation.year + 1, i, 1) for i in range(1, 13)
            if date(formation.year + 1, i, 1) <= last_month]


def holding_returns(names, formation, prices, last_month):
    """Return cumulative membership counts and returns to the common sample end."""
    starting = month(formation)
    initial = {name for name in names if starting in prices.get(name, {})}
    weights = dict.fromkeys(sorted(initial), 1 / len(initial)) if initial else {}
    previous = starting
    monthly, exits = {}, 0
    for current in formation_months(formation, last_month):
        adjusted = {}
        for name, weight in weights.items():
            quotes = prices[name]
            if current in quotes:
                adjusted[name] = weight * quotes[current] / quotes[previous]
        exits += len(weights) - len(adjusted)
        if not adjusted:
            break
        surviving_weight = fsum(weights[name] for name in adjusted)
        end_value = fsum(adjusted.values())
        monthly[current] = (end_value / surviving_weight - 1, len(adjusted))
        weights = {name: value / end_value for name, value in adjusted.items()}
        previous = current
    return monthly, len(names) - len(initial), len(initial), exits


def portfolio_flags(scenario, data_mode):
    return {"scenario": scenario.name, "grouping": scenario.grouping, "fill_enabled": scenario.fill,
            "m3_rule": scenario.m3_rule, "enforcement_lag_days": scenario.lag,
            "release": scenario.release, "link_rule": scenario.link_rule, "quintiles": scenario.quintiles,
            "first_formation_year": scenario.first_formation_year, "last_return_year": scenario.last_return_year,
            "minimum_plants": scenario.min_plants, "maximum_form_a": scenario.max_form_a, "data_mode": data_mode}


def build_portfolios(formations, prices, scenario, last_month, data_mode, portfolio_names=PORTFOLIOS):
    flags = portfolio_flags(scenario, data_mode)
    last_month = min(last_month, date(scenario.last_return_year, 12, 1))
    series = {name: {} for name in portfolio_names}
    coverage, monthly_rows = [], []
    for formation, members in sorted(formations.items()):
        if formation.year < scenario.first_formation_year or not formation_months(formation, last_month):
            continue
        names = assignments(members, scenario)
        for name in portfolio_names:
            selected = names[name]
            monthly, dropped, started, exits = holding_returns(selected, formation, prices, last_month)
            coverage.append({**flags, "formation": formation, "portfolio": name, "eligible": len(selected),
                             "no_formation_price": dropped, "started": started, "exited": exits,
                             "months_with_return": len(monthly)})
            for period, (value, count) in monthly.items():
                series[name][period] = value
                monthly_rows.append({**flags, "formation": formation, "month": period, "portfolio": name,
                                     "monthly_return": value, "issuer_count": count})
    membership = {(r["portfolio"],r["month"]): r["issuer_count"] for r in monthly_rows}
    for label, (long_leg, short_leg) in SPREADS.items():
        if long_leg not in series or short_leg not in series:
            continue
        common = set(series[long_leg]) & set(series[short_leg])
        series[label] = {period: series[long_leg][period] - series[short_leg][period] for period in sorted(common)}
        for period,value in series[label].items():
            monthly_rows.append({**flags,"formation":date(period.year-1,12,31),"month":period,"portfolio":label,
                                 "monthly_return":value,"long_issuer_count":membership[long_leg,period],
                                 "short_issuer_count":membership[short_leg,period]})
    return series, coverage, monthly_rows


def price_return_months(prices):
    return {next_month(previous) for series in prices.values() for previous in series if next_month(previous) in series}
