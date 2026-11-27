"""Run the locked portfolio engine or the isolated synthetic validation."""

import argparse
from pathlib import Path

from .engine import run_real
from .synthetic import run_synthetic


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--pollution-db", type=Path, default=Path("data/build/pollution.duckdb"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = Path.cwd()
    if args.synthetic:
        run_synthetic(root, args.output or root / "outputs/backtest_synthetic")
        print("Synthetic validation complete")
    else:
        run_real(root, args.pollution_db, args.output or root / "outputs/backtest_real")


if __name__ == "__main__":
    main()
