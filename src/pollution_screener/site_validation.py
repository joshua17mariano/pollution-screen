"""Validate the JSON Schema subset used by the versioned site data contract."""

import json
import math
import re

from .site_cards import (
    CARD_COUNT, CARD_SCHEMA_VERSION, EVALUATIVE, FORMATION, POSITION_BANDS,
)
from .site_data import (
    DESTINATION, PLACEBO_EXPORT, RESULTS, SCHEMA_VERSION, approved_placebo_draws, manifest, results_exports,
)
from .site_names import company_display_name, require_unique_override_matches
from .site_support import support_exports

EXPORT_NAMES = set(RESULTS) | {PLACEBO_EXPORT, "cards_2025", "industries", "provenance", "sources", "glossary"}
JSON_TYPES = {
    "null": lambda value: value is None,
    "boolean": lambda value: type(value) is bool,
    "integer": lambda value: type(value) is int,
    "number": lambda value: type(value) is int or (type(value) is float and math.isfinite(value)),
    "string": lambda value: isinstance(value, str),
    "object": lambda value: isinstance(value, dict),
    "array": lambda value: isinstance(value, list),
}
FORBIDDEN_FIELDS = {"price", "return", "ret"}
IDENTIFIER_FIELDS = {"cik", "ticker", "tickers", "ticker_source", "ticker_status", "issuer", "company_name", "issuer_name"}
FIXED_RECORD_COUNTS = {
    "results_headline": 3, "results_secondary": 10, "results_robustness": 429,
    "coverage_by_formation": 15, "event_windows": 42, "placebo_summary": 2,
    "cards_2025": CARD_COUNT, PLACEBO_EXPORT: 2000,
}


def validate_schema(value, schema, path):
    types = schema["type"]
    types = [types] if isinstance(types, str) else types
    if not any(JSON_TYPES[name](value) for name in types):
        raise ValueError(f"{path}: type")
    if "const" in schema and value != schema["const"]:
        raise ValueError(f"{path}: const")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path}: enum")
    if isinstance(value, dict):
        properties = schema["properties"]
        if set(schema["required"]) - value.keys() or value.keys() - properties.keys():
            raise ValueError(f"{path}: object fields")
        for name, item in value.items():
            validate_schema(item, properties[name], f"{path}.{name}")
    if isinstance(value, list):
        if not schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", math.inf):
            raise ValueError(f"{path}: array size")
        if schema.get("uniqueItems") and len(set(value)) != len(value):
            raise ValueError(f"{path}: uniqueItems")
        for index, item in enumerate(value):
            validate_schema(item, schema["items"], f"{path}[{index}]")
    if isinstance(value, str) and "pattern" in schema and not re.search(schema["pattern"], value):
        raise ValueError(f"{path}: pattern")
    if type(value) in (int, float):
        if not schema.get("minimum", -math.inf) <= value <= schema.get("maximum", math.inf):
            raise ValueError(f"{path}: numeric bounds")


