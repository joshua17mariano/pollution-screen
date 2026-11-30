"""Market data gate diagnostics with aggregate counts only."""

import csv
import io
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from math import isfinite

from .factors import FILES, monthly_factor_rows
from .prices import choose_price_series, month, next_month
from .security import series_identity_flag


@dataclass(frozen=True)
class PriceQuality:
    observations: dict
    duplicate_dates: bool
    duplicate_months: bool
    nonpositive_prices: bool
    interior_gap: bool
    changes_above_80pct: int
    changes_below_minus_80pct: int
    adjusted_differs_from_close: bool
    extreme_calendar_months: frozenset


def number(value):
    if value in (None, ""):
        return None
    result = float(value)
    return result if isfinite(result) else None


def inspect_price_series(raw, as_of_month=None):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    if not {"Date", "Adj Close"}.issubset(reader.fieldnames or []):
        raise ValueError("Expected Yahoo calendar dates and adjusted close")
    dates = Counter()
    source_months = Counter()
    valid = {}
    nonpositive = adjusted = False
    for row in reader:
        when = date.fromisoformat(row["Date"][:10])
        period = month(when)
        dates[when] += 1
        source_months[period] += 1
        value, close = number(row["Adj Close"]), number(row.get("Close"))
        nonpositive |= (value is not None and value <= 0) or (close is not None and close <= 0)
        if value is not None and close is not None:
            adjusted |= value != close
        if value is not None and value > 0:
            valid[period] = value

    quotes = {p: valid[p] for p in sorted(valid) if source_months[p] == 1}
    high = low = 0
    gap = False
    extreme_months = set()
    periods = list(quotes)
    for previous, current in zip(periods, periods[1:]):
        if next_month(previous) != current:
            gap = True
            continue
        if as_of_month and current >= as_of_month:
            continue
        # Compare prices directly. No return values are calculated or retained.
        up = quotes[current] > 1.8 * quotes[previous]
        down = quotes[current] < .2 * quotes[previous]
        high += up
        low += down
        if up or down:
            extreme_months.add(current)
    return PriceQuality(quotes, any(n>1 for n in dates.values()), any(n>1 for n in source_months.values()),
                        nonpositive, gap, high, low, adjusted, frozenset(extreme_months))


def price_quality_counts(inspections):
    samples = list(inspections.values())
    def count(attribute):
        return sum(bool(getattr(s, attribute)) for s in samples) if samples else None

    extreme = [s.changes_above_80pct+s.changes_below_minus_80pct for s in samples]
    return {
        "returned_series_inspected": len(samples),
        "series_with_duplicate_dates": count("duplicate_dates"),
        "series_with_duplicate_calendar_months": count("duplicate_months"),
        "series_with_nonpositive_prices": count("nonpositive_prices"),
        "series_with_interior_gap": count("interior_gap"),
        "series_with_changes_beyond_80pct": sum(n>0 for n in extreme) if samples else None,
        "months_with_changes_beyond_80pct": sum(extreme) if samples else None,
        "calendar_months_with_any_change_beyond_80pct":len(set().union(*(s.extreme_calendar_months for s in samples)))
            if samples else None,
        "series_months_with_increase_beyond_80pct":sum(s.changes_above_80pct for s in samples) if samples else None,
        "series_months_with_decrease_beyond_80pct":sum(s.changes_below_minus_80pct for s in samples) if samples else None,
        "series_with_increase_beyond_80pct": count("changes_above_80pct"),
        "series_with_decrease_beyond_80pct": count("changes_below_minus_80pct"),
        "series_with_adjustment": count("adjusted_differs_from_close"),
        "status": "observed for returned series" if samples else "NOT VERIFIED",
    }


def holding_dates(formation):
    if formation.month != 12 or formation.day != 31:
        raise ValueError("Expected a December 31 formation")
    return {date(formation.year+1, month, 1) for month in range(1,13)}


