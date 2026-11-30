"""Aggregate reports and sensitivity scenarios for signal design review."""

from .rules import config_hash
from .signals import build_same_plant


REVIEW_EXPORTS = {
    "s1_currency_coverage": "currency, ry NULLS FIRST",
    "s1_currency_eligibility": "formation_date, usd_only",
    "s2_grouping_summary": "formation_date, grouping",
    "s2_merged_groups": "formation_date, division",
    "s3_m3_coverage": "formation_date, m3_scenario",
    "s3_m3_first_100": "m3_scenario",
    "s4_m2_dispersion": "formation_date, grouping",
    "s4_m2_transitions": "formation_date, grouping, prior_partition, prior_bucket, current_partition, current_bucket",
    "s4_m2_persistence": "formation_date, grouping",
    "s4_m2_group_turnover": "formation_date, grouping",
    "s4_m3_sign_persistence": "formation_date, m3_scenario",
    "s5_screen_population": "formation_date, grouping",
    "s6_enforcement_comparison": "formation_date, grouping, m4_entry_lag_days, date_definition",
}


def review_hash(config: dict, **scenario) -> str:
    return config_hash({"build": config, "review_scenario": scenario})


def report_currency(db, config: dict) -> None:
    digits = int(config["groups"]["sic_digits"])
    hashes = [
        review_hash(config, signal="M2", grouping="primary", usd_only=policy)
        for policy in (False, True)
    ]
    db.execute("""
        CREATE TABLE s1_currency_coverage AS
        SELECT revenue_unit AS currency,ry,count(*) AS issuer_years,count(DISTINCT cik) AS issuers,
               ?::VARCHAR AS config_sha256
        FROM issuer_year WHERE revenue_non_usd
        GROUP BY GROUPING SETS ((revenue_unit,ry),(revenue_unit),());
    """, [config_hash(config)])
    db.execute(f"""
        CREATE TABLE s1_currency_eligibility AS
        WITH counts AS (
            SELECT ry,
                   count(*) AS unrestricted,
                   count(*) FILTER (WHERE NOT revenue_non_usd) AS usd
            FROM issuer_year
            WHERE valid_link AND revenue_available_by_formation AND positive_pounds AND revenue>0
              AND availability_date<formation_date AND regexp_full_match(sic2,'[0-9]{{{digits}}}')
            GROUP BY ry
        )
        SELECT c.ry,c.formation_date,p.usd_only,
               coalesce(CASE WHEN p.usd_only THEN n.usd ELSE n.unrestricted END,0) AS eligible_issuers,
               p.config_sha256
        FROM reporting_calendar c LEFT JOIN counts n USING(ry)
        CROSS JOIN (VALUES (false,?::VARCHAR),(true,?::VARCHAR)) p(usd_only,config_sha256)
    """, hashes)


# OSHA 1987 SIC Manual division index. Group 99 is nonclassifiable.
SIC_DIVISIONS = {
    "A": ("01", "02", "07", "08", "09"),
    "B": ("10", "12", "13", "14"),
    "C": ("15", "16", "17"),
    "D": tuple(str(code) for code in range(20, 40)),
    "E": tuple(str(code) for code in range(40, 50)),
    "F": ("50", "51"),
    "G": tuple(str(code) for code in range(52, 60)),
    "H": ("60", "61", "62", "63", "64", "65", "67"),
    "I": ("70", "72", "73", "75", "76", "78", "79", "80", "81", "82", "83", "84", "86", "87", "88", "89"),
    "J": tuple(str(code) for code in range(91, 98)),
}


