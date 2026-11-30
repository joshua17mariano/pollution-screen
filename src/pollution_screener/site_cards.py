"""Project the public regulatory cards from the existing, read-only database."""

from collections import Counter, defaultdict
from hashlib import file_digest
import re

import duckdb

from .rules import load_config
from .site_data import FIXUP_TIMESTAMP, NOT_VERIFIED, ROOT, envelope
from .site_names import company_display_name, require_unique_override_matches

FORMATION = "2025-12-31"
REPORTING_YEAR = 2024
CARD_COUNT = 382
CARD_SCHEMA_VERSION = "2.0.0"
DATABASE = ROOT / "data/build/pollution.duckdb"
SECURITY_DATABASE = ROOT / "data/build/security_master.duckdb"
TRI_PROGRAM = "https://www.epa.gov/toxics-release-inventory-tri-program"
SIC_SOURCE = "https://www.osha.gov/data/sic-manual"
# Standard SIC major group titles. The SEC's exact two-digit wording is unverified.
SIC_TITLES = {
    "20": "Food and Kindred Products",
    "26": "Paper and Allied Products",
    "28": "Chemicals and Allied Products",
    "29": "Petroleum Refining and Related Industries",
    "33": "Primary Metal Industries",
    "34": "Fabricated Metal Products, Except Machinery and Transportation Equipment",
    "35": "Industrial and Commercial Machinery and Computer Equipment",
    "36": "Electronic and Other Electrical Equipment and Components, Except Computer Equipment",
    "37": "Transportation Equipment",
    "38": "Measuring, Analyzing, and Controlling Instruments; Photographic, Medical and Optical Goods; Watches and Clocks",
    "49": "Electric, Gas, and Sanitary Services",
    "51": "Wholesale Trade, Nondurable Goods",
}
PENALTY_BANDS = ("zero", "under 10000", "10000 to under 100000",
                 "100000 to 1000000", "over 1000000")
POSITION_BANDS = {
    "tercile": ("lowest third", "middle third", "highest third"),
    "half": ("lower half", "upper half"),
}
EVALUATIVE = re.compile(r"\b(?:polluter|offender|clean|dirty|good|bad|best|worst)\b", re.IGNORECASE)

CARD_QUERY = """
WITH intensity AS (
    SELECT m.*,
        100.0 * (rank() OVER (PARTITION BY sic2 ORDER BY log_intensity) - 1
               + (count(*) OVER (PARTITION BY sic2, log_intensity) - 1) / 2.0)
            / (group_size - 1) AS intensity_percentile_in_group
    FROM signal_m2 m WHERE m.formation_date = ? AND m.ry = ?
), scores AS (
    SELECT cik, group_key, count(*) OVER peers AS scored_peers,
        CASE WHEN scored_peers >= 3 THEN
            100.0 * (rank() OVER (PARTITION BY group_key ORDER BY score) - 1
                   + (count(*) OVER (PARTITION BY group_key, score) - 1) / 2.0)
                / (scored_peers - 1)
        END AS score_percentile_in_group
    FROM financial_score
    WHERE formation_date = ? AND grouping = 'primary' AND fill_enabled AND score IS NOT NULL
    WINDOW peers AS (PARTITION BY group_key)
), latest_revenue AS (
    SELECT cik, fiscal_year, accession
    FROM sec_revenue_facts WHERE fiscal_year = ? AND cast(filed AS DATE) < ?
    QUALIFY row_number() OVER (PARTITION BY cik, fiscal_year
        ORDER BY cast(filed AS DATE) DESC, accession) = 1
)
SELECT m.cik, i.issuer AS name, m.sic2, m.group_size, m.ry AS reporting_year,
       m.group_partition, m.group_bucket, m.intensity_percentile_in_group, m.fill_used,
       p.onsite_lb::DOUBLE AS onsite_lb, p.revenue AS revenue_usd, 1000000 * p.intensity AS lb_per_million_usd,
       p.plant_count AS plants, p.form_a_share,
       p.fill_used_plant_year_count AS fill_used_plant_years, p.ambiguous_plant_years_held_out,
       p.revenue_accession <> r.accession AS revenue_filing_date_flag,
       s.qualifying_plants, s.log_change AS log_ratio, f.score_percentile_in_group,
       CASE WHEN fm.a5 IS NULL OR fm.a6 IS NULL OR fm.a7 IS NULL
                 OR fm.a8 IS NULL OR fm.a9 IS NULL OR fm.a10 IS NULL THEN 'missing_metric'
            WHEN f.scored_peers < 3 THEN 'insufficient_scored_peers'
       END AS score_percentile_reason,
       fm.operating_income_derived, fm.fallback_shares AS shares_fallback, fm.staleness_months,
       a.zdp IS NOT NULL AS altman_covered
FROM intensity m
JOIN issuer_master i USING (cik)
JOIN issuer_year p USING (cik, ry, formation_date)
LEFT JOIN latest_revenue r ON r.cik = m.cik AND r.fiscal_year = m.ry
LEFT JOIN signal_m3 s USING (cik, ry, formation_date)
LEFT JOIN scores f ON f.cik = m.cik AND f.group_key = 'SIC:' || m.sic2
LEFT JOIN financial_metrics fm USING (cik, ry, formation_date)
LEFT JOIN altman_zdp a USING (cik, ry, formation_date)
ORDER BY m.cik
"""


