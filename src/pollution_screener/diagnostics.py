"""Bounded data-quality observations and issuer-year anomaly counts."""

DIAGNOSTIC_EXPORTS = {
    "b5_group_diagnostic": "group_key",
    "b5_group_quantiles": "group_key,quantile",
    "b5_annual_anomalies": "ry,fill_enabled",
    "b5_group_sensitivity": "fill_enabled,grouping",
}


def build_quality_diagnostic(db, fill_enabled):
    # The reported anomaly comes from the approved fill-on build even when --no-fill is used.
    source = "main" if fill_enabled else "alternate_fill"
    other = "alternate_fill" if fill_enabled else "main"
    db.execute(f"""
        CREATE TEMP VIEW b5_investigated_group AS
        WITH stats AS (
            SELECT grouping,group_key,count(*) AS members,stddev_samp(log_intensity ORDER BY cik) AS dispersion
            FROM {source}.m2_review_membership
            WHERE formation_date=DATE '2022-12-31' GROUP BY grouping,group_key
        ), suspect AS (
            SELECT a.group_key
            FROM stats a JOIN stats b USING(group_key,members)
            WHERE a.grouping='primary' AND b.grouping='division_merge'
              AND round(a.dispersion,2)=8.96 AND round(b.dispersion,2)=8.96
        )
        SELECT m.*,p.revenue,p.onsite_lb,p.revenue_unit,p.revenue_tag,p.revenue_accession,p.plant_count
        FROM {source}.m2_review_membership m JOIN suspect USING(group_key)
        JOIN {source}.issuer_year p USING(ry,cik)
        WHERE m.formation_date=DATE '2022-12-31' AND m.grouping='primary' AND (SELECT count(*) FROM suspect)=1;

        CREATE TABLE b5_group_diagnostic AS
        SELECT group_key,formation_date,count(*) AS group_size,
               stddev_samp(log_intensity ORDER BY cik) AS log_intensity_sd,
               count(*) FILTER(WHERE onsite_lb<1) AS sub_pound_issuers,
               count(*) FILTER(WHERE revenue<1000000 AND revenue_unit='USD') AS sub_million_issuers,
               min(onsite_lb) AS minimum_pounds,
               stddev_samp(log_intensity ORDER BY cik) FILTER(WHERE onsite_lb>=1) AS sd_without_sub_pound
        FROM b5_investigated_group GROUP BY group_key,formation_date;

        CREATE TABLE b5_group_quantiles AS
        WITH values_by_group AS (
            SELECT group_key,quantile_cont(log10(revenue),[0,0.25,0.5,0.75,1]) AS revenue_q,
                   quantile_cont(log10(onsite_lb),[0,0.25,0.5,0.75,1]) AS pounds_q
            FROM b5_investigated_group GROUP BY group_key
        )
        SELECT group_key,unnest([0,0.25,0.5,0.75,1]) AS quantile,
               unnest(revenue_q) AS log10_revenue,unnest(pounds_q) AS log10_pounds FROM values_by_group;

        CREATE TABLE b5_outlier_observations AS
        WITH centered AS (
            SELECT *,median(log_intensity) OVER (PARTITION BY group_key) AS group_median
            FROM b5_investigated_group
        ), extreme AS (
            SELECT * FROM centered ORDER BY abs(log_intensity-group_median) DESC,cik LIMIT 5
        )
        SELECT e.cik,i.issuer,e.revenue,e.revenue_unit,e.revenue_tag,e.revenue_accession,
               f.period_start,f.period_end,e.onsite_lb,e.plant_count,
               p.revenue AS prior_revenue,p.revenue_unit AS prior_unit,p.onsite_lb AS prior_pounds,
               n.revenue AS following_revenue,n.revenue_unit AS following_unit,n.onsite_lb AS following_pounds
        FROM extreme e JOIN issuer_master i USING(cik)
        JOIN fiscal_revenue_choice f ON e.cik=f.cik AND e.ry=f.fiscal_year AND e.revenue_accession=f.accession
        LEFT JOIN {source}.issuer_year p ON e.cik=p.cik AND p.ry=e.ry-1
        LEFT JOIN {source}.issuer_year n ON e.cik=n.cik AND n.ry=e.ry+1;

        CREATE TABLE b5_release_trace AS
        SELECT e.cik,count(*) FILTER(WHERE t.onsite_lb IS NOT NULL) AS numeric_forms,
               count(*) FILTER(WHERE t.onsite_lb>0) AS positive_forms,
               string_agg(DISTINCT t.unit,', ' ORDER BY t.unit) FILTER(WHERE t.onsite_lb>0) AS positive_form_units,
               sum(CAST(t.onsite_lb AS DECIMAL(30,9))) AS pounds
        FROM b5_investigated_group e JOIN {source}.plant_company_links l USING(ry,cik)
        JOIN tri_type1a t USING(ry,trifid)
        WHERE e.onsite_lb<1 GROUP BY e.cik;

        CREATE TABLE b5_group_sensitivity AS
        WITH members AS (
            SELECT TRUE AS fill_enabled,* FROM {source}.m2_review_membership
            UNION ALL SELECT FALSE,* FROM {other}.m2_review_membership
        )
        SELECT fill_enabled,grouping,group_key,count(*) AS group_size,
               stddev_samp(log_intensity ORDER BY cik) AS log_intensity_sd,config_sha256
        FROM members JOIN b5_group_diagnostic USING(group_key,formation_date)
        GROUP BY ALL;

        CREATE TABLE b5_annual_anomalies AS
        WITH panels AS (
            SELECT TRUE AS fill_enabled,* FROM {source}.issuer_year
            UNION ALL SELECT FALSE,* FROM {other}.issuer_year
        ), adjacent AS (
            SELECT p.ry,p.cik,p.fill_enabled,
                   bool_or(p.revenue_unit='USD' AND n.revenue_unit='USD' AND n.revenue>0
                           AND p.revenue>50*n.revenue) AS revenue_high,
                   bool_or(p.revenue_unit='USD' AND n.revenue_unit='USD' AND n.revenue>0
                           AND p.revenue>=0 AND p.revenue<n.revenue/50) AS revenue_low,
                   bool_or(n.onsite_lb>0 AND p.onsite_lb>50*n.onsite_lb) AS pounds_high,
                   bool_or(n.onsite_lb>0 AND p.onsite_lb>=0 AND p.onsite_lb<n.onsite_lb/50) AS pounds_low
            FROM panels p JOIN panels n ON n.cik=p.cik AND n.fill_enabled=p.fill_enabled AND n.ry IN (p.ry-1,p.ry+1)
            GROUP BY p.ry,p.cik,p.fill_enabled
        )
        SELECT p.ry,p.fill_enabled,count(*) AS issuer_years,
               count(*) FILTER(WHERE p.revenue_unit='USD' AND p.revenue<1000000) AS revenue_under_million,
               count(*) FILTER(WHERE p.onsite_lb<1) AS pounds_under_one,
               count(*) FILTER(WHERE a.revenue_high) AS revenue_over_50x,
               count(*) FILTER(WHERE a.revenue_low) AS revenue_under_1_50,
               count(*) FILTER(WHERE a.pounds_high) AS pounds_over_50x,
               count(*) FILTER(WHERE a.pounds_low) AS pounds_under_1_50,
               count(*) FILTER(WHERE a.revenue_high OR a.revenue_low OR a.pounds_high OR a.pounds_low) AS any_jump
        FROM panels p LEFT JOIN adjacent a USING(ry,cik,fill_enabled) GROUP BY p.ry,p.fill_enabled;
    """)
