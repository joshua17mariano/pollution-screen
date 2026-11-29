"""Replay only the locked placebo calculation for the public alpha-draw export."""

from collections import defaultdict
from decimal import Decimal, localcontext
import json

import numpy as np

from .backtest.cache import atomic_write, digest
from .backtest.factors import FIVE
from .backtest.lock import assert_amended
from .backtest.locked_checkpoint import decode_private
from .backtest.locked_inputs import load_locked_inputs
from .backtest.placebo import PLACEBO_DRAWS, PLACEBO_SEED, placebo_months
from .backtest.regression import design
from .site_cards import DATABASE
from .site_data import (
    DESTINATION, PLACEBO_EXPORT, PLACEBO_EXPORT_SHA256, ROOT, envelope, json_bytes, manifest, results_exports,
)

REPLAY_TIMESTAMP = "2026-11-29T10:45:53Z"


def fit_draws(inputs, scenario, baseline):
    """Use the locked Stage 5 shuffle, calendar, mask grouping and intercept scale."""
    factors = inputs.factor_months
    simulated = placebo_months(inputs.formations[scenario.name], inputs.policies["R6"],
                               factors, baseline, scenario, PLACEBO_DRAWS,
                               np.random.default_rng(PLACEBO_SEED))
    periods = sorted(simulated)
    draws = np.full(PLACEBO_DRAWS, np.nan)
    if not periods:
        return draws
    path = np.stack([simulated[period] for period in periods], axis=1)
    by_mask = defaultdict(list)
    for index, values in enumerate(path):
        by_mask[np.isfinite(values).tobytes()].append(index)
    for group in by_mask.values():
        valid = np.isfinite(path[group[0]])
        if np.count_nonzero(valid) <= len(FIVE) + 1:
            continue
        matrix = design([period for period, used in zip(periods, valid) if used], factors, FIVE)
        if np.linalg.matrix_rank(matrix) == matrix.shape[1]:
            draws[group] = 1200 * (path[group][:, valid] @ np.linalg.pinv(matrix)[0])
    return draws


def differences(draws, summary):
    usable = draws[np.isfinite(draws)]
    if len(draws) != summary["draws"] or len(usable) != summary["estimated_draws"]:
        return ["draw count differs"]
    if not len(usable):
        return ["no finite draws"]
    low, median, high = np.quantile(usable, [.025, .5, .975])
    observed = {
        "mean_alpha_pct": float(usable.mean()), "sd_alpha_pct": float(usable.std()),
        "median_alpha_pct": float(median), "percentile_2_5_pct": float(low),
        "percentile_97_5_pct": float(high),
    }
    with localcontext() as context:
        context.prec = 40
        return [f"{key}: committed {summary[key]}, replay {value}"
                for key, value in observed.items()
                if Decimal(str(value)).quantize(Decimal(str(summary[key]))) != Decimal(str(summary[key]))]


def replay():
    _, amendment, tags = assert_amended(ROOT)
    run = manifest()
    if run["tags"] != tags:
        raise ValueError("Replay tag metadata differs from Build 4c")
    summary = results_exports(run)["placebo_summary"]
    if json.loads((DESTINATION / "placebo_summary.json").read_bytes()) != summary:
        raise ValueError("Site placebo summary differs from Build 4c")
    state_dir = ROOT / "data/build/analysis_4c_checkpoint"
    state = json.loads((state_dir / "run.json").read_bytes())
    raw = (state_dir / "private_5.json").read_bytes()
    if (state["complete"] != run["complete"] or state["inputs"] != run["inputs"]
            or state["tags"] != tags or state["hashes"] != run["hashes"]
            or digest(raw) != state["private_hashes"]["5"]):
        raise ValueError("Private placebo baseline checkpoint differs from Build 4c")
    private = decode_private(raw)
    inputs = load_locked_inputs(ROOT, DATABASE, amendment)
    if inputs.provenance != run["inputs"]:
        raise ValueError("Cached input hashes differ from Build 4c")

    summaries = {row["fill_enabled"]: row for row in summary["records"]}
    scenarios = [(scenario, policy) for scenario, policy in inputs.scenarios
                 if scenario.name in {"primary", "primary_no_fill"}]
    if ({scenario.fill for scenario, _ in scenarios} != {True, False}
            or len(scenarios) != 2 or set(summaries) != {True, False}):
        raise ValueError("Replay requires both locked fill settings")
    rows = []
    errors = []
    for scenario, policy in scenarios:
        expected = summaries[scenario.fill]
        if (policy != "R6" or expected["seed"] != PLACEBO_SEED or expected["draws"] != PLACEBO_DRAWS
                or expected["scenario"] != scenario.name):
            raise ValueError("Placebo replay scenario differs from the locked summary")
        baseline = private["headline"]["U"] if scenario.fill else private["no_fill_U"]
        draws = fit_draws(inputs, scenario, baseline)
        errors.extend(f"Fill {'on' if scenario.fill else 'off'} {message}"
                      for message in differences(draws, expected))
        rows.extend(dict(fill_enabled=scenario.fill, draw=index,
                         annual_alpha_pct=float(alpha) if np.isfinite(alpha) else None)
                    for index, alpha in enumerate(draws, start=1))
    if errors:
        raise ValueError("\n".join(errors))

    payload = envelope(summary["source_file"], summary["source_sha256"],
                       seed=PLACEBO_SEED, records=rows)
    payload["build_timestamp"] = REPLAY_TIMESTAMP
    return payload


if __name__ == "__main__":
    raw = json_bytes(replay())
    if digest(raw) != PLACEBO_EXPORT_SHA256:
        raise ValueError("Replay statistics matched but draw bytes differ from the approved export")
    atomic_write(DESTINATION / f"{PLACEBO_EXPORT}.json", raw)
    print("Placebo replay matched all five statistics for each fill setting.")
