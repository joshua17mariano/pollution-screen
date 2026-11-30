"""Altman Z-double-prime benchmark and aggregate coverage."""

from .scoring import pivot_inputs


ALTMAN_EXPORTS = {"b4_altman_coverage": "formation_date,fill_enabled,grouping"}


def build_altman(db):
    inputs = {name: (name, "") for name in (
        "current_assets", "current_liabilities", "assets", "retained_earnings",
        "operating_income", "altman_equity", "liabilities",
    )}
    terms = (
        ("x1", "(current_assets-current_liabilities)", "assets", "6.56"),
        ("x2", "retained_earnings", "assets", "3.26"),
        ("x3", "operating_income", "assets", "6.72"),
        ("x4", "altman_equity", "liabilities", "1.05"),
    )
    ratios = ", ".join(f"CASE WHEN {denominator}>0 THEN {numerator}/{denominator} END AS {name}"
                       for name, numerator, denominator, _ in terms)
    formula = "+".join(f"{coefficient}*{name}" for name, _, _, coefficient in terms)
    needed = ",".join(f"'{name}'" for name in inputs)
    db.execute(f"""
        CREATE TABLE altman_zdp AS
        WITH inputs AS (
            SELECT ry,formation_date,cik,{pivot_inputs(inputs)},
                   max(availability_date) AS availability_date,max(period_end) AS fiscal_period_end,
                   coalesce(bool_or(derived_liabilities) FILTER(WHERE field='liabilities'),
                            false) AS derived_liabilities
            FROM financial_inputs WHERE fiscal_year=ry AND field IN ({needed}) GROUP BY ry,formation_date,cik
        ), ratios AS (
            SELECT ry,formation_date,cik,availability_date,fiscal_period_end,derived_liabilities,{ratios}
            FROM inputs
        )
        SELECT *,{formula} AS zdp FROM ratios;
    """)


def report_altman(db, digest):
    db.execute("""
        CREATE TABLE b4_altman_coverage AS
        WITH pools AS (
            SELECT f.ry,count(*) AS population,count(z.zdp) AS covered,
                   count(*) FILTER(WHERE z.x1 IS NULL) AS missing_x1,count(*) FILTER(WHERE z.x2 IS NULL) AS missing_x2,
                   count(*) FILTER(WHERE z.x3 IS NULL) AS missing_x3,count(*) FILTER(WHERE z.x4 IS NULL) AS missing_x4
            FROM financial_metrics f LEFT JOIN altman_zdp z USING(ry,cik)
            WHERE f.fiscal_period_end IS NOT NULL GROUP BY f.ry
        ), compared AS (
            SELECT m.ry,m.grouping,m.fill_enabled,count(*) AS population,count(z.zdp) AS covered,
                   count(*) FILTER(WHERE z.x1 IS NULL) AS missing_x1,count(*) FILTER(WHERE z.x2 IS NULL) AS missing_x2,
                   count(*) FILTER(WHERE z.x3 IS NULL) AS missing_x3,count(*) FILTER(WHERE z.x4 IS NULL) AS missing_x4
            FROM financial_comparison m LEFT JOIN altman_zdp z USING(ry,cik) GROUP BY m.ry,m.grouping,m.fill_enabled
        ), groups AS (
            SELECT grouping,fill_enabled,config_sha256 FROM financial_score_scenarios
            UNION ALL SELECT 'pool with current financial input',NULL,?::VARCHAR
        ), counts AS (
            SELECT * FROM compared
            UNION ALL SELECT ry,'pool with current financial input',NULL,population,covered,
                             missing_x1,missing_x2,missing_x3,missing_x4 FROM pools
        )
        SELECT c.ry,c.formation_date,g.grouping,g.fill_enabled,coalesce(n.population,0) AS population,
               coalesce(n.covered,0) AS covered,coalesce(n.missing_x1,0) AS missing_x1,
               coalesce(n.missing_x2,0) AS missing_x2,coalesce(n.missing_x3,0) AS missing_x3,
               coalesce(n.missing_x4,0) AS missing_x4,g.config_sha256
        FROM reporting_calendar c CROSS JOIN groups g LEFT JOIN counts n
          ON n.ry=c.ry AND n.grouping=g.grouping AND n.fill_enabled IS NOT DISTINCT FROM g.fill_enabled;
    """, [digest])
