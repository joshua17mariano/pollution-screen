"""Formation-time signals from the issuer-year panel and resolved plant links."""

import warnings
from datetime import date

from .rules import enforcement_lags

SIGNAL_EXPORTS = {
    "signal_m2": "formation_date, sic2, cik",
    "signal_m3": "formation_date, sic2, cik",
    "signal_m4": "formation_date, m4_entry_lag_days, sic2, cik, date_definition, penalty_band",
    "m2_groups_excluded": "formation_date, sic2",
    "signal_group_coverage": "formation_date, signal, m4_entry_lag_days, sic2",
    "signal_formation_counts": "formation_date, signal, m4_entry_lag_days",
    "m2_formation_summary": "formation_date",
    "m3_formation_summary": "formation_date",
    "m4_formation_summary": "formation_date, m4_entry_lag_days, date_definition, penalty_band",
}

def build_intensity(db, config: dict) -> None:
    groups = config["groups"]
    minimum = int(groups["minimum_issuers"])
    tercile_min = int(groups["terciles_from"])
    if minimum > int(groups["halves_through"]) or int(groups["halves_through"]) + 1 != tercile_min:
        raise ValueError("The configured SIC group thresholds must be contiguous")
    db.execute(f"""
        CREATE TABLE m2_group_coverage AS
        SELECT ry,formation_date,sic2,
               count(*) FILTER (WHERE valid_link AND revenue_available_by_formation AND positive_pounds
                                 AND log_intensity IS NOT NULL) AS candidates_before_tri_cutoff,
               count(*) FILTER (WHERE valid_link AND revenue_available_by_formation AND positive_pounds
                                 AND log_intensity IS NOT NULL AND availability_date<formation_date) AS eligible_issuers
        FROM issuer_year WHERE regexp_full_match(sic2,'[0-9]{{{int(groups["sic_digits"])}}}')
        GROUP BY ry,formation_date,sic2;

        CREATE TABLE m2_groups_excluded AS
        SELECT *, CASE WHEN eligible_issuers=0 AND candidates_before_tri_cutoff>0
                       THEN 'TRI unavailable at formation' ELSE 'eligible group below minimum' END AS exclusion
        FROM m2_group_coverage WHERE eligible_issuers < {minimum};

        CREATE TABLE signal_m2 AS
        SELECT p.ry,p.formation_date,c.hold_start,c.hold_end,p.cik,p.sic2,p.log_intensity,p.revenue_unit,
               g.eligible_issuers AS group_size,
               row_number() OVER (PARTITION BY p.ry,p.sic2 ORDER BY p.log_intensity,p.cik) AS intensity_rank,
               CASE WHEN group_size >= {tercile_min} THEN 'tercile' ELSE 'half' END AS group_partition,
               ntile(CASE WHEN group_size >= {tercile_min} THEN 3 ELSE 2 END)
                    OVER (PARTITION BY p.ry,p.sic2 ORDER BY p.log_intensity,p.cik) AS group_bucket,
               p.availability_date AS tri_available_date,p.revenue_filed AS revenue_available_date,
               greatest(tri_available_date,revenue_available_date) AS latest_input_date,p.fill_used
        FROM issuer_year p JOIN m2_group_coverage g USING(ry,formation_date,sic2)
        JOIN reporting_calendar c USING(ry,formation_date)
        WHERE p.valid_link AND p.revenue_available_by_formation AND p.positive_pounds
            AND p.log_intensity IS NOT NULL AND p.availability_date<p.formation_date
            AND g.eligible_issuers >= {minimum};
    """)


