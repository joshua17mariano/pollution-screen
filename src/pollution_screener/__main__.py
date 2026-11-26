"""Build the pollution screener DuckDB from cached inputs."""

import argparse
import json
import tempfile
from pathlib import Path

import duckdb

from .loaders import Loader, attach_metadata, load_reconciliation
from .rules import load_config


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
    return parser.parse_args()


def main() -> None:
    args = arguments()
    if args.clean:
        args.database.unlink(missing_ok=True)
        return
    config = load_config(args.config)
    baselines = json.loads(args.baselines.read_text())
    args.database.parent.mkdir(parents=True, exist_ok=True)
    args.outputs.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.database.parent) as scratch, tempfile.TemporaryDirectory(dir=args.outputs) as output_stage:
        path = Path(scratch) / "pollution.duckdb"
        stage = Path(output_stage)
        with duckdb.connect(str(path)) as db:
            db.execute("SET threads = 4")
            Loader(db, args.cache.resolve(), args.pool.resolve(), config, Path.cwd()).load()
            db.execute("CREATE TABLE load_reconciliation(measure VARCHAR, audit_count BIGINT, built_count BIGINT, difference BIGINT)")
            db.executemany("INSERT INTO load_reconciliation VALUES (?, ?, ?, ?)", load_reconciliation(db, baselines))
            metadata = attach_metadata(db, config)
            exports = {
                "load_manifest": "table_name, source_file, source_member",
                "load_reconciliation": "measure",
            }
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
