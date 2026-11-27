"""Descriptive enforcement event windows on a common monthly calendar."""

from collections import defaultdict
from datetime import date
from math import fsum

from .portfolio import portfolio_flags
from .prices import month


def month_offset(day, offset):
    index = day.year*12 + day.month - 1 + offset
    return date(index//12, index%12 + 1, 1)


def event_study(events, formations, prices, factors, scenario, mode):
    groups = {day: {m.cik for m in members} for day, members in formations.items()}
    excess = defaultdict(list)
    for cik, event in sorted(set(events)):
        formation = date(event.year-1, 12, 31)
        if cik not in groups.get(formation, set()):
            continue
        quotes = prices.get(cik, {})
        for k in range(-3,4):
            period = month_offset(month(event), k)
            previous = month_offset(period, -1)
            if period in factors and period in quotes and previous in quotes:
                excess[k].append(quotes[period]/quotes[previous] - 1. - factors[period]["RF"])
    return [{**portfolio_flags(scenario, mode), "event_month_offset": k, "observations": len(excess[k]),
             "mean_excess_return": fsum(excess[k])/len(excess[k]) if excess[k] else None}
            for k in range(-3,4)]
