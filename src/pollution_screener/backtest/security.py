"""Current-symbol security master and coverage using the offline pollution build."""

import argparse
from pathlib import Path

import duckdb


def series_identity_flag(first, last, earliest_10k_year, latest_10k_year):
    """Flag implausible bounds using one filing-year grace on either side."""
    if first > last:
        raise ValueError("First market month is after the last month")
    if earliest_10k_year is None or latest_10k_year is None:
        return "NOT VERIFIED"
    if first.year < earliest_10k_year - 1 or last.year > latest_10k_year + 1:
        return "possible ticker reuse"
    if last.year < earliest_10k_year - 1 or first.year > latest_10k_year + 1:
        return "possible ticker reuse"
    return "within filing-year bounds"


def attach_pollution(db, path):
    # The attachment is read-only and only contains non-market source tables.
    escaped = str(Path(path).resolve()).replace("'", "''")
    db.execute(f"ATTACH '{escaped}' AS pollution (READ_ONLY)")


def build_security_tables(db):
    db.execute("""
        CREATE OR REPLACE TABLE security_master AS
        SELECT i.cik,c.ticker,c.exchange,c.source,c.source_date,c.ticker IS NULL AS no_ticker,
               c.snapshot_nonnational AS nonnational_exchange,c.snapshot_national AS national_exchange,
               coalesce(c.cached_symbol_collision,false) AS symbol_claimed_by_multiple_ciks,
               'NOT VERIFIED' AS ticker_history,i.first_10k_year,i.last_10k_year
        FROM pollution.issuer_master i LEFT JOIN pollution.issuer_ticker_candidates c USING(cik);

        CREATE OR REPLACE TABLE priced_universe AS
        WITH current_symbols AS (
            SELECT DISTINCT cik FROM security_master WHERE NOT no_ticker
        )
        SELECT m.ry,m.formation_date,m.cik,m.group_key,m.grouping,m.fill_enabled,m.grouping_sha256 AS config_sha256
        FROM pollution.financial_comparison m JOIN current_symbols s USING(cik);

        CREATE OR REPLACE TABLE survivorship_gap AS
        WITH priced AS (
            SELECT ry,grouping,fill_enabled,count(*) AS with_ticker FROM priced_universe GROUP BY ALL
        )
        SELECT n.ry,n.formation_date,n.grouping,n.fill_enabled,n.comparison_issuers,
               coalesce(p.with_ticker,0) AS with_ticker,n.comparison_issuers-with_ticker AS no_ticker,n.config_sha256
        FROM pollution.b3_metrics_coverage n LEFT JOIN priced p USING(ry,grouping,fill_enabled);
    """)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pollution-db", type=Path, default=Path("data/build/pollution.duckdb"))
    parser.add_argument("--security-db", type=Path, default=Path("data/build/security_master.duckdb"))
    parser.add_argument("--report", type=Path, default=Path("outputs/p2_survivorship_gap.csv"))
    args = parser.parse_args()
    if args.pollution_db.resolve() == args.security_db.resolve():
        parser.error("Use separate pollution and security databases")
    args.security_db.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(args.security_db)) as db:
        attach_pollution(db, args.pollution_db)
        build_security_tables(db)
        db.execute("COPY (SELECT * FROM survivorship_gap ORDER BY formation_date,grouping,fill_enabled) TO ? (HEADER)",
                   [str(args.report)])


if __name__ == "__main__":
    main()
