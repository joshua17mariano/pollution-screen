"""Monthly factor regressions, calendar-aware Newey-West and T1 inference."""

from math import sqrt
from statistics import NormalDist

import numpy as np

from .factors import FIVE
from .portfolio import PORTFOLIOS, SPREADS, portfolio_flags


NW_LAGS = 6
NORMAL = NormalDist()
Z_95 = NORMAL.inv_cdf(.975)
Z_POWER = NORMAL.inv_cdf(.80)


def ordinal(when):
    return 12 * when.year + when.month


def design(periods, factors, names):
    return np.array([[1., *(factors[period][key] for key in names)] for period in periods])


def newey_west(y, x, periods, lags=NW_LAGS):
    if len(y) <= x.shape[1] or np.linalg.matrix_rank(x) < x.shape[1]:
        raise ValueError("Insufficient observations or rank for factor model")
    if len(set(periods)) != len(periods) or list(periods) != sorted(periods):
        raise ValueError("Regression months must be unique and ordered")
    if not np.isfinite(y).all() or not np.isfinite(x).all():
        raise ValueError("Regression inputs must be finite")
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    residual = y - x @ beta
    scores = x * residual[:, None]
    meat = scores.T @ scores
    by_month = {ordinal(when): i for i, when in enumerate(periods)}
    for lag in range(1, lags + 1):
        pairs = [(i, by_month[ordinal(when) - lag]) for i, when in enumerate(periods)
                 if ordinal(when) - lag in by_month]
        if pairs:
            current, previous = zip(*pairs)
            cross = scores[list(current)].T @ scores[list(previous)]
            meat += (1 - lag / (lags + 1)) * (cross + cross.T)
    inv = np.linalg.inv(x.T @ x)
    covariance = inv @ meat @ inv * (len(y) / (len(y) - x.shape[1]))
    return beta, covariance, residual


def locked_decision(lower_annual_pct, upper_annual_pct, lock):
    margin = float(lock["margin_annual_percent"])
    reference = float(lock["reference_annual_percent"])
    return lower_annual_pct > margin, not lower_annual_pct <= reference <= upper_annual_pct


def max_drawdown(returns):
    wealth = np.append(1., np.cumprod(1. + np.asarray(returns)))
    return float(np.max(1. - wealth / np.maximum.accumulate(wealth)))


def infer(series, factors, names, lock, *, long_only, legs, headline=False):
    periods = sorted(set(series) & set(factors))
    row = {"months": len(periods), "first_month": periods[0] if periods else None,
           "last_month": periods[-1] if periods else None, "nw_lags": NW_LAGS}
    if len(periods) <= len(names) + 1:
        return {**row, "status": "NOT VERIFIED: insufficient factor observations"}
    x = design(periods, factors, names)
    y = np.array([series[p] - (factors[p]["RF"] if long_only else 0.) for p in periods])
    try:
        beta, covariance, residual = newey_west(y, x, periods)
    except ValueError as error:
        return {**row, "status": f"NOT VERIFIED: {error}"}
    alpha = float(beta[0]) * 1200
    standard_error = sqrt(max(0., float(covariance[0, 0]))) * 1200
    lo, hi = alpha - Z_95 * standard_error, alpha + Z_95 * standard_error
    p_value = 2 * NORMAL.cdf(-abs(alpha / standard_error)) if standard_error else float(alpha == 0)
    sigma = float(np.std(residual, ddof=x.shape[1]))
    fit = {**row, "status": "estimated", "annual_alpha_pct": alpha,
           "ci_lower_pct": lo, "ci_upper_pct": hi, "alpha_p_value": p_value,
           "minimum_detectable_annual_pct": 1200 * (Z_95 + Z_POWER) * sigma / sqrt(len(y))}
    fit.update({f"beta_{key}": float(value) for key, value in zip(names, beta[1:])})
    left, right = legs
    common = [p for p in periods if p in left and p in right]
    if common:
        active = [left[p] - right[p] for p in common]
        fit["tracking_error_annual_pct"] = 100 * sqrt(12) * float(np.std(active, ddof=1)) if len(common)>1 else None
        fit["max_drawdown_difference_pct_points"] = 100 * (max_drawdown([left[p] for p in common])
                                                           - max_drawdown([right[p] for p in common]))
    if headline:
        fit["passes_locked_margin"], fit["excludes_locked_reference"] = locked_decision(lo, hi, lock)
        fit["margin_annual_pct"] = float(lock["margin_annual_percent"])
        fit["reference_annual_pct"] = float(lock["reference_annual_percent"])
    return fit


def holm(values):
    ordered = sorted(values, key=lambda key: (values[key], key))
    running = 0.
    result = {}
    for position, key in enumerate(ordered):
        running = max(running, min(1., (len(ordered) - position) * values[key]))
        result[key] = running
    return result


def regress_portfolios(series, factors, lock, scenario, mode, *, labels=None, long_only_decision=False):
    names = (*FIVE, "Mom") if scenario.momentum else FIVE
    results = []
    for label in ((*PORTFOLIOS,*SPREADS) if labels is None else labels):
        long_only = label in PORTFOLIOS
        a, b = (label, "U") if long_only else SPREADS[label]
        fit = infer(series[label], factors, names, lock, long_only=long_only,
                    legs=(series[a], series[b]), headline=label == "T1" or (long_only_decision and label in ("S","U")))
        results.append({**portfolio_flags(scenario, mode), "series": label, "model": "FF5+Mom" if scenario.momentum else "FF5",
                        **fit})
    secondary = {label: next((row.get("alpha_p_value", 1.) for row in results if row["series"] == label),1.)
                 for label in ("T2", "T3", "T4")}
    adjusted = holm(secondary)
    for row in results:
        if row["series"] in adjusted and row["status"] == "estimated":
            row["holm_p_value"] = adjusted[row["series"]]
    return results