def card_national_listing(snapshot_national, source, exchange, national_exchanges):
    """Prefer the snapshot, then use a cached submissions exchange if it is absent."""
    if snapshot_national is not None:
        return snapshot_national
    return source == "sec_submissions" and exchange in national_exchanges


def ticker_fields(candidates):
    """Project national listings and record any conflicted symbol withheld."""
    national = {}
    conflicts = set()
    for ticker, listed, collision, source in candidates:
        if ticker and listed:
            if ticker not in national or source == "snapshot":
                national[ticker] = source
        if ticker and collision:
            conflicts.add(ticker)
    tickers = sorted(national.keys() - conflicts)[:4]
    if national.keys() & conflicts:
        status = "symbol conflict"
    elif not tickers:
        status = "none found"
    elif len(tickers) == 1:
        status = "one symbol"
    else:
        status = "several symbols"
    return dict(
        tickers=tickers, ticker=tickers[0] if len(tickers) == 1 else None,
        ticker_status=status, ticker_source=[national[symbol] for symbol in tickers],
    )


def card_tickers(candidates, sec_candidates, owners, national_exchanges):
    current = ticker_fields(candidates)
    if current["ticker_status"] != "none found":
        return current
    return ticker_fields(
        (ticker, exchange in national_exchanges, len(owners[ticker]) > 1, "sec_company_tickers_exchange")
        for ticker, exchange in sec_candidates
    )


def card_record(row, penalty_counts, tickers):
    log_ratio = row.pop("log_ratio")
    qualifying_plants = row.pop("qualifying_plants")
    direction = None
    if log_ratio:
        direction = "increase" if log_ratio > 0 else "decrease"
    financial = {key: row.pop(key) for key in (
        "score_percentile_in_group", "score_percentile_reason", "operating_income_derived",
        "shares_fallback", "staleness_months", "altman_covered")}
    flags = [key for key, value in (
        ("fill_used", row.pop("fill_used")),
        ("ambiguous_held_out", row["ambiguous_plant_years_held_out"]),
        ("derived_operating_income", financial["operating_income_derived"]),
        ("shares_fallback", financial["shares_fallback"]),
        ("very_small_reported_total", row["onsite_lb"] < 1),
        ("revenue_filing_date", row.pop("revenue_filing_date_flag")),
    ) if value]
    display_name = company_display_name(row["name"])
    cases = {("no penalty assessed" if band == "zero" else band): penalty_counts[band]
             for band in PENALTY_BANDS}
    bands = POSITION_BANDS[row.pop("group_partition")]
    position_band = bands[row.pop("group_bucket") - 1]
    return dict(
        row, **tickers, group_key=row["sic2"], industry_label=SIC_TITLES[row["sic2"]],
        position_band=position_band, display_name=display_name,
        display_name_changed=display_name != row["name"],
        same_plant_change=dict(qualifying_plants=qualifying_plants, direction=direction, log_ratio=log_ratio),
        cases_prior_3y=cases, cases_total=sum(cases.values()),
        financial=financial, flags=flags,
        sec_filings_url=f'https://www.sec.gov/edgar/browse/?CIK={int(row["cik"])}',
        epa_tri_program_url=TRI_PROGRAM,
    )


