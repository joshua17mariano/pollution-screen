"""Current ticker feasibility from the frozen SEC cache."""

from .loaders import sql_string


TICKER_EXPORTS = {"c4_ticker_feasibility": "formation_date,fill_enabled,grouping,population"}
SOURCE_DATE = "2026-11-24"


def report_ticker_feasibility(db, config):
    exchanges = ",".join(sql_string(label) for label in config["raw"]["exchange_labels"])
    source_date = sql_string(SOURCE_DATE)
    db.execute(f"""
        CREATE TABLE issuer_ticker_candidates AS
        WITH candidates AS (
            SELECT cik,upper(trim(ticker)) AS ticker,exchange,'sec_submissions' AS source
            FROM sec_submission_tickers
            UNION ALL
            SELECT cik,upper(trim(ticker)),exchange,'phase1b_exchange_snapshot' FROM sec_exchange
        ), snapshot AS (
            SELECT cik,upper(trim(ticker)) AS ticker,
                   bool_or(exchange IN ({exchanges})) AS national,
                   bool_or(exchange IS NOT NULL AND exchange NOT IN ({exchanges})) AS nonnational
            FROM sec_exchange WHERE ticker IS NOT NULL AND trim(ticker)<>'' GROUP BY ALL
        ), collisions AS (
            SELECT ticker,count(DISTINCT cik) AS cached_ciks
            FROM candidates WHERE ticker IS NOT NULL AND ticker<>'' GROUP BY ticker
        )
        SELECT DISTINCT c.*,DATE {source_date} AS source_date,
               s.national AS snapshot_national,s.nonnational AS snapshot_nonnational,
               l.cached_ciks,l.cached_ciks>1 AS cached_symbol_collision
        FROM candidates c JOIN collisions l USING(ticker)
        LEFT JOIN snapshot s USING(cik,ticker)
        WHERE c.ticker IS NOT NULL AND c.ticker<>'';

        CREATE TABLE c4_ticker_feasibility AS
        WITH status AS (
            SELECT cik,bool_or(snapshot_nonnational) AS any_nonnational,
                   bool_or(snapshot_national) AS any_national,
                   bool_or(snapshot_national IS NULL) AS any_unverified,
                   bool_or(cached_symbol_collision) AS any_collision
            FROM issuer_ticker_candidates GROUP BY cik
        ), populations AS (
            SELECT ry,grouping,fill_enabled,cik,'comparison_set' AS population FROM financial_comparison
            UNION ALL
            SELECT ry,grouping,fill_enabled,cik,'financial_score_set' FROM financial_score
        ), counted AS (
            SELECT p.ry,p.grouping,p.fill_enabled,p.population,count(*) AS issuers,
                   count(s.cik) AS with_ticker,count(*) FILTER(WHERE s.cik IS NULL) AS no_ticker,
                   count(*) FILTER(WHERE s.any_nonnational) AS with_nonnational_snapshot_ticker,
                   count(*) FILTER(WHERE s.any_national) AS with_national_snapshot_ticker,
                   count(*) FILTER(WHERE s.any_unverified) AS with_unverified_snapshot_exchange,
                   count(*) FILTER(WHERE s.any_collision) AS with_cached_symbol_collision
            FROM populations p LEFT JOIN status s USING(cik) GROUP BY ALL
        )
        SELECT n.ry,n.formation_date,n.grouping,n.fill_enabled,p.population,coalesce(c.issuers,0) AS issuers,
               coalesce(c.with_ticker,0) AS with_ticker,coalesce(c.no_ticker,0) AS no_ticker,
               coalesce(c.with_nonnational_snapshot_ticker,0) AS with_nonnational_snapshot_ticker,
               coalesce(c.with_national_snapshot_ticker,0) AS with_national_snapshot_ticker,
               coalesce(c.with_unverified_snapshot_exchange,0) AS with_unverified_snapshot_exchange,
               coalesce(c.with_cached_symbol_collision,0) AS with_cached_symbol_collision,
               DATE {source_date} AS source_date,n.config_sha256
        FROM b3_metrics_coverage n
        CROSS JOIN (VALUES ('comparison_set'),('financial_score_set')) p(population)
        LEFT JOIN counted c USING(ry,grouping,fill_enabled,population);
    """)
