"""Resolve exact and approved issuers from one submitted parent per plant-year."""

import csv
import re
from copy import deepcopy
from itertools import product
from pathlib import Path

from .loaders import sha256, sql_string
from .rules import config_hash, meaningful, normalize


def read_ledger(path: Path, approved_value: str, known_ciks: set) -> list[tuple]:
    if path.resolve().name == "fuzzy_candidates_unapproved.csv":
        raise ValueError("The archived fuzzy candidates are not an operative alias ledger")
    columns = ("parent_string", "candidate_cik", "approved", "reviewer", "review_date", "evidence_url", "start_ry", "end_ry")
    records = []
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != columns:
            raise ValueError(f"Unexpected alias ledger columns in {path}")
        for index, row in enumerate(reader, 2):
            if (
                None in row or any(row[field] is None for field in columns)
                or not row["parent_string"].strip()
                or not re.fullmatch(r"[0-9]{10}", row["candidate_cik"])
            ):
                raise ValueError(f"Malformed alias ledger row {index}")
            if row["approved"] == approved_value:
                try:
                    first, last = int(row["start_ry"]), int(row["end_ry"])
                except (TypeError, ValueError) as error:
                    raise ValueError(f"Approved ledger row {index} needs both RY bounds") from error
                if first > last or row["candidate_cik"] not in known_ciks or not row["parent_string"].strip():
                    raise ValueError(f"Invalid approved alias ledger row {index}")
            records.append((index, *(row[field] for field in columns)))
    return records


def prepare_links(db, config: dict, ledger_path: Path) -> None:
    rules = config["link"]
    if (
        rules["submitted_field"] != "SUBMITTED PARENT COMPANY NAME"
        or rules["fill_field"] != "PARENT COMPANY NAME"
        or rules["match"] != "exact_normalized_current_or_former_sec_name"
        or rules["upper_bound"] != "latest_original_10k_calendar_year"
        or rules["approved_alias_value"] != "Y"
        or rules["hold_out_ambiguous"] is not True
    ):
        raise ValueError("Configured link rules conflict with source or ambiguity constraints")
    labels = ", ".join(sql_string(label) for label in config["raw"]["exchange_labels"])
    digits = int(config["groups"]["sic_digits"])
    db.execute(f"""
        CREATE TABLE issuer_master AS
        WITH n AS (
            SELECT cik, list_sort(list(DISTINCT name) FILTER (WHERE name_kind = 'former')) former_names
            FROM sec_names GROUP BY cik
        ), e AS (
            SELECT cik, list_sort(list(DISTINCT exchange) FILTER (WHERE exchange IN ({labels}))) exchanges,
                   list_sort(list(DISTINCT ticker) FILTER (WHERE exchange IN ({labels}))) tickers,
                   count(*) FILTER (WHERE exchange IN ({labels})) > 0 AS exchange_snapshot_listed
            FROM sec_exchange GROUP BY cik
        )
        SELECT s.*, left(s.sic, {digits}) AS sic2, n.former_names, e.exchanges, e.tickers,
               coalesce(e.exchange_snapshot_listed, false) AS exchange_snapshot_listed,
               CAST(left(s.first_10k, 4) AS INTEGER) first_10k_year,
               CAST(left(s.last_10k, 4) AS INTEGER) last_10k_year
        FROM sec_issuers s LEFT JOIN n USING(cik) LEFT JOIN e USING(cik)
    """)
    db.execute("""
        CREATE TABLE alias_ledger(
            ledger_row INTEGER, parent_string VARCHAR, candidate_cik VARCHAR, approved VARCHAR, reviewer VARCHAR,
            review_date VARCHAR, evidence_url VARCHAR, start_ry VARCHAR, end_ry VARCHAR
        );
    """)
    known = {row[0] for row in db.sql("SELECT cik FROM issuer_master").fetchall()}
    entries = read_ledger(ledger_path, rules["approved_alias_value"], known)
    if entries:
        db.executemany("INSERT INTO alias_ledger VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", entries)
    prepare_parent_matching(db, rules)
    db.execute("INSERT INTO load_manifest VALUES (?, ?, ?, ?, ?)", [
        "alias_ledger", str(ledger_path), "", len(entries), sha256(ledger_path)
    ])


