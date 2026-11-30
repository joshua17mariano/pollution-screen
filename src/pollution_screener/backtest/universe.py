"""Build preregistered comparison sets from the non-market DuckDB inputs."""

from copy import deepcopy
from dataclasses import replace

from ..links import link_scenario
from ..panel import apply_currency_policy, build_plant_measurements, panel_for_scenario
from ..pounds import apply_pounds_floor
from ..review import build_review_groups
from ..scenarios import clear_review_scratch
from ..signals import build_enforcement, build_intensity, build_same_plant, report_m2_coverage
from .portfolio import Member, Scenario
from .prices import Candidate


def scenario_grid():
    primary = Scenario()
    one_at_a_time = [
        primary,
        replace(primary, name="quintiles", quintiles=True),
        replace(primary, name="total_releases_m5", release="total_releases"),
        replace(primary, name="link_rule_b", link_rule="first_filing"),
        replace(primary, name="strict_m3", m3_rule="strict"),
        replace(primary, name="division_merge", grouping="division_merge"),
        replace(primary, name="one_pound_floor", release="min_pounds_floor"),
        replace(primary, name="exclude_gram_records", release="exclude_gram_records"),
        replace(primary, name="enforcement_lag_90", lag=90),
        replace(primary, name="2012_to_2018", last_return_year=2018),
        replace(primary, name="2019_to_2026", first_formation_year=2018, last_return_year=2026),
        replace(primary, name="survivorship_from_2017", first_formation_year=2017),
        replace(primary, name="at_least_3_plants", min_plants=3),
        replace(primary, name="form_a_at_most_25_pct", max_form_a=.25),
        replace(primary, name="momentum_control", momentum=True),
    ]
    return [s for scenario in one_at_a_time for s in
            (scenario, replace(scenario, fill=False, name=scenario.name+"_no_fill"))]


def source_for_fill(fill):
    return "pollution.main" if fill else "pollution.alternate_fill"


def build_total_release_measurements(db, grams_per_pound):
    db.execute("""
        CREATE TABLE plant_year_measurements AS
        WITH numeric AS (
            SELECT *,try_cast(offsite_disposal_raw AS DOUBLE) AS disposal
            FROM tri_type1a WHERE trifid IS NOT NULL
        )
        SELECT ry,trifid,count(*) AS forms,count(*) FILTER(WHERE form='A') AS form_a,
               sum(CAST(onsite_lb AS DECIMAL(30,9)) + CAST(
                   CASE WHEN lower(trim(unit))='grams' THEN disposal/?
                        WHEN lower(trim(unit))='pounds' THEN disposal END AS DECIMAL(30,9)))
                   FILTER(WHERE form='R' AND isfinite(disposal)) AS onsite_lb
        FROM numeric GROUP BY ry,trifid
    """, [grams_per_pound])


def materialize_robust_set(db, scenario, config, base, schema):
    effective = deepcopy(config)
    effective["link"]["fill_enabled"] = scenario.fill
    db.execute(f"CREATE SCHEMA {schema}")
    db.execute(f"SET search_path='{schema},{base},pollution.main'" if base != "pollution.main"
               else f"SET search_path='{schema},{base}'")
    try:
        if scenario.link_rule == "first_filing":
            effective["link"]["lower_bound"] = "first_filing"
            link_scenario(db, effective)
        db.execute("CREATE TABLE panel_scenarios AS SELECT * FROM pollution.main.panel_scenarios WHERE false")
        if scenario.release == "total_releases":
            build_total_release_measurements(db, config["release"]["grams_per_pound"])
        if scenario.release == "exclude_gram_records":
            build_plant_measurements(db, exclude_grams=True)
        panel_for_scenario(db, effective, False)
        apply_currency_policy(db, effective["usd_only"])
        if scenario.release == "min_pounds_floor":
            apply_pounds_floor(db)
        build_intensity(db, effective)
        report_m2_coverage(db, effective)
        build_review_groups(db, effective)
        if scenario.link_rule == "first_filing":
            build_same_plant(db, effective, relaxed=True)
            build_enforcement(db, effective)
    finally:
        clear_review_scratch(db)
        db.execute("SET search_path='memory.main'")


def universe_sources(db, scenario, config):
    base = source_for_fill(scenario.fill)
    group_table = base
    if scenario.release != "onsite" or scenario.link_rule != "original_10k":
        if scenario.fill and scenario.release in ("exclude_gram_records", "min_pounds_floor"):
            group_table = f"pollution.{scenario.release}"
        else:
            group_table = f"bt_{scenario.name}"
            materialize_robust_set(db, scenario, config, base, group_table)
    metric_table = group_table if scenario.link_rule == "first_filing" else base
    return group_table, metric_table


def load_formations(db, scenario, config):
    groups, links = universe_sources(db, scenario, config)
    m3 = "signal_m3_strict" if scenario.m3_rule == "strict" else "signal_m3"
    rows = db.execute(f"""
        WITH cases AS (
            SELECT DISTINCT ry,cik FROM {links}.signal_m4
            WHERE date_definition='settlement entered' AND m4_entry_lag_days=?
        )
        SELECT m.formation_date,m.cik,m.group_key,m.log_intensity,v.log_change,
               e.cik IS NOT NULL,p.plant_count,p.form_a_share
        FROM {groups}.m2_review_membership m JOIN {groups}.issuer_year p USING(ry,cik)
        LEFT JOIN {links}.{m3} v USING(ry,cik) LEFT JOIN cases e USING(ry,cik)
        WHERE m.grouping=? AND year(m.formation_date)>=?
        ORDER BY m.formation_date,m.group_key,m.cik
    """, [scenario.lag, scenario.grouping, scenario.first_formation_year]).fetchall()
    result = {}
    for formation, *record in rows:
        result.setdefault(formation, []).append(Member(*record))
    return result


def load_settlement_events(db, fill):
    return db.sql(f"""
        SELECT DISTINCT cik,event_date FROM {source_for_fill(fill)}.enforcement_case_links
        WHERE date_definition='settlement entered' ORDER BY cik,event_date
    """).fetchall()


def market_candidates(db, formation_sets):
    ciks = {m.cik for formations in formation_sets for members in formations.values() for m in members}
    records = db.sql("""
        SELECT cik,ticker,coalesce(bool_or(national_exchange),false),bool_or(symbol_claimed_by_multiple_ciks),
               first_10k_year,last_10k_year
        FROM security_master WHERE NOT no_ticker GROUP BY cik,ticker,first_10k_year,last_10k_year ORDER BY cik,ticker
    """).fetchall()
    return [Candidate(*r) for r in records if r[0] in ciks]
