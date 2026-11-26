"""Command-line entry point."""

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clean", action="store_true", help="Remove the generated DuckDB file")
    args = parser.parse_args()
    if args.clean:
        Path("data/build/pollution.duckdb").unlink(missing_ok=True)
        return
    parser.error("The loader milestone is pending.")


if __name__ == "__main__":
    main()