def build_same_plant(db, config: dict, *, relaxed: bool = False, active: bool = True) -> None:
    signals = config["signals"]
    minimum_history = 6 if relaxed else int(signals["m3_minimum_reporting_years"])
    suffix = "" if active else ("_relaxed" if relaxed else "_strict")
    plants_table = "m3_qualified_plants" + suffix
    signal_table = "signal_m3" + suffix
    db.execute(f"""
        CREATE TABLE {plants_table} AS
        WITH history AS (
            SELECT f.ry AS formation_ry,m.trifid,count(*) AS reporting_years,
                   max(c.availability_date) AS history_available_date
            FROM reporting_calendar f JOIN reporting_calendar c
                ON c.ry <= f.ry AND c.availability_date<f.formation_date
            JOIN plant_year_measurements m ON m.ry=c.ry
            GROUP BY f.ry,m.trifid HAVING count(*) >= {minimum_history}
        )
        SELECT f.ry AS formation_ry,f.formation_date,l.cik,l.trifid,h.reporting_years,
               greatest(max(c.availability_date),h.history_available_date) AS latest_input_date,
               bool_or(l.fill_used) AS fill_used
        FROM reporting_calendar f JOIN reporting_calendar c
            ON c.ry BETWEEN f.ry-5 AND f.ry AND c.availability_date<f.formation_date
        JOIN plant_company_links l ON l.ry=c.ry AND l.cik IS NOT NULL
        JOIN plant_year_measurements m ON m.ry=l.ry AND m.trifid=l.trifid
        JOIN history h ON h.formation_ry=f.ry AND h.trifid=l.trifid
        GROUP BY f.ry,f.formation_date,l.cik,l.trifid,h.reporting_years,h.history_available_date
        HAVING count(DISTINCT c.ry)=6;

        CREATE TABLE {signal_table} AS
        WITH yearly AS (
            SELECT q.formation_ry AS ry,q.formation_date,q.cik,m.ry AS measurement_ry,
                   count(*) AS qualifying_plants,sum(m.onsite_lb) AS pounds,
                   bool_or(q.fill_used) AS fill_used,max(q.latest_input_date) AS latest_input_date
            FROM {plants_table} q JOIN plant_year_measurements m
                ON m.trifid=q.trifid AND m.ry BETWEEN q.formation_ry-5 AND q.formation_ry
            GROUP BY q.formation_ry,q.formation_date,q.cik,m.ry
        ), series AS (
            SELECT ry,formation_date,cik,max(qualifying_plants) AS qualifying_plants,
                sum(pounds) FILTER (WHERE measurement_ry>=ry-2)
                    / nullif(count(pounds) FILTER (WHERE measurement_ry>=ry-2), 0) AS recent_mean_lb,
                sum(pounds) FILTER (WHERE measurement_ry<ry-2)
                    / nullif(count(pounds) FILTER (WHERE measurement_ry<ry-2), 0) AS prior_mean_lb,
                count(pounds) FILTER (WHERE measurement_ry>=ry-2) AS recent_numeric_years,
                count(pounds) FILTER (WHERE measurement_ry<ry-2) AS prior_numeric_years,
                max(latest_input_date) AS latest_input_date,bool_or(fill_used) AS fill_used
            FROM yearly GROUP BY ry,formation_date,cik
        )
        SELECT s.*,c.hold_start,c.hold_end,i.sic2,ln(recent_mean_lb/prior_mean_lb) AS log_change
        FROM series s JOIN issuer_master i USING(cik) JOIN reporting_calendar c USING(ry,formation_date)
        WHERE qualifying_plants >= {int(signals["m3_minimum_plants"])} AND recent_mean_lb>0 AND prior_mean_lb>0;
    """)