def build_review_groups(db, config: dict) -> None:
    minimum = int(config["groups"]["minimum_issuers"])
    terciles = int(config["groups"]["terciles_from"])
    db.execute("CREATE TEMP TABLE sic_divisions(sic2 VARCHAR PRIMARY KEY, division VARCHAR)")
    db.executemany("INSERT INTO sic_divisions VALUES (?,?)", [
        (code, division) for division, codes in SIC_DIVISIONS.items() for code in codes
    ])
    db.execute("CREATE TEMP TABLE m2_review_scenarios(grouping VARCHAR, config_sha256 VARCHAR)")
    db.executemany("INSERT INTO m2_review_scenarios VALUES (?,?)", [
        (grouping, review_hash(
            config, signal="M2", grouping=grouping, usd_only=config["usd_only"],
            **({"sic_divisions": SIC_DIVISIONS} if grouping == "division_merge" else {}),
        )) for grouping in ("primary", "division_merge")
    ])
    db.execute(f"""
        CREATE TEMP TABLE m2_division_plan AS
        WITH components AS (
            SELECT g.*,d.division,
                   count(*) FILTER (WHERE g.eligible_issuers<{minimum})
                       OVER (PARTITION BY g.ry,d.division) AS small_components
            FROM m2_group_coverage g LEFT JOIN sic_divisions d USING(sic2)
            WHERE g.eligible_issuers>0
        ), mapped AS (
            SELECT *,CASE WHEN eligible_issuers<{minimum} AND division IS NOT NULL AND small_components>=2
                          THEN 'DIV:'||division ELSE 'SIC:'||sic2 END AS group_key
            FROM components
        )
        SELECT *,sum(eligible_issuers) OVER (PARTITION BY ry,group_key)::BIGINT AS group_size
        FROM mapped;

        CREATE TABLE s2_merged_groups AS
        SELECT p.ry,p.formation_date,s.grouping,p.division,p.group_size,
               p.group_size>={minimum} AS used,
               string_agg(p.sic2||'='||p.eligible_issuers, ' ' ORDER BY p.sic2) AS components,
               s.config_sha256
        FROM m2_division_plan p CROSS JOIN m2_review_scenarios s
        WHERE starts_with(p.group_key,'DIV:') AND s.grouping='division_merge'
        GROUP BY p.ry,p.formation_date,s.grouping,p.division,p.group_size,s.config_sha256;

        CREATE TABLE m2_review_membership AS
        WITH alternative AS (
            SELECT p.ry,p.formation_date,p.cik,g.group_key,g.group_size,p.log_intensity,
                CASE WHEN g.group_size>={terciles} THEN 'tercile' ELSE 'half' END AS group_partition,
                ntile(CASE WHEN g.group_size>={terciles} THEN 3 ELSE 2 END)
                    OVER (PARTITION BY p.ry,g.group_key ORDER BY p.log_intensity,p.cik) AS group_bucket
            FROM issuer_year p JOIN m2_division_plan g USING(ry,formation_date,sic2)
            WHERE g.group_size>={minimum} AND p.valid_link AND p.revenue_available_by_formation
                AND p.positive_pounds AND p.log_intensity IS NOT NULL AND p.availability_date<p.formation_date
        ), assigned AS (
            SELECT 'division_merge' AS grouping,* FROM alternative
            UNION ALL
            SELECT 'primary',ry,formation_date,cik,'SIC:'||sic2,group_size,log_intensity,group_partition,group_bucket
            FROM signal_m2
        )
        SELECT a.*,s.config_sha256 FROM assigned a JOIN m2_review_scenarios s USING(grouping);

        CREATE TABLE s2_grouping_summary AS
        WITH used AS (
            SELECT ry,grouping,count(*) AS issuers_in_used_groups,count(DISTINCT group_key) AS groups_used,
                count(DISTINCT group_key) FILTER (WHERE group_partition='tercile') AS tercile_groups,
                count(DISTINCT group_key) FILTER (WHERE group_partition='half') AS half_groups
            FROM m2_review_membership GROUP BY ALL
        )
        SELECT n.ry,n.formation_date,s.grouping,coalesce(u.groups_used,0) AS groups_used,
               coalesce(u.issuers_in_used_groups,0) AS issuers_in_used_groups,
               n.eligible_issuers-issuers_in_used_groups AS issuers_outside_used_groups,
               coalesce(u.tercile_groups,0) AS tercile_groups,coalesce(u.half_groups,0) AS half_groups,
               s.config_sha256
        FROM m2_formation_summary n CROSS JOIN m2_review_scenarios s LEFT JOIN used u USING(ry,grouping);
    """)


