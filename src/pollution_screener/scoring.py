"""Point-in-time financial metrics and private within-group scores."""

from .rules import config_hash


METRICS = {
    "a5": ("revenue", "prior_revenue", True),
    "a6": ("operating_income", "revenue", False),
    "a7": ("net_income", "assets", False),
    "a8": ("liabilities", "assets", False),
    "a9": ("operating_cash", "revenue", False),
    "a10": ("shares", "prior_shares", True),
}
BUCKETS = {
    "growth": "a5_percentile",
    "profitability": "(a6_percentile+a7_percentile)/2",
    "cash_generation": "a9_percentile",
    "balance_sheet": "a8_percentile",
    "dilution": "a10_percentile",
}
SCORE_EXPORTS = {
    "b3_metrics_coverage": "formation_date,fill_enabled,grouping",
    "c1_share_coverage": "formation_date,fill_enabled,grouping",
    "c2_operating_coverage": "formation_date,fill_enabled,grouping",
}


def pivot_inputs(fields):
    return ",\n".join(
        f"max(value) FILTER (WHERE field='{field}' AND fiscal_year=ry{offset}) AS {name}"
        for name, (field, offset) in fields.items()
    )


def share_growth_sql():
    diluted = "shares_diluted IS NOT NULL AND prior_diluted>0"
    cover = "shares_cover IS NOT NULL AND prior_cover>0"
    return f"""
       CASE WHEN {diluted} THEN shares_diluted/prior_diluted-1
            WHEN {cover} THEN shares_cover/prior_cover-1 END AS a10,
       CASE WHEN {diluted} THEN 'diluted'
            WHEN {cover} THEN 'cover_page_fallback' END AS share_growth_method,
       CASE WHEN NOT coalesce({diluted} OR {cover},false) THEN
           CASE WHEN (shares_diluted IS NOT NULL AND prior_diluted<=0)
                  OR (shares_cover IS NOT NULL AND prior_cover<=0) THEN 'nonpositive_denominator'
                ELSE 'missing_input' END END AS a10_reason,
       CASE WHEN prior_shares>0 THEN shares/prior_shares-1 END AS a10_previous
    """


def build_metrics(db):
    inputs = {name: (name, "") for name in (
        "revenue", "operating_income", "operating_income_fallback", "net_income", "assets",
        "liabilities", "operating_cash", "shares"
    )}
    inputs.update(prior_revenue=("revenue", "-1"), prior_shares=("shares", "-1"),
                  shares_diluted=("shares_diluted", ""), prior_diluted=("shares_diluted", "-1"),
                  shares_cover=("shares_cover", ""), prior_cover=("shares_cover", "-1"))
    conditions = " OR ".join(
        f"(field='{field}' AND fiscal_year=ry{offset})" for field, offset in inputs.values()
    )
    ratios = []
    for metric, (numerator, denominator, growth) in METRICS.items():
        if metric in ("a6", "a10"):
            continue
        change = "-1" if growth else ""
        ratios.extend((
            f"CASE WHEN {denominator}>0 THEN {numerator}/{denominator}{change} END AS {metric}",
            f"CASE WHEN {numerator} IS NULL OR {denominator} IS NULL THEN 'missing_input' "
            f"WHEN {denominator}<=0 THEN 'nonpositive_denominator' END AS {metric}_reason",
        ))
    db.execute(f"""
        CREATE TABLE financial_metrics AS
        WITH values_by_formation AS (
            SELECT ry,formation_date,cik,{pivot_inputs(inputs)},
                   max(period_end) FILTER (WHERE fiscal_year=ry) AS fiscal_period_end,
                   max(derivation) FILTER (WHERE field='operating_income_fallback' AND fiscal_year=ry)
                       AS fallback_operating_rule,
                   max(availability_date) FILTER (WHERE {conditions}) AS availability_date,
                   coalesce(bool_or(derived_liabilities) FILTER (WHERE field='liabilities' AND fiscal_year=ry),
                            false) AS derived_liabilities,
                   coalesce(bool_or(fallback_shares) FILTER (WHERE field='shares'),false) AS fallback_shares_previous,
                   string_agg(fiscal_year||' '||field||'='||taxonomy||':'||tag, ' | ' ORDER BY fiscal_year,field)
                       FILTER (WHERE {conditions}) AS tag_variants
            FROM financial_inputs GROUP BY ry,formation_date,cik
        )
        SELECT ry,formation_date,cik,fiscal_period_end,
               date_sub('month',fiscal_period_end,formation_date) AS staleness_months,
               availability_date,derived_liabilities,
               fallback_shares_previous,tag_variants,{", ".join(ratios)},{share_growth_sql()},
               coalesce(share_growth_method='cover_page_fallback',false) AS fallback_shares,
               CASE WHEN revenue>0 THEN coalesce(operating_income,operating_income_fallback)/revenue END AS a6,
               CASE WHEN revenue>0 THEN operating_income/revenue END AS a6_strict,
               CASE WHEN coalesce(operating_income,operating_income_fallback) IS NULL OR revenue IS NULL
                    THEN 'missing_input' WHEN revenue<=0 THEN 'nonpositive_denominator' END AS a6_reason,
               operating_income IS NULL AND operating_income_fallback IS NOT NULL AS operating_income_derived,
               CASE WHEN operating_income IS NOT NULL THEN 'reported'
                    ELSE fallback_operating_rule END AS operating_income_rule
        FROM values_by_formation;
    """)


