"""Execute preregistered analyses and export only aggregate tables."""

import csv
import io
from pathlib import Path

from .cache import atomic_write
from .events import event_study
from .lock import CACHE_ROOTS
from .placebo import placebo_distribution
from .portfolio import build_portfolios
from .regression import regress_portfolios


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


def run_real(root,pollution_db,output,*,resume=False,stop_after=5,commit=False):
    from .locked_checkpoint import run_checkpoints

    return run_checkpoints(root,pollution_db,output,resume=resume,stop_after=stop_after,commit=commit)