def report_m3_coverage(db, config: dict, m3_active: str = "strict") -> None:
    alternative = "strict" if m3_active == "relaxed" else "relaxed"
    build_same_plant(db, config, relaxed=alternative == "relaxed", active=False)
    db.execute("CREATE TEMP TABLE m3_review_scenarios(m3_scenario VARCHAR, config_sha256 VARCHAR)")
    history = config["signals"]["m3_minimum_reporting_years"]
    db.executemany("INSERT INTO m3_review_scenarios VALUES (?,?)", [
        (scenario, review_hash(config, signal="M3", m3_scenario=scenario, minimum_history=minimum))
        for scenario, minimum in (("strict", history), ("relaxed", 6))
    ])
    db.execute(f"""
        CREATE TEMP VIEW m3_review_membership AS
        SELECT '{m3_active}' AS m3_scenario,ry,cik,qualifying_plants,log_change FROM signal_m3
        UNION ALL SELECT '{alternative}',ry,cik,qualifying_plants,log_change FROM signal_m3_{alternative};

        CREATE TABLE s3_m3_coverage AS
        WITH counts AS (
            SELECT m3_scenario,ry,count(*) AS qualifying_issuers,
                   sum(qualifying_plants)::BIGINT AS qualifying_plants
            FROM m3_review_membership GROUP BY ALL
        )
        SELECT c.ry,c.formation_date,s.m3_scenario,coalesce(n.qualifying_issuers,0) AS qualifying_issuers,
               coalesce(n.qualifying_plants,0) AS qualifying_plants,s.config_sha256
        FROM reporting_calendar c CROSS JOIN m3_review_scenarios s LEFT JOIN counts n USING(ry,m3_scenario);

        CREATE TABLE s3_m3_first_100 AS
        SELECT m3_scenario,min(formation_date) FILTER (WHERE qualifying_issuers>=100) AS first_formation,
               config_sha256
        FROM s3_m3_coverage GROUP BY m3_scenario,config_sha256;
    """)