def prepare_parent_matching(db, rules: dict, replace: bool = False) -> None:
    if replace:
        db.remove_function("normalized_parent")
        db.remove_function("parent_present")
    db.create_function("normalized_parent", lambda name: normalize(name, rules), [str], str, null_handling="special")
    db.create_function("parent_present", lambda name: meaningful(name, rules), [str], bool, null_handling="special")
    db.execute("""
        CREATE OR REPLACE TABLE normalized_sec_names AS
        SELECT DISTINCT *, normalized_parent(name) AS normalized_name
        FROM sec_names WHERE normalized_parent(name) <> '';

        CREATE OR REPLACE TABLE canonical_tri_names AS
        SELECT name, normalized_parent(name) AS normalized_name, parent_present(name) AS meaningful
        FROM (
            SELECT submitted_parent AS name FROM tri_type4
            UNION SELECT reported_parent AS name FROM tri_type1a
        );

        CREATE OR REPLACE TABLE plant_parent_sources AS
        WITH sites AS (
            SELECT ry, trifid FROM tri_type4 WHERE trifid IS NOT NULL
            UNION SELECT ry, trifid FROM tri_type1a WHERE trifid IS NOT NULL
        ), submitted AS (
            SELECT ry, trifid, min(submitted_parent) FILTER (WHERE n.meaningful) AS submitted_parent,
                   min(n.normalized_name) FILTER (WHERE n.meaningful) AS submitted_normalized,
                   count(DISTINCT n.normalized_name) FILTER (WHERE n.meaningful) AS submitted_count
            FROM tri_type4 t LEFT JOIN canonical_tri_names n ON t.submitted_parent = n.name
            GROUP BY ry, trifid
        ), reported AS (
            SELECT ry, trifid, min(reported_parent) FILTER (WHERE n.meaningful) AS reported_parent,
                   min(n.normalized_name) FILTER (WHERE n.meaningful) AS reported_normalized,
                   count(DISTINCT n.normalized_name) FILTER (WHERE n.meaningful) AS reported_count
            FROM tri_type1a t LEFT JOIN canonical_tri_names n ON t.reported_parent = n.name
            GROUP BY ry, trifid
        )
        SELECT sites.*, s.submitted_parent, s.submitted_normalized, coalesce(s.submitted_count, 0) submitted_count,
               r.reported_parent, r.reported_normalized, coalesce(r.reported_count, 0) reported_count
        FROM sites LEFT JOIN submitted s USING(ry, trifid) LEFT JOIN reported r USING(ry, trifid);

    """)
    db.execute("""
        CREATE OR REPLACE TABLE approved_aliases AS
        SELECT *, normalized_parent(parent_string) AS normalized_name
        FROM alias_ledger WHERE approved = 'Y' AND parent_present(parent_string)
    """)


def lower_link_year(rules):
    if rules.get("lower_bound", "original_10k") == "first_filing":
        return "CAST(left(i.first_filing, 4) AS INTEGER)"
    if rules.get("lower_bound", "original_10k") != "original_10k":
        raise ValueError("Unrecognized link lower bound")
    return "i.first_10k_year"

