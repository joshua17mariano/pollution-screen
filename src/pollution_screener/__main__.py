"""Build the pollution screener DuckDB from cached inputs."""

import argparse
import json
import tempfile
from pathlib import Path

import duckdb

from .altman import ALTMAN_EXPORTS, build_altman, report_altman
from .diagnostics import DIAGNOSTIC_EXPORTS, build_quality_diagnostic
from .financial import FINANCIAL_EXPORTS, build_financial_inputs, report_financial_inputs, report_operating_tags
from .links import build_links
from .loaders import Loader, attach_metadata, load_reconciliation
from .panel import panel_for_scenario, prepare_panel
from .pounds import POUNDS_EXPORTS, build_pounds_scenarios
from .review import REVIEW_EXPORTS
from .scenarios import build_fill_sensitivity, build_linked_signals, report_fill
from .rules import config_hash, load_config
from .scoring import SCORE_EXPORTS, build_metrics, build_score
from .signals import build_signals, SIGNAL_EXPORTS
from .survivorship import EXIT_EXPORTS, build_exited
from .tickers import TICKER_EXPORTS, report_ticker_feasibility


def export(db, table: str, target: Path, order: str) -> None:
    db.execute(f"COPY (SELECT * FROM {table} ORDER BY {order}) TO ? (HEADER, FORMAT CSV)", [str(target)])


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clean", action="store_true", help="Remove the generated DuckDB file")
    parser.add_argument("--database", type=Path, default=Path("data/build/pollution.duckdb"))
    parser.add_argument("--outputs", type=Path, default=Path("outputs"))
    parser.add_argument("--cache", type=Path, default=Path("data/raw_samples"))
    parser.add_argument("--config", type=Path, default=Path("config/pollution.yaml"))
    parser.add_argument("--pool", type=Path, default=Path("config/issuer_pool.csv"))
    parser.add_argument("--baselines", type=Path, default=Path("config/audit_baselines.json"))
    parser.add_argument("--ledger", type=Path, default=Path("ledger/alias_ledger.csv"))
    parser.add_argument("--lower-offset", type=int, choices=(0, 1))
    parser.add_argument("--fill", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--f6-compat", action="store_true", help="Replay the pre-review formation build")
    return parser.parse_args()


def main() -> None:
    args = arguments()
    if args.clean:
        args.database.unlink(missing_ok=True)
        return
    config = load_config(args.config)
    m3_active = config.pop("m3_active")
    if args.f6_compat:
        if (args.database.resolve() == Path("data/build/pollution.duckdb").resolve()
                or args.outputs.resolve() == Path("outputs").resolve()):
            raise SystemExit("--f6-compat requires separate --database and --outputs paths")
        config.pop("usd_only")
    if args.lower_offset is not None:
        config["link"]["lower_offset"] = args.lower_offset
    if args.fill is not None:
        config["link"]["fill_enabled"] = args.fill
    baselines = json.loads(args.baselines.read_text())
    args.database.parent.mkdir(parents=True, exist_ok=True)
    args.outputs.mkdir(parents=True, exist_ok=True)
    staging = args.outputs / ".staging"
    staging.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.database.parent) as scratch, tempfile.TemporaryDirectory(dir=staging) as output_stage:
        path = Path(scratch) / "pollution.duckdb"
        stage = Path(output_stage)
        with duckdb.connect(str(path)) as db:
            db.execute("SET threads = 4")
            Loader(db, args.cache.resolve(), args.pool.resolve(), config, Path.cwd(), phase3b=not args.f6_compat).load()
            db.execute("CREATE TABLE load_reconciliation(measure VARCHAR, audit_count BIGINT, built_count BIGINT, difference BIGINT)")
            db.executemany("INSERT INTO load_reconciliation VALUES (?, ?, ?, ?)", load_reconciliation(db, baselines))
            prepare_panel(db, config)
            build_links(db, config, args.ledger, baselines, on_scenario=panel_for_scenario)
            if args.f6_compat:
                build_signals(db, config)
                metadata = attach_metadata(db, config)
            else:
                alternate = build_fill_sensitivity(db, config, m3_active)
                build_linked_signals(db, config, m3_active)
                report_fill(db, config, alternate, m3_active)
                build_financial_inputs(db)
                digest = config_hash({**config, "m3_active": m3_active})
                report_financial_inputs(db, digest)
                report_operating_tags(db)
                build_metrics(db)
                build_score(db, config, alternate)
                build_altman(db)
                report_altman(db, digest)
                build_quality_diagnostic(db, config["link"]["fill_enabled"])
                build_exited(db, config, alternate)
                report_ticker_feasibility(db, config)
                pounds_metadata = build_pounds_scenarios(db, config, m3_active)
                metadata = attach_metadata(db, {**config, "m3_active": m3_active})
                metadata["pounds_scenarios"] = pounds_metadata
                alternate_metadata = attach_metadata(db, {**alternate, "m3_active": m3_active}, schema="alternate_fill")
                metadata["alternate_fill"] = alternate_metadata
            exports = {
                "load_manifest": "table_name, source_file, source_member",
                "load_reconciliation": "measure",
                "link_summary": "lower_offset, fill_enabled, pool",
                "link_reconciliation": "population, measure",
                "issuer_year": "ry, cik",
                "panel_scenarios": "scenario, lower_offset, fill_enabled",
                **SIGNAL_EXPORTS,
            }
            if not args.f6_compat:
                exports.update(REVIEW_EXPORTS)
                exports.update(FINANCIAL_EXPORTS)
                exports.update(SCORE_EXPORTS)
                exports.update(ALTMAN_EXPORTS)
                exports.update(DIAGNOSTIC_EXPORTS)
                exports.update(EXIT_EXPORTS)
                exports.update(POUNDS_EXPORTS)
                exports.update(TICKER_EXPORTS)
                exports["b1_fill_counts"] = "formation_date, fill_enabled, grouping"
            for table, order in exports.items():
                export(db, table, stage / f"{table}.csv", order)
            metadata["csv_tables"] = {f"{table}.csv": metadata["config_sha256"] for table in exports}
            (stage / "table_metadata.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n")
        path.replace(args.database)
        for file in stage.iterdir():
            file.replace(args.outputs / file.name)
    print(f"Built {args.database} and {len(exports)} CSV tables")


if __name__ == "__main__":
    main()
