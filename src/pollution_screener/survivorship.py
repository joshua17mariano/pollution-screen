"""Last observable financial scores for exited registrants and aggregate coverage."""

EXIT_EXPORTS = {
    "b6_exit_coverage": "fill_enabled,coverage_reason,coverage_detail",
    "b6_exit_fifths": "fill_enabled,score_fifth",
}


def build_exited(db, config, alternate):
    db.execute("""
        CREATE TEMP TABLE exited_panel AS
        SELECT ry,cik,formation_date,sic2,log_intensity,positive_pounds,
               valid_link,revenue_available_by_formation,availability_date,?::BOOLEAN AS fill_enabled
        FROM main.issuer_year
        UNION ALL
        SELECT ry,cik,formation_date,sic2,log_intensity,positive_pounds,
               valid_link,revenue_available_by_formation,availability_date,?
        FROM alternate_fill.issuer_year
    """, [config["link"]["fill_enabled"], alternate["link"]["fill_enabled"]])
    digits = int(config["groups"]["sic_digits"])
    db.execute(f"""
        CREATE TABLE t5_exited AS
        WITH population AS (
            SELECT DISTINCT p.cik,p.fill_enabled,CAST(s.last_10k AS DATE) AS latest_10k
            FROM exited_panel p JOIN sec_issuers s USING(cik)
            WHERE p.valid_link AND CAST(s.last_10k AS DATE)<DATE '2024-01-01'
        ), facts AS (
            SELECT DISTINCT cik FROM financial_observations
        ), bankruptcy AS (
            SELECT DISTINCT cik FROM sec_bankruptcy_items
        ), usable_links AS (
            SELECT x.cik,x.fill_enabled,count(p.ry) AS usable_link_years,
                count(*) FILTER(WHERE p.valid_link AND p.positive_pounds AND p.log_intensity IS NOT NULL
                    AND p.revenue_available_by_formation AND p.availability_date<p.formation_date
                    AND regexp_full_match(p.sic2,'[0-9]{{{digits}}}')) AS eligible_m2_years
            FROM population x LEFT JOIN exited_panel p
              ON x.cik=p.cik AND x.fill_enabled=p.fill_enabled AND p.formation_date<=x.latest_10k
            GROUP BY x.cik,x.fill_enabled
        ), membership AS (
            SELECT x.cik,x.fill_enabled,count(*) AS comparison_years,
                count(*) FILTER(WHERE f.a5 IS NOT NULL AND f.a6 IS NOT NULL AND f.a7 IS NOT NULL
                    AND f.a8 IS NOT NULL AND f.a9 IS NOT NULL AND f.a10 IS NOT NULL) AS complete_years
            FROM population x JOIN financial_comparison m
              ON x.cik=m.cik AND x.fill_enabled=m.fill_enabled AND m.formation_date<=x.latest_10k
            LEFT JOIN financial_metrics f ON m.ry=f.ry AND m.cik=f.cik
            WHERE m.grouping='primary' GROUP BY x.cik,x.fill_enabled
        ), ranked AS (
            SELECT f.cik,f.ry,f.formation_date,f.group_key,f.fill_enabled,f.config_sha256,
                   (rank() OVER (w ORDER BY f.score)-1+
                       (count(*) OVER (PARTITION BY f.ry,f.fill_enabled,f.group_key,f.score)-1)/2.0)
                       /(f.scored_group_size-1) AS score_percentile,
                   (rank() OVER (w ORDER BY m.log_intensity)-1+
                       (count(*) OVER (PARTITION BY f.ry,f.fill_enabled,f.group_key,m.log_intensity)-1)/2.0)
                       /(f.scored_group_size-1) AS m2_percentile
            FROM financial_score f JOIN financial_comparison m USING(ry,cik,grouping,fill_enabled)
            WHERE f.grouping='primary' WINDOW w AS (PARTITION BY f.ry,f.fill_enabled,f.group_key)
        ), last_scored AS (
            SELECT r.* FROM population x JOIN ranked r
              ON x.cik=r.cik AND x.fill_enabled=r.fill_enabled AND r.formation_date<=x.latest_10k
            QUALIFY row_number() OVER(PARTITION BY r.cik,r.fill_enabled ORDER BY r.formation_date DESC)=1
        )
        SELECT x.cik,x.fill_enabled,x.latest_10k,b.cik IS NOT NULL AS item_1_03_observed,
               r.formation_date,date_sub('month',r.formation_date,x.latest_10k) AS months_to_latest_10k,
               r.group_key,r.score_percentile,r.m2_percentile,z.zdp AS altman_zdp,
               CASE WHEN r.formation_date IS NOT NULL THEN least(5,1+floor(5*r.score_percentile))::INTEGER END AS score_fifth,
               CASE WHEN r.formation_date IS NOT NULL THEN 'scored'
                    WHEN f.cik IS NULL THEN 'no qualifying XBRL facts'
                    WHEN l.usable_link_years=0 THEN 'no link in usable year'
                    WHEN m.comparison_years IS NULL THEN 'outside comparison set'
                    WHEN m.complete_years=0 THEN 'missing metric'
                    ELSE 'insufficient scored peers' END AS coverage_reason,
               CASE WHEN r.formation_date IS NULL AND f.cik IS NOT NULL AND l.usable_link_years>0
                         AND m.comparison_years IS NULL
                    THEN CASE WHEN l.eligible_m2_years>0 THEN 'no group of 10'
                              ELSE 'no eligible M2 inputs' END END AS coverage_detail,
               s.config_sha256
        FROM population x JOIN usable_links l USING(cik,fill_enabled)
        LEFT JOIN membership m USING(cik,fill_enabled) LEFT JOIN bankruptcy b USING(cik)
        LEFT JOIN facts f USING(cik) LEFT JOIN last_scored r USING(cik,fill_enabled)
        LEFT JOIN altman_zdp z ON z.cik=r.cik AND z.ry=r.ry
        JOIN (SELECT fill_enabled,config_sha256 FROM financial_score_scenarios WHERE grouping='primary') s
          ON x.fill_enabled=s.fill_enabled;

        CREATE TABLE b6_exit_coverage AS
        SELECT fill_enabled,coverage_reason,coverage_detail,count(*) AS issuers,
               count(*) FILTER(WHERE item_1_03_observed) AS item_1_03_issuers,
               count(altman_zdp) AS altman_covered,config_sha256
        FROM t5_exited GROUP BY ALL;

        CREATE TABLE b6_exit_fifths AS
        SELECT s.fill_enabled,f.score_fifth,count(t.cik) AS issuers,s.config_sha256
        FROM financial_score_scenarios s CROSS JOIN range(1,6) f(score_fifth)
        LEFT JOIN t5_exited t USING(fill_enabled,score_fifth)
        WHERE s.grouping='primary' GROUP BY ALL;
    """)