def link_scenario(db, config: dict) -> None:
    rules = config["link"]
    offset = rules["lower_offset"]
    if offset not in (0, 1) or type(rules["fill_enabled"]) is not bool or rules["fill_first_ry"] < 2021:
        raise ValueError("Expected offset 0 or 1 and no fill before RY2021")
    db.execute("""
        CREATE OR REPLACE TABLE plant_link_inputs AS
        WITH eligible AS (
            SELECT *, coalesce(? AND ry >= ? AND submitted_count = 0 AND reported_count = 1, false) AS fill_used
            FROM plant_parent_sources
        )
        SELECT ry, trifid, fill_used,
               CASE WHEN fill_used THEN reported_parent WHEN submitted_count = 1 THEN submitted_parent END parent_string,
               CASE WHEN fill_used THEN reported_normalized WHEN submitted_count = 1 THEN submitted_normalized END normalized_name,
               CASE WHEN fill_used THEN 'type1a_reported_fill' WHEN submitted_count = 1 THEN 'type4_submitted' END parent_source,
               submitted_count > 1 AS submitted_conflict,
               submitted_count = 0 AND reported_count > 1 AS reported_conflict
        FROM eligible
    """, [rules["fill_enabled"], rules["fill_first_ry"]])
    db.execute(f"""
        CREATE OR REPLACE TABLE plant_link_candidates AS
        WITH candidate AS (
            SELECT p.*, n.cik, n.name_kind AS match_kind, n.name AS matched_name, n.name_from, n.name_to,
                   NULL::INTEGER AS ledger_row, NULL::VARCHAR AS approved
            FROM plant_link_inputs p JOIN normalized_sec_names n USING(normalized_name)
            UNION ALL
            SELECT p.*, a.candidate_cik, 'approved_alias', a.parent_string, NULL, NULL, a.ledger_row, a.approved
            FROM plant_link_inputs p JOIN approved_aliases a USING(normalized_name)
            WHERE p.ry BETWEEN CAST(a.start_ry AS INTEGER) AND CAST(a.end_ry AS INTEGER)
        )
        SELECT c.*, i.issuer, i.pool, i.sic2, i.first_10k_year, i.last_10k_year,
               CASE WHEN match_kind = 'former' THEN ry BETWEEN CAST(left(name_from,4) AS INTEGER)
                                                  AND CAST(left(name_to,4) AS INTEGER)
               END AS inside_former_interval,
               coalesce(ry BETWEEN {lower_link_year(rules)} - {int(offset)} AND i.last_10k_year, false) AS in_date_window
        FROM candidate c JOIN issuer_master i USING(cik);

        CREATE OR REPLACE TABLE plant_company_links AS
        WITH s AS (
            SELECT ry, trifid, count(DISTINCT cik) AS all_candidates,
                   count(DISTINCT cik) FILTER (WHERE in_date_window) AS valid_ciks,
                   min(cik) FILTER (WHERE in_date_window) AS first_valid_cik,
                   bool_or(match_kind = 'approved_alias' AND in_date_window) AS approved_alias_used
            FROM plant_link_candidates GROUP BY ry, trifid
        )
        SELECT p.*, coalesce(s.all_candidates, 0) AS all_candidates, coalesce(s.valid_ciks, 0) AS valid_ciks,
               coalesce(s.valid_ciks > 1, false) AS ambiguous,
               CASE WHEN valid_ciks = 1 THEN first_valid_cik END AS cik,
               coalesce(valid_ciks = 1 AND approved_alias_used, false) AS approved_alias_used,
               CASE WHEN valid_ciks > 1 THEN 'ambiguous' WHEN valid_ciks = 1 THEN 'linked'
                    WHEN all_candidates > 0 THEN 'outside_date_window'
                    WHEN p.submitted_conflict THEN 'conflicting_submitted_parents'
                    WHEN p.parent_string IS NULL THEN 'no_usable_parent' ELSE 'no_exact_or_approved_match' END AS status
        FROM plant_link_inputs p LEFT JOIN s USING(ry, trifid);

        CREATE OR REPLACE TABLE ambiguous_plant_links AS
        SELECT DISTINCT c.ry, c.trifid, c.cik, c.issuer, c.pool, c.sic2,
                        c.parent_string, c.normalized_name, c.parent_source, c.fill_used
        FROM plant_link_candidates c JOIN plant_company_links l USING(ry, trifid)
        WHERE c.in_date_window AND l.ambiguous;
    """)
    assert_link_integrity(db, config)


def assert_link_integrity(db, config: dict) -> None:
    rules = config["link"]
    bad_source = db.execute("""
        SELECT count(*)
        FROM (
            SELECT ry, trifid, parent_source, parent_string, normalized_name, fill_used FROM plant_link_inputs
            UNION ALL SELECT ry, trifid, parent_source, parent_string, normalized_name, fill_used FROM plant_link_candidates
            UNION ALL SELECT ry, trifid, parent_source, parent_string, normalized_name, fill_used FROM plant_company_links
        ) l LEFT JOIN plant_parent_sources p USING(ry, trifid)
        WHERE p.trifid IS NULL OR CASE l.parent_source
            WHEN 'type4_submitted' THEN l.fill_used OR p.submitted_count <> 1
                OR l.parent_string IS DISTINCT FROM p.submitted_parent
                OR l.normalized_name IS DISTINCT FROM p.submitted_normalized
            WHEN 'type1a_reported_fill' THEN NOT ? OR l.ry < ? OR NOT l.fill_used
                OR p.submitted_count <> 0 OR p.reported_count <> 1
                OR l.parent_string IS DISTINCT FROM p.reported_parent
                OR l.normalized_name IS DISTINCT FROM p.reported_normalized
            ELSE l.fill_used OR l.parent_string IS NOT NULL OR l.normalized_name IS NOT NULL
        END
    """, [rules["fill_enabled"], rules["fill_first_ry"]]).fetchall()[0][0]
    if bad_source:
        raise ValueError(f"Type 1A guard rejected {bad_source} rows with invalid parent provenance")
    failures = db.execute(f"""
        SELECT
            (SELECT count(*) FROM plant_company_links l JOIN issuer_master i USING(cik)
             WHERE NOT coalesce(l.ry BETWEEN {lower_link_year(rules)} - ? AND i.last_10k_year, false)),
            (SELECT count(*) FROM plant_company_links WHERE ambiguous AND cik IS NOT NULL),
            (SELECT count(*) FROM plant_link_candidates c LEFT JOIN alias_ledger a USING(ledger_row)
             WHERE match_kind = 'approved_alias' AND (a.approved IS DISTINCT FROM 'Y'
                OR a.candidate_cik IS DISTINCT FROM c.cik
                OR c.ry NOT BETWEEN try_cast(a.start_ry AS INTEGER) AND try_cast(a.end_ry AS INTEGER)))
    """, [rules["lower_offset"]]).fetchall()[0]
    if any(failures):
        raise ValueError(f"Link integrity failed (date, ambiguity, alias): {failures}")