def report_persistence_and_dispersion(db) -> None:
    db.execute("""
        CREATE TABLE s4_m2_dispersion AS
        WITH spread AS (
            SELECT ry,grouping,group_key,stddev_samp(log_intensity ORDER BY cik) AS group_sd
            FROM m2_review_membership GROUP BY ALL
        ), summary AS (
            SELECT ry,grouping,count(*) AS groups_used,median(group_sd) AS median_sd,
                min(group_sd) AS minimum_sd,max(group_sd) AS maximum_sd
            FROM spread GROUP BY ALL
        )
        SELECT c.ry,c.formation_date,s.grouping,coalesce(n.groups_used,0) AS groups_used,
               round(n.median_sd,8) AS median_sd,round(n.minimum_sd,8) AS minimum_sd,
               round(n.maximum_sd,8) AS maximum_sd,s.config_sha256
        FROM reporting_calendar c CROSS JOIN m2_review_scenarios s LEFT JOIN summary n USING(ry,grouping);

        CREATE TEMP VIEW consecutive_formations AS
        SELECT b.ry,b.formation_date,a.formation_date AS prior_formation_date
        FROM reporting_calendar a JOIN reporting_calendar b ON b.ry=a.ry+1;

        CREATE TEMP TABLE m2_consecutive_members AS
        SELECT b.ry,b.grouping,a.group_partition AS prior_partition,a.group_bucket AS prior_bucket,
               b.group_partition AS current_partition,b.group_bucket AS current_bucket,count(*) AS issuers
        FROM m2_review_membership a JOIN m2_review_membership b
            ON a.grouping=b.grouping AND a.cik=b.cik AND b.ry=a.ry+1
        GROUP BY ALL;

        CREATE TABLE s4_m2_transitions AS
        WITH categories AS (
            SELECT * FROM (VALUES ('half',1),('half',2),('tercile',1),('tercile',2),('tercile',3))
                v(partition,bucket)
        )
        SELECT f.ry,f.formation_date,f.prior_formation_date,s.grouping,
               a.partition AS prior_partition,a.bucket AS prior_bucket,
               b.partition AS current_partition,b.bucket AS current_bucket,
               coalesce(n.issuers,0) AS issuers,s.config_sha256
        FROM consecutive_formations f CROSS JOIN m2_review_scenarios s
        CROSS JOIN categories a CROSS JOIN categories b LEFT JOIN m2_consecutive_members n
            ON n.ry=f.ry AND n.grouping=s.grouping AND n.prior_partition=a.partition
            AND n.prior_bucket=a.bucket AND n.current_partition=b.partition AND n.current_bucket=b.bucket;

        CREATE TABLE s4_m2_persistence AS
        WITH totals AS (
            SELECT ry,grouping,sum(issuers)::BIGINT AS issuers_in_both,
                sum(issuers) FILTER (WHERE prior_partition='tercile' AND current_partition='tercile')::BIGINT
                    AS in_terciles_both,
                sum(issuers) FILTER (WHERE prior_partition='tercile' AND current_partition='tercile'
                    AND prior_bucket=current_bucket)::BIGINT AS same_tercile
            FROM m2_consecutive_members GROUP BY ALL
        )
        SELECT f.ry,f.formation_date,f.prior_formation_date,s.grouping,
               coalesce(n.issuers_in_both,0) AS issuers_in_both,
               coalesce(n.in_terciles_both,0) AS in_terciles_both,
               coalesce(n.same_tercile,0) AS same_tercile,
               same_tercile::DOUBLE/nullif(in_terciles_both,0) AS same_tercile_share,s.config_sha256
        FROM consecutive_formations f CROSS JOIN m2_review_scenarios s LEFT JOIN totals n USING(ry,grouping);

        CREATE TABLE s4_m2_group_turnover AS
        WITH used AS (
            SELECT DISTINCT ry,grouping,group_key FROM m2_review_membership
        ), presence AS (
            SELECT c.ry,u.grouping,u.group_key,bool_or(u.ry=c.ry) AS now_used,
                   bool_or(u.ry=c.ry-1) AS prior_used
            FROM consecutive_formations c JOIN used u ON u.ry IN (c.ry,c.ry-1)
            GROUP BY ALL
        ), changes AS (
            SELECT ry,grouping,count(*) FILTER (WHERE now_used AND NOT prior_used) AS entered,
                   count(*) FILTER (WHERE prior_used AND NOT now_used) AS left
            FROM presence GROUP BY ALL
        )
        SELECT f.ry,f.formation_date,f.prior_formation_date,s.grouping,
               coalesce(n.entered,0) AS groups_entered,coalesce(n.left,0) AS groups_left,s.config_sha256
        FROM consecutive_formations f CROSS JOIN m2_review_scenarios s LEFT JOIN changes n USING(ry,grouping);

        CREATE TABLE s4_m3_sign_persistence AS
        WITH changes AS (
            SELECT b.ry,b.m3_scenario,count(*) AS issuers_in_both,
                count(*) FILTER (WHERE sign(a.log_change)=sign(b.log_change)) AS same_sign
            FROM m3_review_membership a JOIN m3_review_membership b
                ON a.m3_scenario=b.m3_scenario AND a.cik=b.cik AND b.ry=a.ry+1
            GROUP BY ALL
        )
        SELECT f.ry,f.formation_date,f.prior_formation_date,s.m3_scenario,
               coalesce(n.issuers_in_both,0) AS issuers_in_both,coalesce(n.same_sign,0) AS same_sign,
               same_sign::DOUBLE/nullif(issuers_in_both,0) AS same_sign_share,s.config_sha256
        FROM consecutive_formations f CROSS JOIN m3_review_scenarios s LEFT JOIN changes n USING(ry,m3_scenario);
    """)