def formation_counts(memberships, benchmark, candidates, capture, inspections, as_of_month):
    by_cik = defaultdict(set)
    old = {(r["formation_date"],r["grouping"],r["fill_enabled"]): r for r in benchmark}
    for candidate in candidates:
        by_cik[candidate.cik].add(candidate.ticker)
    by_symbol = {ticker:q.observations for ticker,q in inspections.items()}
    usable, _, _ = choose_price_series(candidates, by_symbol)
    completed = {cik:{when for when in series if when < as_of_month} for cik,series in usable.items()}
    last_completed_sample = max((m for months in completed.values() for m in months), default=None)
    returned = {ticker for ticker,status in capture.statuses.items() if status=="returned"}
    resolved = {ticker for ticker,status in capture.statuses.items() if status in ("returned","empty")}
    conflicts = set()
    affected = set()
    for candidate in candidates:
        series = by_symbol.get(candidate.ticker, {})
        if series and series_identity_flag(min(series),max(series),candidate.first_10k_year,
                                           candidate.last_10k_year)=="possible ticker reuse":
            conflicts.add(candidate.ticker)
            affected.add(candidate.cik)
    affected_formations = set()
    impacted_strata = 0
    report = []
    for key,ciks in sorted(memberships.items()):
        formation,group,fill = key
        row = old[key]
        hold = holding_dates(formation)
        start = month(formation)
        has_ticker = {c for c in ciks if by_cik[c]}
        at_start = {c for c in ciks if start in completed.get(c, set())}
        uncertain = {c for c in ciks if by_cik[c]-resolved}
        n_affected = ciks & affected
        affected_formations.update((cik,formation) for cik in n_affected)
        impacted_strata += len(n_affected)
        # A shared right edge is censored. An observed series end must precede
        # the latest completed month available elsewhere in the capture.
        ends = {c for c in at_start if last_completed_sample and
                min(hold)<=max(completed[c])<min(max(hold),last_completed_sample)}
        observed = bool(inspections) or not uncertain
        report.append({
            "formation_date": formation,"grouping": group,"fill_enabled": fill,"comparison_set":row["comparison_issuers"],
            "with_ticker_candidate":len(has_ticker),"phase_4a_with_ticker":row["with_ticker"],
            "phase_4a_no_ticker":row["no_ticker"],"with_ticker_delta":len(has_ticker)-row["with_ticker"],
            "with_returned_series":sum(bool(by_cik[c]&returned) for c in ciks) if observed else None,
            "with_formation_price":len(at_start) if observed else None,
            "with_full_holding_year":sum(hold<=completed[c] for c in at_start) if observed else None,
            "ends_during_holding_year":len(ends) if observed else None,
            "no_usable_formation_price":len(ciks-at_start-uncertain)+row["no_ticker"] if observed else None,
            "unverified_candidate_issuers":len(uncertain),
            "status":"NOT VERIFIED" if uncertain else "observed",
        })
    reuse = {"series_flagged_by_10k_year_bounds":len(conflicts) if inspections else None,
             "distinct_issuer_formations_affected":len(affected_formations) if inspections else None,
             "issuer_formation_strata_affected":impacted_strata if inspections else None,
             "status":"observed for returned series" if inspections else "NOT VERIFIED"}
    return report,reuse,last_completed_sample,{m for months in completed.values() for m in months}


def month_span(first,last):
    return (last.year-first.year)*12+last.month-first.month+1


def factor_quality(capture, formations, usable_price_months, price_status):
    details = []
    calendars = {}
    for key, (_, columns) in FILES.items():
        provenance = capture.vintages.get(key, {})
        status = capture.statuses.get(key,"not_attempted")
        parsed = monthly_factor_rows(capture.raw[key],columns) if key in capture.raw else None
        row = {"file":key,"status":"observed" if parsed else "NOT VERIFIED","capture_status":status,
               "last_modified":provenance.get("last_modified"),"sha256":provenance.get("sha256")}
        if parsed:
            calendars[key] = {d for d,fields in parsed.items() if all(v is not None for v in fields.values())}
            row.update(first_month=min(parsed),last_month=max(parsed),rows=len(parsed),
                       missing_values=sum(v is None for fields in parsed.values() for v in fields.values()),
                       months_with_field_abs_gt_50pct=sum(
                           any(v is not None and abs(v)>.5 for v in fields.values()) for fields in parsed.values()
                       ))
        details.append(row)
    factor_calendar = set.intersection(*calendars.values()) if len(calendars)==len(FILES) else None
    common = factor_calendar & usable_price_months if factor_calendar is not None else set()
    last = max(common,default=None)
    start = date(2012,1,1)
    overlap = {
        "formations_with_full_factor_holding_year":sum(holding_dates(f)<=factor_calendar for f in formations)
            if factor_calendar is not None else None,
        "formations_checked":len(formations),
        "last_month_common_to_factors_momentum_and_prices":last,
        "months_jan_2012_to_common_end":month_span(start,last) if last is not None and last>=start else None,
        "overlap_status":"observed" if last is not None and (
            price_status=="observed" or last==max(factor_calendar)
        ) else "NOT VERIFIED",
    }
    return details, overlap
