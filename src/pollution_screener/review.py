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


def report_m3_coverage(db, config: dict) -> None:
    build_same_plant(db, config, relaxed=True)
    db.execute("CREATE TEMP TABLE m3_review_scenarios(m3_scenario VARCHAR, config_sha256 VARCHAR)")
    history = config["signals"]["m3_minimum_reporting_years"]
    db.executemany("INSERT INTO m3_review_scenarios VALUES (?,?)", [
        (scenario, review_hash(config, signal="M3", m3_scenario=scenario, minimum_history=minimum))
        for scenario, minimum in (("strict", history), ("relaxed", 6))
    ])
    db.execute("""
        CREATE TEMP VIEW m3_review_membership AS
        SELECT 'strict' AS m3_scenario,ry,cik,qualifying_plants,log_change FROM signal_m3
        UNION ALL SELECT 'relaxed',ry,cik,qualifying_plants,log_change FROM signal_m3_relaxed;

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
