"""Isolated M2 and financial-score sensitivity to release units and a pound floor."""

from .loaders import attach_metadata
from .panel import apply_currency_policy, build_plant_measurements, panel_for_scenario
from .review import build_review_groups
from .rules import config_hash
from .scenarios import clear_review_scratch
from .scoring import build_score
from .signals import build_intensity, report_m2_coverage


POUNDS_EXPORTS = {
    "c3_pounds_coverage": "formation_date,grouping,scenario",
    "c3_pounds_persistence": "formation_date,grouping,scenario",
}
POUNDS_SCENARIOS = ("exclude_gram_records", "min_pounds_floor")


def apply_pounds_floor(db):
    db.execute("""
        ALTER TABLE issuer_year ADD COLUMN under_one_pound BOOLEAN;
        UPDATE issuer_year SET under_one_pound=coalesce(onsite_lb<1,false);
        UPDATE issuer_year SET intensity=NULL, log_intensity=NULL WHERE under_one_pound;
    """)


def build_pounds_scenarios(db, config, m3_active):
    db.execute("""
        CREATE TABLE gram_only_issuer_year AS
        SELECT l.ry,l.cik
        FROM plant_company_links l JOIN tri_type1a t USING(ry,trifid)
        WHERE l.cik IS NOT NULL AND t.form='R' AND t.onsite_lb IS NOT NULL
        GROUP BY l.ry,l.cik HAVING bool_and(coalesce(lower(trim(t.unit))='grams',false));
    """)
    clear_review_scratch(db)
    metadata = {}
    for scenario in POUNDS_SCENARIOS:
        effective = {**config, "pounds_scenario": scenario}
        db.execute(f"CREATE SCHEMA {scenario}")
        db.execute(f"SET search_path='{scenario},main'")
        db.execute("CREATE TABLE panel_scenarios AS SELECT * FROM main.panel_scenarios WHERE false")
        if scenario == "exclude_gram_records":
            build_plant_measurements(db, exclude_grams=True)
        panel_for_scenario(db, effective, False)
        apply_currency_policy(db, config["usd_only"])
        if scenario == "min_pounds_floor":
            apply_pounds_floor(db)
        build_intensity(db, effective)
        report_m2_coverage(db, effective)
        build_review_groups(db, effective)
        build_score(db, effective)
        metadata[scenario] = attach_metadata(db, {**effective, "m3_active": m3_active}, schema=scenario)
        clear_review_scratch(db)
        db.execute("SET search_path='main'")
    report_pounds(db, config_hash({**config, "m3_active": m3_active}), metadata, config["link"]["fill_enabled"])
    return metadata


def report_pounds(db, active_hash, metadata, fill_enabled):
    for schema, label, digest in (
        ("main", "active", active_hash),
        *((scenario, scenario, metadata[scenario]["config_sha256"]) for scenario in POUNDS_SCENARIOS),
    ):
        db.execute(f"""
            CREATE TEMP TABLE c3_comparison AS
            SELECT coalesce(a.ry,s.ry) AS ry,coalesce(a.grouping,s.grouping) AS grouping,
                   a.cik IS NOT NULL AS in_active,s.cik IS NOT NULL AS in_scenario,
                   a.group_partition AS active_partition,s.group_partition AS scenario_partition,
                   a.group_bucket AS active_bucket,s.group_bucket AS scenario_bucket
            FROM main.m2_review_membership a FULL JOIN {schema}.m2_review_membership s USING(ry,grouping,cik);
        """)
        coverage = f"""
            WITH movement AS (
                SELECT ry,grouping,count(*) FILTER(WHERE in_active AND in_scenario) AS in_both,
                   count(*) FILTER(WHERE active_partition='half' AND scenario_partition='half'
                       AND scenario_bucket>active_bucket) AS half_up,
                   count(*) FILTER(WHERE active_partition='half' AND scenario_partition='half'
                       AND scenario_bucket<active_bucket) AS half_down,
                   count(*) FILTER(WHERE active_partition='tercile' AND scenario_partition='tercile'
                       AND scenario_bucket>active_bucket) AS tercile_up,
                   count(*) FILTER(WHERE active_partition='tercile' AND scenario_partition='tercile'
                       AND scenario_bucket<active_bucket) AS tercile_down,
                   count(*) FILTER(WHERE active_partition='half' AND scenario_partition='tercile') AS half_to_tercile,
                   count(*) FILTER(WHERE active_partition='tercile' AND scenario_partition='half') AS tercile_to_half,
                   count(*) FILTER(WHERE NOT in_active AND in_scenario) AS entered,
                   count(*) FILTER(WHERE in_active AND NOT in_scenario) AS exited
                FROM c3_comparison GROUP BY ALL
            ), gram AS (
                SELECT ry,count(*) AS gram_only_panel FROM gram_only_issuer_year GROUP BY ry
            )
            SELECT g.ry,g.formation_date,g.grouping,?::VARCHAR AS scenario,g.groups_used,
                   g.issuers_in_used_groups AS comparison_issuers,b.scored_issuers,
                   coalesce(gm.gram_only_panel,0) AS gram_only_issuers_in_panel,
                   coalesce(m.in_both,0) AS in_both,coalesce(m.half_up,0) AS half_up,
                   coalesce(m.half_down,0) AS half_down,coalesce(m.tercile_up,0) AS tercile_up,
                   coalesce(m.tercile_down,0) AS tercile_down,coalesce(m.half_to_tercile,0) AS half_to_tercile,
                   coalesce(m.tercile_to_half,0) AS tercile_to_half,coalesce(m.entered,0) AS entered,
                   coalesce(m.exited,0) AS exited,?::VARCHAR AS config_sha256
            FROM {schema}.s2_grouping_summary g JOIN {schema}.b3_metrics_coverage b USING(ry,grouping)
            LEFT JOIN movement m USING(ry,grouping) LEFT JOIN gram gm USING(ry)
            WHERE b.fill_enabled=?
        """
        persistence = f"""
            WITH totals AS (
                SELECT b.ry,b.grouping,count(*) AS both_tercile,
                       count(*) FILTER(WHERE a.group_bucket=b.group_bucket) AS same_tercile
                FROM {schema}.m2_review_membership a JOIN {schema}.m2_review_membership b
                  ON a.cik=b.cik AND a.grouping=b.grouping AND b.ry=a.ry+1
                WHERE a.group_partition='tercile' AND b.group_partition='tercile' GROUP BY ALL
            )
            SELECT f.ry,f.formation_date,p.formation_date AS prior_formation_date,
                   g.grouping,?::VARCHAR AS scenario,coalesce(t.both_tercile,0) AS both_tercile,
                   coalesce(t.same_tercile,0) AS same_tercile,
                   same_tercile::DOUBLE/nullif(both_tercile,0) AS same_tercile_share,?::VARCHAR AS config_sha256
            FROM reporting_calendar f JOIN reporting_calendar p ON p.ry=f.ry-1
            JOIN {schema}.s2_grouping_summary g ON g.ry=f.ry
            LEFT JOIN totals t ON t.ry=f.ry AND t.grouping=g.grouping
        """
        if schema == "main":
            db.execute("CREATE TABLE c3_pounds_coverage AS " + coverage, [label,digest,fill_enabled])
            db.execute("CREATE TABLE c3_pounds_persistence AS " + persistence, [label,digest])
        else:
            db.execute("INSERT INTO c3_pounds_coverage " + coverage, [label,digest,fill_enabled])
            db.execute("INSERT INTO c3_pounds_persistence " + persistence, [label,digest])
        db.execute("DROP TABLE c3_comparison")
