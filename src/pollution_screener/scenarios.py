"""Materialize the other fill setting using the same link and signal rules."""

from copy import deepcopy

from .links import link_scenario
from .panel import apply_currency_policy, panel_for_scenario
from .review import (
    build_review_groups, report_currency, report_enforcement_comparison, report_m3_coverage,
    report_persistence_and_dispersion, report_screen_population,
)
from .rules import config_hash
from .signals import build_signals


def build_linked_signals(db, config, m3_active):
    apply_currency_policy(db, config["usd_only"])
    build_signals(db, config, m3_active)
    report_currency(db, config)
    build_review_groups(db, config)
    report_m3_coverage(db, config, m3_active)
    report_persistence_and_dispersion(db)
    report_screen_population(db)
    report_enforcement_comparison(db, config)


def build_fill_sensitivity(db, config, m3_active):
    alternative = deepcopy(config)
    alternative["link"]["fill_enabled"] = not config["link"]["fill_enabled"]
    db.execute("CREATE SCHEMA alternate_fill")
    db.execute("SET search_path='alternate_fill,main'")
    db.execute("CREATE TABLE panel_scenarios AS SELECT * FROM main.panel_scenarios WHERE false")
    link_scenario(db, alternative)
    panel_for_scenario(db, alternative, False)
    build_linked_signals(db, alternative, m3_active)

    clear_review_scratch(db)
    db.execute("SET search_path='main'")
    return alternative


def clear_review_scratch(db):
    # A temporary view can bind the preceding schema. Clear review scratch objects before
    # building the active scenario. Source and link preparation tables are persistent.
    scratch = db.sql("""
        SELECT table_name, CASE WHEN table_type='VIEW' THEN 'VIEW' ELSE 'TABLE' END
        FROM information_schema.tables WHERE table_catalog='temp' ORDER BY table_type='VIEW' DESC
    """).fetchall()
    for name, kind in scratch:
        db.execute(f'DROP {kind} temp.main."{name}"')


def report_fill(db, active, alternative, m3_active):
    for schema, config in (("main", active), ("alternate_fill", alternative)):
        fill = config["link"]["fill_enabled"]
        digest = config_hash({**config, "m3_active": m3_active})
        db.execute(f"""
            CREATE TABLE IF NOT EXISTS b1_fill_counts(ry INTEGER,formation_date DATE,fill_enabled BOOLEAN,
                grouping VARCHAR,issuer_years BIGINT,comparison_issuers BIGINT,config_sha256 VARCHAR);
            INSERT INTO b1_fill_counts
            WITH panel AS (SELECT ry,count(*) AS issuer_years FROM {schema}.issuer_year GROUP BY ry)
            SELECT c.ry,c.formation_date,?,g.grouping,coalesce(p.issuer_years,0),g.issuers_in_used_groups,?
            FROM reporting_calendar c JOIN {schema}.s2_grouping_summary g USING(ry,formation_date)
            LEFT JOIN panel p USING(ry)
        """, [fill,digest])
