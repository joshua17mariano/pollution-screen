"""Repackage frozen Build 4c aggregates and public regulatory data for a static site."""

import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
ANALYSIS = ROOT / "outputs/analysis_4c"
DESTINATION = ROOT / "exports/site_data"
SCHEMA_VERSION = "1.0.0"
# Fixed release timestamp so another checkout can reproduce the same bytes.
BUILD_TIMESTAMP = "2026-11-29T10:28:56Z"
FIXUP_TIMESTAMP = "2026-11-29T10:43:08Z"
NOT_VERIFIED = "NOT VERIFIED"
PLACEBO_EXPORT = "placebo_draws"
PLACEBO_EXPORT_SHA256 = "8a607a6b69247eb79018ae8c5f964ec4f099d8285fca0b0a3726528daae1eb8f"
RESULTS = {
    "results_headline": "headline",
    "results_secondary": "secondary",
    "results_robustness": "robustness",
    "placebo_summary": "placebo",
    "coverage_by_formation": "universe_coverage",
    "event_windows": "enforcement_event_windows",
    "t5_summary": "t5_filings_only",
}
FAMILIES = {
    "quintiles": "grouping", "division_merge": "grouping",
    "link_rule_b": "link rule", "primary_no_fill": "fill",
    "strict_m3": "M3 rule", "total_releases_m5": "pounds measure",
    "one_pound_floor": "pounds measure", "exclude_gram_records": "pounds measure",
    "enforcement_lag_90": "enforcement lag", "2012_to_2018": "subperiod",
    "2019_to_2026": "subperiod", "survivorship_from_2017": "survivorship",
    "at_least_3_plants": "controls", "form_a_at_most_25_pct": "controls",
    "momentum_control": "controls", "identity_R5": "identity rule",
    "exclude_moves_over_80": "data quality",
}
SERIES_LABELS = {
    "clean": "lower_intensity_tercile",
    "dirty": "higher_intensity_tercile",
}
TEXT_COLUMNS = set("""
    data_mode ff5_last_modified momentum_last_modified first_month last_month formation
    grouping link_rule m3_rule release scenario model status series identity_policy
    filing_table coverage_reason coverage_detail config_sha256
""".split())
BOOLEAN_COLUMNS = set("""
    fill_enabled quintiles passes_locked_margin excludes_locked_reference
""".split())
NUMBER_COLUMNS = set("""
    alpha_p_value annual_alpha_pct beta_CMA beta_HML beta_Mkt-RF beta_Mom beta_RMW beta_SMB
    ci_lower_pct ci_upper_pct holm_p_value margin_annual_pct max_drawdown_difference_pct_points
    maximum_form_a minimum_detectable_annual_pct reference_annual_pct tracking_error_annual_pct
    mean_event_excess_pct mean_alpha_pct median_alpha_pct percentile_2_5_pct
    percentile_97_5_pct sd_alpha_pct
""".split())


def digest(raw):
    return sha256(raw).hexdigest()


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode()


def envelope(source, source_sha256, *, schema_version=SCHEMA_VERSION,
             build_timestamp=BUILD_TIMESTAMP, **fields):
    return dict(schema_version=schema_version, source_file=source, source_sha256=source_sha256,
                build_timestamp=build_timestamp, **fields)


def manifest():
    return json.loads((ANALYSIS / "run_manifest.json").read_bytes())


def csv_value(column, raw):
    if raw in ("NULL", ""):
        return None
    if column in TEXT_COLUMNS:
        return raw
    if column in BOOLEAN_COLUMNS:
        return {"True": True, "False": False}[raw]
    if column in NUMBER_COLUMNS:
        number = float(raw)
        if not math.isfinite(number):
            raise ValueError(f"Nonfinite number in {column}")
        return number
    return int(raw)


def results_exports(run):
    exports = {}
    csv_hashes = {name: checksum for stage in run["hashes"].values() for name, checksum in stage.items()}
    lock_path = ROOT / "lock.yaml"
    lock_bytes = lock_path.read_bytes()
    if digest(lock_bytes) != run["tags"]["lock_sha256"]:
        raise ValueError("Lock file differs from the analysis manifest")
    lock = yaml.safe_load(lock_bytes)
    for export, source in RESULTS.items():
        filename = f"{source}.csv"
        raw = (ANALYSIS / filename).read_bytes()
        sha = digest(raw)
        if sha != csv_hashes[filename]:
            raise ValueError(f"Build 4c source digest differs for {filename}")
        records = [{k: csv_value(k, v) for k, v in row.items()}
                   for row in csv.DictReader(io.StringIO(raw.decode()))]
        for row in records:
            if row.get("series") in SERIES_LABELS:
                row["series"] = SERIES_LABELS[row["series"]]
            if export == "results_robustness":
                scenario = row["scenario"]
                family = scenario if scenario == "primary_no_fill" else scenario.removesuffix("_no_fill")
                row["scenario_family"] = FAMILIES[family]
        payload = envelope(filename, sha, records=records)
        if export == "results_headline":
            payload.update(margin_annual_pct=lock["margin_annual_percent"],
                           reference_annual_pct=lock["reference_annual_percent"])
        if export == "event_windows":
            payload["measurement_note"] = "Descriptive unadjusted excess returns, in percent."
        exports[export] = payload
    return exports


def write_exports(exports, destination=DESTINATION):
    destination.mkdir(parents=True, exist_ok=True)
    for name, payload in exports.items():
        (destination / f"{name}.json").write_bytes(json_bytes(payload))


def approved_placebo_draws():
    """Preserve the certified draw export without opening private market caches."""
    raw = (DESTINATION / f"{PLACEBO_EXPORT}.json").read_bytes()
    if digest(raw) != PLACEBO_EXPORT_SHA256:
        raise ValueError("Placebo draw artifact differs from the verified replay")
    return json.loads(raw)


def build_exports():
    from .site_cards import FORMATION, cards_export
    from .site_support import support_exports
    from .site_ticker_refresh import load_sec_ticker_refresh

    run = manifest()
    exports = results_exports(run)
    coverage = [row for row in exports["coverage_by_formation"]["records"]
                if row["formation"] == FORMATION]
    if len(coverage) != 1:
        raise ValueError("Requested formation is absent or duplicated in frozen coverage")
    sec_listings, sec_provenance = load_sec_ticker_refresh()
    cards = cards_export(run, coverage[0]["comparison_set"], sec_listings)
    return {**exports, "cards_2025": cards, PLACEBO_EXPORT: approved_placebo_draws(),
            **support_exports(run, cards, sec_provenance)}