def build_score(db, config, alternate=None):
    fill = config["link"]["fill_enabled"]
    db.execute("""
        CREATE TABLE financial_comparison AS
        SELECT ry,formation_date,grouping,group_key,cik,log_intensity,
               ?::BOOLEAN AS fill_enabled,config_sha256 AS grouping_sha256
        FROM m2_review_membership
    """, [fill])
    db.execute("""
        CREATE TABLE financial_score_scenarios AS
        SELECT DISTINCT grouping,?::BOOLEAN AS fill_enabled,config_sha256 AS grouping_sha256,
               NULL::VARCHAR AS config_sha256 FROM s2_grouping_summary
    """, [fill])
    if alternate is not None:
        alt_fill = alternate["link"]["fill_enabled"]
        db.execute("""
            INSERT INTO financial_comparison
            SELECT ry,formation_date,grouping,group_key,cik,log_intensity,?,config_sha256
            FROM alternate_fill.m2_review_membership
        """, [alt_fill])
        db.execute("""
            INSERT INTO financial_score_scenarios
            SELECT DISTINCT grouping,?,config_sha256,NULL::VARCHAR FROM alternate_fill.s2_grouping_summary
        """, [alt_fill])
    scenarios = db.sql("SELECT grouping_sha256 FROM financial_score_scenarios").fetchall()
    db.executemany("UPDATE financial_score_scenarios SET config_sha256=? WHERE grouping_sha256=?", [
        (config_hash({"grouping_sha256": group_hash, "financial_score": "A5-A10/diluted-first+operating-fallback"}), group_hash)
        for (group_hash,) in scenarios
    ])
    build_scores_from_comparison(db, output="financial_score_previous_a10", replacements={"a10": "a10_previous"})
    build_scores_from_comparison(db, output="financial_score_strict_a6", replacements={"a6": "a6_strict"})
    build_scores_from_comparison(db)
    attach_sensitivity_score(db, "financial_score_strict_a6", "score_strict_a6")
    attach_sensitivity_score(db, "financial_score_previous_a10", "score_previous_a10")
    report_score_coverage(db)
    report_share_coverage(db)
    report_operating_coverage(db)