def report_screen_population(db) -> None:
    db.execute("""
        CREATE TABLE s5_screen_population AS
        WITH latest_filing AS (
            SELECT f.cik,f.fiscal_year AS ry,f.accession
            FROM sec_revenue_facts f JOIN reporting_calendar c ON f.fiscal_year=c.ry
            WHERE CAST(f.filed AS DATE)<c.formation_date
            QUALIFY row_number() OVER (PARTITION BY f.cik,f.fiscal_year
                ORDER BY CAST(f.filed AS DATE) DESC,f.accession)=1
        ), counted AS (
            SELECT m.ry,m.grouping,
                count(*) FILTER (WHERE m.group_bucket=CASE WHEN m.group_partition='tercile' THEN 3 ELSE 2 END)
                    AS highest_bucket,
                count(*) FILTER (WHERE p.fill_used) AS fill_used,
                count(*) FILTER (WHERE p.ambiguous_plant_years_held_out>0) AS ambiguous_held_out,
                count(*) FILTER (WHERE p.revenue_accession<>f.accession) AS different_revenue_filing,
                count(*) FILTER (WHERE p.revenue_accession IS NULL OR f.accession IS NULL)
                    AS filing_comparison_unverified
            FROM m2_review_membership m JOIN issuer_year p USING(ry,cik)
            LEFT JOIN latest_filing f USING(ry,cik)
            GROUP BY m.ry,m.grouping
        )
        SELECT g.ry,g.formation_date,g.grouping,n.eligible_issuers,
               g.issuers_in_used_groups AS comparison_issuers,
               coalesce(c.highest_bucket,0) AS highest_bucket_issuers,
               comparison_issuers-highest_bucket_issuers AS retained_issuers,
               g.issuers_outside_used_groups,
               g.issuers_outside_used_groups::DOUBLE/nullif(n.eligible_issuers,0) AS outside_share,
               coalesce(c.fill_used,0) AS fill_used_issuers,
               coalesce(c.ambiguous_held_out,0) AS ambiguous_held_out_issuers,
               coalesce(c.different_revenue_filing,0) AS different_revenue_filing_issuers,
               coalesce(c.filing_comparison_unverified,0) AS filing_comparison_unverified_issuers,
               g.config_sha256
        FROM s2_grouping_summary g JOIN m2_formation_summary n USING(ry,formation_date)
        LEFT JOIN counted c USING(ry,grouping);
    """)


def report_enforcement_comparison(db, config: dict) -> None:
    db.execute("""
        CREATE TEMP TABLE m4_review_scenarios(
            grouping VARCHAR,m4_entry_lag_days INTEGER,config_sha256 VARCHAR
        );
    """)
    groups = db.sql("SELECT grouping,config_sha256 FROM m2_review_scenarios").fetchall()
    lags = db.sql("SELECT m4_entry_lag_days FROM m4_lag_scenarios").fetchall()
    db.executemany("INSERT INTO m4_review_scenarios VALUES (?,?,?)", [
        (grouping, lag, review_hash(config, signal="M4", m2_config_sha256=group_hash, m4_entry_lag_days=lag))
        for grouping, group_hash in groups for (lag,) in lags
    ])
    db.execute("""
        CREATE TABLE s6_enforcement_comparison AS
        WITH definitions AS (
            SELECT DISTINCT date_definition FROM m4_formation_summary
        ), with_cases AS (
            SELECT DISTINCT m.ry,m.grouping,m.cik,e.m4_entry_lag_days,e.date_definition
            FROM m2_review_membership m JOIN signal_m4 e USING(ry,cik)
        ), counted AS (
            SELECT ry,grouping,m4_entry_lag_days,date_definition,count(*) AS issuers_with_case
            FROM with_cases GROUP BY ALL
        )
        SELECT p.ry,p.formation_date,p.grouping,s.m4_entry_lag_days,d.date_definition,
               p.comparison_issuers,coalesce(n.issuers_with_case,0) AS issuers_with_case,
               p.comparison_issuers-issuers_with_case AS issuers_without_case,
               ?::DATE AS snapshot_date,s.config_sha256
        FROM s5_screen_population p JOIN m4_review_scenarios s USING(grouping)
        CROSS JOIN definitions d LEFT JOIN counted n USING(ry,grouping,m4_entry_lag_days,date_definition);
    """, [config["signals"]["echo_and_frs_snapshot_date"]])