def build_enforcement(db, config: dict) -> None:
    signals = config["signals"]
    snapshot = date.fromisoformat(signals["echo_and_frs_snapshot_date"])
    default_lag, sensitivity_lag = enforcement_lags(config)
    if db.execute("SELECT min(formation_date) < ? FROM reporting_calendar", [snapshot]).fetchone()[0]:
        warnings.warn(
            f"M4 uses the ECHO and FRS snapshot of {snapshot} for earlier formations. "
            "Historical case entry timing is NOT VERIFIED.",
            stacklevel=2,
        )
    db.execute("CREATE TABLE m4_lag_scenarios(m4_entry_lag_days INTEGER)")
    db.executemany("INSERT INTO m4_lag_scenarios VALUES (?)", [(default_lag,), (sensitivity_lag,)])
    db.execute("""
        CREATE TABLE enforcement_case_events AS
        WITH dated AS (
            SELECT activity_id,case_number,'settlement lodged' AS date_definition,settlement_lodged_date AS raw_date
            FROM echo_conclusions
            UNION ALL SELECT activity_id,case_number,'settlement entered',settlement_entered_date FROM echo_conclusions
            UNION ALL SELECT activity_id,case_number,'complaint filed',actual_date FROM echo_milestones
                WHERE sub_activity_type_code IN ('CMF','CPOA')
        ), events AS (
            SELECT activity_id,case_number,date_definition,
                   min(coalesce(try_cast(raw_date AS DATE), try_strptime(raw_date,'%m/%d/%Y')::DATE)) AS event_date
            FROM dated GROUP BY activity_id,case_number,date_definition
        ), numeric_penalty AS (
            SELECT DISTINCT activity_id,case_number,
                   try_cast(replace(fed_penalty,',','') AS DECIMAL(24,4)) AS federal_amount,
                   try_cast(replace(st_lcl_penalty,',','') AS DECIMAL(24,4)) AS local_amount
            FROM echo_penalties
        ), case_penalty AS (
            SELECT activity_id,case_number,
                   CASE WHEN count(*)=1 THEN min(federal_amount+local_amount) END AS assessed_penalty
            FROM numeric_penalty GROUP BY activity_id,case_number
        )
        SELECT e.*,p.assessed_penalty,
               CASE WHEN p.assessed_penalty=0 THEN 'zero'
                    WHEN p.assessed_penalty>0 AND p.assessed_penalty<10000 THEN 'under 10000'
                    WHEN p.assessed_penalty>=10000 AND p.assessed_penalty<100000 THEN '10000 to under 100000'
                    WHEN p.assessed_penalty>=100000 AND p.assessed_penalty<=1000000 THEN '100000 to 1000000'
                    WHEN p.assessed_penalty>1000000 THEN 'over 1000000'
                    ELSE 'unverified penalty' END AS penalty_band,
               ?::DATE AS snapshot_date
        FROM events e JOIN echo_cases c USING(activity_id,case_number)
        LEFT JOIN case_penalty p USING(activity_id,case_number)
        WHERE event_date IS NOT NULL
    """, [snapshot])
    db.execute(f"""
        CREATE TABLE enforcement_case_links AS
        WITH facilities AS (
            SELECT DISTINCT activity_id,case_number,trifid
            FROM echo_facilities JOIN frs_tris USING(registry_id)
            WHERE trifid IS NOT NULL
        ), events_at_facility AS (
            SELECT e.*,f.trifid,year(e.event_date) AS event_year
            FROM enforcement_case_events e JOIN facilities f USING(activity_id,case_number)
        ), dated_link AS (
            SELECT e.*,l.ry AS linked_ry,l.cik,l.fill_used
            FROM events_at_facility e ASOF LEFT JOIN plant_company_links l
                ON e.trifid=l.trifid AND e.event_year>l.ry
        )
        SELECT d.*,cal.availability_date AS tri_available_date
        FROM dated_link d JOIN reporting_calendar cal ON cal.ry=d.linked_ry WHERE d.cik IS NOT NULL;

        CREATE TABLE m4_case_formation AS
        WITH available_links AS (
            SELECT e.*,l.m4_entry_lag_days,e.event_date+l.m4_entry_lag_days AS case_available_date,
                   greatest(case_available_date,e.tri_available_date) AS latest_input_date
            FROM enforcement_case_links e CROSS JOIN m4_lag_scenarios l
        )
        SELECT f.ry,f.formation_date,e.cik,e.activity_id,e.case_number,e.date_definition,e.event_date,e.penalty_band,
               e.m4_entry_lag_days,e.snapshot_date,e.case_available_date,
               min(e.latest_input_date) AS latest_input_date,bool_or(e.fill_used) AS fill_used
        FROM reporting_calendar f JOIN available_links e
          ON e.event_date>f.formation_date - INTERVAL '{int(signals["enforcement_lookback_years"])} years'
          AND e.latest_input_date<f.formation_date
        GROUP BY ALL;

        CREATE TABLE signal_m4 AS
        SELECT c.ry,c.formation_date,f.hold_start,f.hold_end,c.cik,i.sic2,c.date_definition,c.penalty_band,
               c.m4_entry_lag_days,c.snapshot_date,count(*) AS cases,
               max(c.case_available_date) AS latest_case_available_date,
               max(c.latest_input_date) AS latest_input_date,bool_or(c.fill_used) AS fill_used
        FROM m4_case_formation c JOIN issuer_master i USING(cik) JOIN reporting_calendar f USING(ry,formation_date)
        GROUP BY ALL;
    """)


def assert_no_lookahead(db) -> None:
    for table in ("signal_m2", "signal_m3", "signal_m4"):
        invalid = db.sql(f"""
            SELECT count(*) FROM {table}
            WHERE latest_input_date IS NULL OR formation_date IS NULL OR latest_input_date>=formation_date
        """).fetchall()[0][0]
        if invalid:
            raise ValueError(f"No-look-ahead check failed for {table}: {invalid} rows")


def build_signals(db, config: dict, m3_active: str = "strict") -> None:
    build_intensity(db, config)
    build_same_plant(db, config, relaxed=m3_active == "relaxed")
    build_enforcement(db, config)
    assert_no_lookahead(db)
    report_signal_coverage(db, config)


def report_m2_coverage(db, config: dict) -> None:
    minimum = int(config["groups"]["minimum_issuers"])
    tercile_min = int(config["groups"]["terciles_from"])
    db.execute(f"""
        CREATE TABLE m2_formation_summary AS
        SELECT c.ry,c.formation_date,
               coalesce(sum(g.eligible_issuers),0)::BIGINT AS eligible_issuers,
               count(*) FILTER (WHERE g.eligible_issuers>={minimum}) AS groups_used,
               count(*) FILTER (WHERE g.eligible_issuers BETWEEN 1 AND {minimum}-1) AS groups_excluded_for_size,
               count(*) FILTER (WHERE g.eligible_issuers=0) AS groups_with_zero_eligible,
               count(*) FILTER (WHERE g.eligible_issuers>={tercile_min}) AS tercile_groups,
               count(*) FILTER (WHERE g.eligible_issuers BETWEEN {minimum} AND {tercile_min}-1) AS half_groups
        FROM reporting_calendar c LEFT JOIN m2_group_coverage g USING(ry,formation_date)
        GROUP BY c.ry,c.formation_date;
    """)