def build_scores_from_comparison(db, *, output="financial_score", replacements=None):
    replacement_sql = ", ".join(f"{column} AS {metric}" for metric, column in (replacements or {}).items())
    metric_view = f"(SELECT * REPLACE ({replacement_sql}) FROM financial_metrics)" if replacement_sql else "financial_metrics"
    complete = " AND ".join(f"f.{metric} IS NOT NULL" for metric in METRICS)
    ranks = []
    for metric in METRICS:
        window = f"PARTITION BY ry,grouping,fill_enabled,group_key ORDER BY {metric}"
        ties = f"PARTITION BY ry,grouping,fill_enabled,group_key,{metric}"
        fraction = f"(rank() OVER ({window})-1+(count(*) OVER ({ties})-1)/2.0)/(scored_group_size-1)"
        oriented = f"1-({fraction})" if metric in ("a8", "a10") else fraction
        ranks.append(f"{oriented} AS {metric}_percentile")
    bucket_columns = ", ".join(f"{value} AS {name}" for name, value in BUCKETS.items())
    bucket_total = "+".join(BUCKETS)
    by_metric = "+".join(f"{metric}_percentile" for metric in METRICS)
    sensitivities = ", ".join(
        f"({' + '.join(other for other in BUCKETS if other != bucket)})/4.0 AS score_without_{bucket}"
        for bucket in BUCKETS
    )
    db.execute(f"""
        CREATE TABLE {output} AS
        WITH complete AS (
            SELECT c.ry,c.formation_date,c.grouping,c.group_key,c.cik,c.fill_enabled,c.grouping_sha256,
                   f.* EXCLUDE(ry,formation_date,cik),
                   count(*) OVER (PARTITION BY c.ry,c.grouping,c.group_key,c.fill_enabled) AS scored_group_size
            FROM financial_comparison c JOIN {metric_view} f USING(ry,formation_date,cik)
            WHERE {complete}
        ), ranked AS (
            SELECT *,{", ".join(ranks)} FROM complete WHERE scored_group_size>1
        ), buckets AS (
            SELECT *,{bucket_columns} FROM ranked
        )
        SELECT b.* EXCLUDE(grouping_sha256),i.issuer,s.config_sha256,
               ({bucket_total})/5.0 AS score,({by_metric})/6.0 AS score_equal_metric,{sensitivities}
        FROM buckets b JOIN issuer_master i USING(cik) JOIN financial_score_scenarios s USING(grouping_sha256);
    """)


def attach_sensitivity_score(db, source, column):
    db.execute(f"""
        ALTER TABLE financial_score ADD COLUMN {column} DOUBLE;
        UPDATE financial_score AS a SET {column}=b.score FROM {source} b
        WHERE a.ry=b.ry AND a.grouping=b.grouping AND a.fill_enabled=b.fill_enabled AND a.cik=b.cik;
    """)


def report_share_coverage(db):
    db.execute("""
        CREATE TABLE c1_share_coverage AS
        WITH comparison AS (
            SELECT c.ry,c.grouping,c.fill_enabled,
                   count(*) FILTER (WHERE f.a10 IS NULL) AS missing_new,
                   count(*) FILTER (WHERE f.a10_previous IS NULL) AS missing_previous
            FROM financial_comparison c LEFT JOIN financial_metrics f USING(ry,formation_date,cik)
            GROUP BY c.ry,c.grouping,c.fill_enabled
        ), previous AS (
            SELECT ry,grouping,fill_enabled,count(*) AS scored FROM financial_score_previous_a10
            GROUP BY ALL
        )
        SELECT n.ry,n.formation_date,n.grouping,n.fill_enabled,n.comparison_issuers,
               n.scored_issuers AS scored_new,coalesce(p.scored,0) AS scored_previous,
               coalesce(c.missing_new,0) AS missing_a10_new,coalesce(c.missing_previous,0) AS missing_a10_previous,
               n.fallback_shares AS scored_cover_fallback,n.config_sha256
        FROM b3_metrics_coverage n LEFT JOIN comparison c USING(ry,grouping,fill_enabled)
        LEFT JOIN previous p USING(ry,grouping,fill_enabled);
    """)