def validate_content(value, export_name, path=()):
    """Reject protected keys and evaluative words without printing any value."""
    if isinstance(value, dict):
        keys = {key.casefold() for key in value}
        if keys & FORBIDDEN_FIELDS:
            raise ValueError(f"{export_name}: prohibited field")
        if export_name != "cards_2025" and keys & IDENTIFIER_FIELDS:
            raise ValueError(f"{export_name}: issuer identifier field")
        for key, item in value.items():
            validate_content(item, export_name, (*path, key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            validate_content(item, export_name, (*path, index))
    elif isinstance(value, str):
        card_identity = (
            export_name == "cards_2025" and len(path) >= 3 and path[0] == "records"
            and isinstance(path[1], int) and path[2] in {"name", "display_name", "ticker", "tickers"}
        )
        if "\u2014" in value or (not card_identity and EVALUATIVE.search(value)):
            raise ValueError(f"{export_name}: prohibited wording")
        if export_name != "cards_2025" and re.fullmatch(r"[0-9]{10}", value):
            raise ValueError(f"{export_name}: issuer identifier value")


def validate_exports(exports, schemas, run=None):
    if set(exports) != EXPORT_NAMES or set(schemas) != EXPORT_NAMES:
        raise ValueError("Export or schema inventory differs from contract")
    for name, value in exports.items():
        validate_content(value, name)
        validate_schema(value, schemas[name], name)
        version = CARD_SCHEMA_VERSION if name == "cards_2025" else SCHEMA_VERSION
        if value["schema_version"] != version:
            raise ValueError(f"{name}: schema version")
        if name in FIXED_RECORD_COUNTS and len(value["records"]) != FIXED_RECORD_COUNTS[name]:
            raise ValueError(f"{name}: record count")

    cards = exports["cards_2025"]
    rows = cards["records"]
    if len({row["cik"] for row in rows}) != CARD_COUNT:
        raise ValueError("Duplicate or missing card identifier")
    require_unique_override_matches(rows)
    for row in rows:
        tickers = row["tickers"]
        if tickers != sorted(set(tickers)) or row["ticker"] != (tickers[0] if len(tickers) == 1 else None):
            raise ValueError("Card ticker projection differs from the sorted symbol list")
        if len(row["ticker_source"]) != len(tickers):
            raise ValueError("Ticker sources do not align with the symbol list")
        status = "none found" if not tickers else "one symbol" if len(tickers) == 1 else "several symbols"
        if row["ticker_status"] not in {status, "symbol conflict"}:
            raise ValueError("Ticker status differs from the symbol count")
        display_name = company_display_name(row["name"])
        if row["display_name"] != display_name or row["display_name_changed"] != (display_name != row["name"]):
            raise ValueError("Display name differs from the formatting rules")
        partition = "half" if row["group_size"] <= 11 else "tercile"
        if row["position_band"] not in POSITION_BANDS[partition]:
            raise ValueError("Position band differs from group size")
        if row["cases_total"] != sum(row["cases_prior_3y"].values()):
            raise ValueError("Case total differs from the penalty band sum")
        if ("very_small_reported_total" in row["flags"]) != (row["onsite_lb"] < 1):
            raise ValueError("Small-total flag differs from reported pounds")
        financial = row["financial"]
        if (financial["score_percentile_in_group"] is None) != (financial["score_percentile_reason"] is not None):
            raise ValueError("Financial score and reason do not agree")

    # Exact projections catch identifiers injected into free-text strings even
    # when a ticker overlaps an ordinary word or a legitimate study identifier.
    run = manifest() if run is None else run
    expected = results_exports(run)
    refresh = exports["provenance"]["data_vintages"]["sec_company_tickers_exchange"]
    expected.update(support_exports(run, cards, refresh))
    expected[PLACEBO_EXPORT] = approved_placebo_draws()
    for name, published in expected.items():
        if exports[name] != published:
            raise ValueError(f"{name}: differs from the approved projection")

    latest = [row for row in exports["coverage_by_formation"]["records"] if row["formation"] == FORMATION]
    if len(latest) != 1 or latest[0]["comparison_set"] != len(rows):
        raise ValueError("Card count differs from frozen coverage")


def load_schemas(directory):
    filenames = {f"{name}.schema.json" for name in EXPORT_NAMES}
    schema_dir = directory / "schemas"
    if {path.name for path in schema_dir.iterdir()} != filenames:
        raise ValueError("Unexpected files in schema directory")
    return {name: json.loads((schema_dir / f"{name}.schema.json").read_bytes()) for name in EXPORT_NAMES}


def validate_directory(directory=DESTINATION):
    if {file.name for file in directory.iterdir()} != {f"{name}.json" for name in EXPORT_NAMES} | {"schemas"}:
        raise ValueError("Unexpected files in site data directory")
    exports = {name: json.loads((directory / f"{name}.json").read_bytes()) for name in EXPORT_NAMES}
    validate_exports(exports, load_schemas(directory))
    return sum(path.stat().st_size for path in directory.rglob("*") if path.is_file())