def report_signal_coverage(db, config: dict) -> None:
    report_m2_coverage(db, config)
    db.execute("""
        CREATE TEMP TABLE signal_scenarios AS
        SELECT * FROM (VALUES ('M2',NULL::INTEGER),('M3',NULL::INTEGER)) s(signal,m4_entry_lag_days)
        UNION ALL SELECT 'M4',m4_entry_lag_days FROM m4_lag_scenarios;

        CREATE TABLE signal_group_coverage AS
        WITH grid AS (
            SELECT formation_date,sic2 FROM issuer_year
            UNION SELECT formation_date,sic2 FROM signal_m4
        ), n AS (
            SELECT 'M2' AS signal,formation_date,sic2,NULL::INTEGER AS m4_entry_lag_days,
                   count(DISTINCT cik) AS issuers FROM signal_m2 GROUP BY ALL
            UNION ALL SELECT 'M3',formation_date,sic2,NULL::INTEGER,count(DISTINCT cik) FROM signal_m3 GROUP BY ALL
            UNION ALL SELECT 'M4',formation_date,sic2,m4_entry_lag_days,count(DISTINCT cik) FROM signal_m4 GROUP BY ALL
        )
        SELECT g.*,s.signal,s.m4_entry_lag_days,coalesce(n.issuers,0) AS eligible_issuers
        FROM grid g CROSS JOIN signal_scenarios s LEFT JOIN n
            ON g.formation_date=n.formation_date AND g.sic2 IS NOT DISTINCT FROM n.sic2 AND s.signal=n.signal
            AND s.m4_entry_lag_days IS NOT DISTINCT FROM n.m4_entry_lag_days;

        CREATE TABLE signal_formation_counts AS
        WITH n AS (
            SELECT 'M2' AS signal,formation_date,NULL::INTEGER AS m4_entry_lag_days,
                   count(*) AS rows,count(DISTINCT cik) AS issuers FROM signal_m2 GROUP BY ALL
            UNION ALL SELECT 'M3',formation_date,NULL::INTEGER,count(*),count(DISTINCT cik) FROM signal_m3 GROUP BY ALL
            UNION ALL SELECT 'M4',formation_date,m4_entry_lag_days,count(*),count(DISTINCT cik) FROM signal_m4 GROUP BY ALL
        )
        SELECT c.ry,c.formation_date,s.signal,s.m4_entry_lag_days,
               coalesce(n.rows,0) AS rows,coalesce(n.issuers,0) AS issuers
        FROM reporting_calendar c CROSS JOIN signal_scenarios s LEFT JOIN n
            ON c.formation_date=n.formation_date AND s.signal=n.signal
            AND s.m4_entry_lag_days IS NOT DISTINCT FROM n.m4_entry_lag_days;

        CREATE TABLE m3_formation_summary AS
        SELECT c.ry,c.formation_date,count(s.cik) AS qualifying_issuers,
               coalesce(sum(s.qualifying_plants),0)::BIGINT AS qualifying_plants
        FROM reporting_calendar c LEFT JOIN signal_m3 s USING(ry,formation_date)
        GROUP BY c.ry,c.formation_date;

        CREATE TABLE m4_formation_summary AS
        WITH definitions AS (
            SELECT * FROM (VALUES ('complaint filed'),('settlement entered'),('settlement lodged')) d(date_definition)
        ), bands AS (
            SELECT * FROM (VALUES ('all bands'),('zero'),('under 10000'),('10000 to under 100000'),
                ('100000 to 1000000'),('over 1000000'),('unverified penalty')) b(penalty_band)
        )
        SELECT c.ry,c.formation_date,l.m4_entry_lag_days,d.date_definition,b.penalty_band,
               count(DISTINCT s.cik) AS issuers_with_cases
        FROM reporting_calendar c CROSS JOIN m4_lag_scenarios l CROSS JOIN definitions d CROSS JOIN bands b
        LEFT JOIN signal_m4 s
            ON c.formation_date=s.formation_date AND l.m4_entry_lag_days=s.m4_entry_lag_days
            AND d.date_definition=s.date_definition AND (b.penalty_band='all bands' OR b.penalty_band=s.penalty_band)
        GROUP BY c.ry,c.formation_date,l.m4_entry_lag_days,d.date_definition,b.penalty_band;

        DROP TABLE signal_scenarios;
    """)