def cards_export(run, expected_count, sec_listings):
    with DATABASE.open("rb") as db_file:
        db_sha = file_digest(db_file, "sha256").hexdigest()
    if db_sha != run["inputs"]["pollution_database_sha256"]:
        raise ValueError("Read-only database differs from frozen Build 4c input")
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        result = db.execute(CARD_QUERY, [FORMATION, REPORTING_YEAR, FORMATION, REPORTING_YEAR, FORMATION])
        columns = [col[0] for col in result.description]
        rows = [dict(zip(columns, values)) for values in result.fetchall()]
        penalties = {}
        for cik, band, cases in db.execute("""
            SELECT cik, penalty_band, cases FROM signal_m4
            WHERE formation_date = ? AND date_definition = 'settlement entered' AND m4_entry_lag_days = 0
        """, [FORMATION]).fetchall():
            penalties.setdefault(cik, Counter())[band] += cases
    if expected_count != CARD_COUNT or len(rows) != expected_count or len({r["cik"] for r in rows}) != expected_count:
        raise ValueError("Card population does not reconcile to frozen comparison coverage")
    if any(set(penalties.get(row["cik"], {})) - set(PENALTY_BANDS) for row in rows):
        raise ValueError("A case belongs to a penalty band outside the card contract")
    require_unique_override_matches(rows)
    national_exchanges = set(load_config(ROOT / "config/pollution.yaml")["raw"]["exchange_labels"])
    candidates = defaultdict(list)
    sec_candidates = defaultdict(list)
    owners = defaultdict(set)
    for cik, ticker, exchange in sec_listings:
        sec_candidates[cik].append((ticker, exchange))
        owners[ticker].add(cik)
    with duckdb.connect(str(SECURITY_DATABASE), read_only=True) as db:
        for cik, ticker, listed, conflict, source, exchange in db.execute("""
            SELECT cik, ticker, national_exchange, symbol_claimed_by_multiple_ciks, source, exchange
            FROM security_master WHERE cik IN (SELECT unnest(?))
        """, [[row["cik"] for row in rows]]).fetchall():
            national = card_national_listing(listed, source, exchange, national_exchanges)
            # The snapshot establishes national status when present, even if the
            # same symbol also appears among the submissions rows.
            origin = "snapshot" if listed is True else "cached_submissions"
            candidates[cik].append((ticker, national, conflict, origin))
        for cik, ticker in db.execute("""
            SELECT DISTINCT cik, ticker FROM security_master WHERE ticker IS NOT NULL
        """).fetchall():
            owners[ticker].add(cik)
    if len(candidates) != len(rows):
        raise ValueError("Security master does not cover the frozen card population")
    return envelope(
        DATABASE.name, db_sha, formation_date=FORMATION, reporting_year=REPORTING_YEAR,
        fill_enabled=True, schema_version=CARD_SCHEMA_VERSION, build_timestamp=FIXUP_TIMESTAMP,
        industry_label_source=SIC_SOURCE, sec_two_digit_sic_labels=NOT_VERIFIED,
        records=[
            card_record(row, penalties.get(row["cik"], Counter()),
                        card_tickers(candidates[row["cik"]], sec_candidates[row["cik"]], owners, national_exchanges))
            for row in rows
        ],
    )
