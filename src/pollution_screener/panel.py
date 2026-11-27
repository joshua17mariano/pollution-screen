"""Build issuer-year measurements and an isolated audit replay."""

from .rules import config_hash, reporting_dates


def prepare_panel(db, config: dict) -> None:
    calendar = reporting_dates(config)
    db.execute("""
        CREATE TABLE reporting_calendar(ry INTEGER, formation_date DATE, availability_date DATE,
                                        hold_start DATE, hold_end DATE)
    """)
    db.executemany("INSERT INTO reporting_calendar VALUES (?, ?, ?, ?, ?)", calendar)
    build_plant_measurements(db)
    db.execute("""
        CREATE TABLE fiscal_revenue_choice AS
        SELECT f.*, CAST(f.filed AS DATE) < c.formation_date AS available_at_formation
        FROM sec_revenue_facts f JOIN reporting_calendar c ON f.fiscal_year=c.ry
        QUALIFY row_number() OVER (
            PARTITION BY f.cik, f.fiscal_year
            ORDER BY available_at_formation DESC NULLS LAST, (f.unit='USD') DESC,
                     f.period_end DESC, f.filed DESC, f.accession, f.taxonomy, f.tag,
                     f.unit, f.period_start, f.form, f.value
        ) = 1;

        CREATE TABLE panel_scenarios(
            scenario VARCHAR, lower_offset INTEGER, fill_enabled BOOLEAN, r3_holdout BOOLEAN,
            scenario_config_sha256 VARCHAR, issuers BIGINT, issuer_years BIGINT,
            issuers_revenue_and_positive BIGINT, issuer_years_revenue_and_positive BIGINT
        );
    """)


def build_plant_measurements(db, *, exclude_grams=False):
    amount = "sum(CAST(onsite_lb AS DECIMAL(30,9)))"
    if exclude_grams:
        amount += " FILTER (WHERE lower(trim(unit)) IS DISTINCT FROM 'grams')"
    db.execute(f"""
        CREATE TABLE plant_year_measurements AS
        SELECT ry, trifid, count(*) AS forms, count(*) FILTER (WHERE form='A') AS form_a,
               {amount} AS onsite_lb
        FROM tri_type1a WHERE trifid IS NOT NULL GROUP BY ry,trifid;
    """)


def panel_for_scenario(db, config: dict, diagnostic: bool) -> None:
    # The audit replay is temporary. Only the production scenario is exported.
    resolved = ("SELECT DISTINCT ry, trifid, cik, fill_used FROM plant_link_candidates WHERE in_date_window"
                if diagnostic else "SELECT ry, trifid, cik, fill_used FROM plant_company_links WHERE cik IS NOT NULL")
    db.execute(f"""
        CREATE OR REPLACE TABLE issuer_year AS
        WITH assigned AS (
            SELECT r.ry, r.cik, sum(m.onsite_lb) AS onsite_lb, count(*) AS plant_count,
                   sum(m.form_a)::BIGINT AS form_a_count, sum(m.forms)::BIGINT AS form_count,
                   count(*) FILTER (WHERE r.fill_used) AS fill_used_plant_year_count
            FROM ({resolved}) r LEFT JOIN plant_year_measurements m USING(ry,trifid)
            GROUP BY r.ry,r.cik
        ), held AS (
            SELECT ry,cik,count(*) AS ambiguous_plant_years_held_out
            FROM ambiguous_plant_links GROUP BY ry,cik
        ), combined AS (
            SELECT a.*, i.sic2,i.pool,
                   coalesce(h.ambiguous_plant_years_held_out,0) AS rejected_ambiguous_plant_years,
                   r.value AS revenue, r.unit AS revenue_unit, CAST(r.filed AS DATE) AS revenue_filed,
                   r.accession AS revenue_accession,r.tag AS revenue_tag,
                   cal.availability_date,cal.formation_date,
                   coalesce(r.available_at_formation,false) AS revenue_available_by_formation,
                   coalesce(a.onsite_lb>0,false) AS positive_pounds,
                   CASE WHEN a.onsite_lb IS NOT NULL AND r.value>0 THEN a.onsite_lb/r.value END AS intensity,
                   CASE WHEN r.cik IS NOT NULL THEN 'available'
                        WHEN g.cik IS NOT NULL THEN 'cache_gap' ELSE 'no_qualifying_fact' END AS revenue_status
            FROM assigned a JOIN issuer_master i USING(cik) JOIN reporting_calendar cal USING(ry)
            LEFT JOIN held h USING(ry,cik)
            LEFT JOIN fiscal_revenue_choice r ON r.cik=a.cik AND r.fiscal_year=a.ry
            LEFT JOIN sec_revenue_cache_gaps g ON g.cik=a.cik
        )
        SELECT cik,ry,sic2,pool,onsite_lb,plant_count,form_a_count,form_count,
               form_a_count::DOUBLE/nullif(form_count,0) AS form_a_share,
               CASE WHEN ? THEN 0 ELSE rejected_ambiguous_plant_years END AS ambiguous_plant_years_held_out,
               fill_used_plant_year_count,fill_used_plant_year_count::DOUBLE/plant_count AS fill_used_share,
               fill_used_plant_year_count>0 AS fill_used,
               revenue,revenue_unit,revenue_filed,revenue_accession,revenue_tag,intensity,
               CASE WHEN intensity>0 THEN ln(intensity) END AS log_intensity,
               availability_date,formation_date,true AS valid_link,revenue_available_by_formation,positive_pounds,
               revenue_status,revenue IS NOT NULL AND positive_pounds AS analysis_eligible
        FROM combined
    """, [diagnostic])
    counts = db.sql("""
        SELECT count(DISTINCT cik),count(*),
               count(DISTINCT cik) FILTER(WHERE analysis_eligible),count(*) FILTER(WHERE analysis_eligible)
        FROM issuer_year
    """).fetchall()[0]
    link = config["link"]
    db.execute("INSERT INTO panel_scenarios VALUES (?,?,?,?,?,?,?,?,?)", [
        "phase2e_diagnostic" if diagnostic else "build", link["lower_offset"], link["fill_enabled"],
        not diagnostic, config_hash(config), *counts,
    ])


def apply_currency_policy(db, usd_only: bool) -> None:
    # Preserve the matched fact and its provenance for coverage and sensitivity.
    db.execute("ALTER TABLE issuer_year ADD COLUMN revenue_non_usd BOOLEAN")
    db.execute("UPDATE issuer_year SET revenue_non_usd=coalesce(revenue_unit<>'USD',false)")
    if usd_only:
        db.execute("UPDATE issuer_year SET intensity=NULL, log_intensity=NULL WHERE revenue_non_usd")
