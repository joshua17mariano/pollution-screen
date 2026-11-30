"""Shuffle M2 within each annual group and fit the resulting active returns."""

from collections import defaultdict

import numpy as np

from .factors import FIVE
from .portfolio import formation_groups, formation_months, portfolio_flags
from .prices import month
from .regression import design


PLACEBO_DRAWS = 1000
PLACEBO_SEED = 20261127


def random_screen(groups, rng, draws):
    size = sum(map(len, groups))
    keep = np.ones((draws, size), dtype=bool)
    offset = 0
    for group in groups:
        count = len(group)
        parts = 3 if count >= 12 else 2
        excluded = count // parts
        order = np.argsort(rng.random((draws, count)), axis=1)
        keep[np.arange(draws)[:, None], offset + order[:, -excluded:]] = False
        offset += count
    return keep


def placebo_months(formations, prices, factors, baseline, scenario, draws, rng):
    simulated = {}
    for date, members in sorted(formations.items()):
        if date.year < scenario.first_formation_year:
            continue
        groups = [sorted(group, key=lambda m: m.cik) for group in formation_groups(members, scenario).values()]
        if not groups:
            continue
        symbols = [m.cik for group in groups for m in group]
        previous = month(date)
        series = [prices.get(cik, {}) for cik in symbols]
        weights = random_screen(groups, rng, draws) * np.array([previous in quotes for quotes in series])
        for period in formation_months(date, max(factors)):
            gross = np.array([quotes[period]/quotes[previous] if previous in quotes and period in quotes else 0.
                              for quotes in series])
            denominator = weights[:, gross>0].sum(axis=1)
            next_weights = weights * gross
            total = next_weights.sum(axis=1)
            values = np.full(draws, np.nan)
            np.divide(total, denominator, out=values, where=denominator>0)
            if period in factors and period in baseline:
                simulated[period] = values - 1. - baseline[period]
            weights = np.divide(next_weights, total[:, None], out=np.zeros_like(next_weights),
                                where=total[:, None]>0)
            previous = period
    return simulated


def placebo_distribution(formations, prices, factors, baseline, scenario, data_mode,
                         draws=PLACEBO_DRAWS, seed=PLACEBO_SEED):
    simulated = placebo_months(formations, prices, factors, baseline, scenario, draws, np.random.default_rng(seed))
    periods = sorted(simulated)
    by_mask = defaultdict(list)
    if periods:
        path = np.stack([simulated[period] for period in periods], axis=1)
        for i, values in enumerate(path):
            by_mask[np.isfinite(values).tobytes()].append(i)
    alphas = np.full(draws, np.nan)
    for group in by_mask.values():
        valid = np.isfinite(path[group[0]])
        if np.count_nonzero(valid) <= len(FIVE) + 1:
            continue
        matrix = design([p for p, used in zip(periods, valid) if used], factors, FIVE)
        if np.linalg.matrix_rank(matrix) == matrix.shape[1]:
            alphas[group] = 1200 * (path[group][:, valid] @ np.linalg.pinv(matrix)[0])
    usable = alphas[np.isfinite(alphas)]
    result = {**portfolio_flags(scenario, data_mode), "draws": draws, "estimated_draws": len(usable), "seed": seed}
    if len(usable):
        low, median, high = np.quantile(usable, [.025,.5,.975])
        result.update(mean_alpha_pct=float(usable.mean()), sd_alpha_pct=float(usable.std()),
                      percentile_2_5_pct=float(low), median_alpha_pct=float(median), percentile_97_5_pct=float(high))
    return result