def report_operating_coverage(db):
    db.execute("""
        CREATE TABLE c2_operating_coverage AS
        WITH strict AS (
            SELECT ry,grouping,fill_enabled,count(*) AS scored_strict
            FROM financial_score_strict_a6 GROUP BY ALL
        ), gained AS (
            SELECT ry,grouping,fill_enabled,
                count(*) FILTER (WHERE operating_income_rule='pretax_plus_interest') AS gained_pretax_interest,
                count(*) FILTER (WHERE operating_income_rule='revenue_minus_costs') AS gained_revenue_costs,
                count(*) FILTER (WHERE NOT operating_income_derived) AS gained_scored_peer
            FROM financial_score WHERE score_strict_a6 IS NULL GROUP BY ALL
        ), missing AS (
            SELECT c.ry,c.grouping,c.fill_enabled,count(*) FILTER (WHERE f.a6_strict IS NULL) AS missing_a6_strict
            FROM financial_comparison c LEFT JOIN financial_metrics f USING(ry,formation_date,cik) GROUP BY ALL
        )
        SELECT n.ry,n.formation_date,n.grouping,n.fill_enabled,n.comparison_issuers,
               n.scored_issuers AS scored_with_fallback,coalesce(s.scored_strict,0) AS scored_strict,
               n.missing_a6 AS missing_a6_with_fallback,coalesce(m.missing_a6_strict,0) AS missing_a6_strict,
               coalesce(g.gained_pretax_interest,0) AS gained_pretax_interest,
               coalesce(g.gained_revenue_costs,0) AS gained_revenue_costs,
               coalesce(g.gained_scored_peer,0) AS gained_scored_peer,n.config_sha256
        FROM b3_metrics_coverage n LEFT JOIN strict s USING(ry,grouping,fill_enabled)
        LEFT JOIN gained g USING(ry,grouping,fill_enabled) LEFT JOIN missing m USING(ry,grouping,fill_enabled);
    """)


def report_score_coverage(db):
    missing = ", ".join(
        f"count(*) FILTER (WHERE f.{metric} IS NULL) AS missing_{metric}" for metric in METRICS
    )
    complete = " AND ".join(f"f.{metric} IS NOT NULL" for metric in METRICS)
    count_columns = ", ".join(f"coalesce(n.missing_{metric},0) AS missing_{metric}" for metric in METRICS)
    db.execute(f"""
        CREATE TABLE b3_metrics_coverage AS
        WITH candidates AS (
            SELECT c.ry,c.grouping,c.fill_enabled,count(*) AS comparison_issuers,
                   count(*) FILTER (WHERE {complete}) AS complete_issuers,{missing}
            FROM financial_comparison c LEFT JOIN financial_metrics f USING(ry,formation_date,cik)
            GROUP BY c.ry,c.grouping,c.fill_enabled
        ), scored AS (
            SELECT ry,grouping,fill_enabled,count(*) AS scored_issuers,
                   count(*) FILTER (WHERE derived_liabilities) AS derived_liabilities,
                   count(*) FILTER (WHERE fallback_shares) AS fallback_shares,
                   median(staleness_months) AS median_staleness_months
            FROM financial_score GROUP BY ry,grouping,fill_enabled
        )
        SELECT c.ry,c.formation_date,g.grouping,g.fill_enabled,coalesce(n.comparison_issuers,0) AS comparison_issuers,
               coalesce(s.scored_issuers,0) AS scored_issuers,comparison_issuers-scored_issuers AS dropped_issuers,
               coalesce(n.complete_issuers,0)-scored_issuers AS dropped_singleton,{count_columns},
               coalesce(s.derived_liabilities,0) AS derived_liabilities,
               coalesce(s.fallback_shares,0) AS fallback_shares,s.median_staleness_months,g.config_sha256
        FROM reporting_calendar c CROSS JOIN financial_score_scenarios g
        LEFT JOIN candidates n USING(ry,grouping,fill_enabled)
        LEFT JOIN scored s USING(ry,grouping,fill_enabled);
    """)
