"""Command-line entry point for the site data exports."""

import argparse

from .site_data import DESTINATION, build_exports, write_exports
from .site_validation import load_schemas, validate_directory, validate_exports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate", action="store_true", help="Check the existing files without opening DuckDB.")
    args = parser.parse_args()
    if not args.validate:
        exports = build_exports()
        validate_exports(exports, load_schemas(DESTINATION))
        write_exports(exports)
    total_bytes = validate_directory()
    print(f"Site data validated. Total including schemas: {total_bytes:,} bytes.")


if __name__ == "__main__":
    main()