def summarize_links(db, config: dict) -> list[tuple]:
    rules = config["link"]
    results = db.sql("""
        WITH retained AS (
            SELECT l.ry, l.trifid, l.cik, l.fill_used, i.pool
            FROM plant_company_links l JOIN issuer_master i USING(cik)
        ), metrics AS (
            SELECT CASE WHEN grouping(pool)=1 THEN 'ALL' ELSE pool END AS pool,
                   count(DISTINCT cik) issuers, count(DISTINCT (cik, ry)) issuer_years,
                   count(*) plant_years, count(*) FILTER (WHERE fill_used) filled_plant_years
            FROM retained GROUP BY GROUPING SETS ((pool), ())
        ), pre_holdout AS (
            SELECT CASE WHEN grouping(pool)=1 THEN 'ALL' ELSE pool END AS pool,
                   count(DISTINCT cik) AS pre_holdout_issuers,
                   count(DISTINCT (cik, ry)) AS pre_holdout_issuer_years
            FROM plant_link_candidates WHERE in_date_window GROUP BY GROUPING SETS ((pool), ())
        ), amb AS (
            SELECT count(*) FILTER (WHERE ambiguous) AS ambiguous_plant_years FROM plant_company_links
        )
        SELECT coalesce(m.pool, p.pool), coalesce(issuers, 0), coalesce(issuer_years, 0),
               coalesce(plant_years, 0), coalesce(filled_plant_years, 0),
               coalesce(pre_holdout_issuers, 0), coalesce(pre_holdout_issuer_years, 0),
               CASE WHEN coalesce(m.pool, p.pool) = 'ALL' THEN ambiguous_plant_years END
        FROM metrics m FULL JOIN pre_holdout p USING(pool) CROSS JOIN amb
    """).fetchall()
    return [(rules["lower_offset"], rules["fill_enabled"], config_hash(config), *row) for row in results]


def build_links(db, config: dict, ledger: Path, baselines: dict, on_scenario=None) -> None:
    prepare_links(db, config, ledger)
    if on_scenario is not None:
        diagnostic = deepcopy(config)
        diagnostic["link"].update(lower_offset=0, fill_enabled=False, expansions={})
        prepare_parent_matching(db, diagnostic["link"], replace=True)
        link_scenario(db, diagnostic)
        on_scenario(db, diagnostic, True)
        prepare_parent_matching(db, config["link"], replace=True)
    summaries = []
    active = (config["link"]["lower_offset"], config["link"]["fill_enabled"])
    scenarios = [pair for pair in product((0, 1), (False, True)) if pair != active] + [active]
    for offset, fill in scenarios:
        scenario = deepcopy(config)
        scenario["link"].update(lower_offset=offset, fill_enabled=fill)
        link_scenario(db, scenario)
        summaries.extend(summarize_links(db, scenario))
        if on_scenario is not None:
            on_scenario(db, scenario, False)
    db.execute("""
        CREATE TABLE link_summary(
            lower_offset INTEGER, fill_enabled BOOLEAN, scenario_config_sha256 VARCHAR, pool VARCHAR,
            issuers BIGINT, issuer_years BIGINT, plant_years BIGINT, filled_plant_years BIGINT,
            pre_holdout_issuers BIGINT, pre_holdout_issuer_years BIGINT, ambiguous_plant_years BIGINT
        )
    """)
    db.executemany("INSERT INTO link_summary VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", summaries)
    db.execute("""
        CREATE OR REPLACE TABLE link_reconciliation(
            population VARCHAR, measure VARCHAR, audit_count BIGINT,
            pre_holdout_count BIGINT, built_count BIGINT, difference BIGINT
        )
    """)
    rows = []
    for row in summaries:
        offset, fill, _, pool, issuers, issuer_years, _, _, pre_issuers, pre_issuer_years, _ = row
        if offset != 0 or fill or pool not in ("ALL", "current"):
            continue
        for measure, actual, pre in (("issuers", issuers, pre_issuers), ("issuer_years", issuer_years, pre_issuer_years)):
            key = "current_" + measure if pool == "current" else measure
            expected = baselines["link"][key]
            rows.append((pool, measure, expected, pre, actual, actual - expected))
    db.executemany("INSERT INTO link_reconciliation VALUES (?, ?, ?, ?, ?, ?)", rows)
