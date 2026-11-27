"""Pure transformations for source fields."""

import hashlib
import json
import re
from datetime import date
from pathlib import Path


def load_config(path: Path) -> dict:
    # The configuration uses JSON syntax, a subset of YAML 1.2.
    config = json.loads(path.read_text())
    config.setdefault("usd_only", True)
    if not isinstance(config["usd_only"], bool):
        raise ValueError("usd_only must be a boolean")
    config.setdefault("m3_active", "relaxed")
    if config["m3_active"] not in ("relaxed", "strict"):
        raise ValueError("m3_active must be relaxed or strict")
    reporting_dates(config)
    enforcement_lags(config)
    return config


def reporting_dates(config: dict) -> list[tuple]:
    """Build and validate the reporting calendar before loading source data."""
    timing = config["availability"]
    raw = config["raw"]
    rows = []
    for ry in range(raw["first_ry"], raw["last_ry"] + 1):
        year = ry + timing["year_offset"]
        formation = date.fromisoformat(f"{year}-{timing['formation_month_day']}")
        tri_available = date.fromisoformat(f"{year}-{timing['usable_month_day']}")
        hold_start = date(ry + 2, 1, 1)
        hold_end = date(ry + 2, 12, 31)
        if formation <= tri_available:
            raise ValueError(f"Formation {formation} must be strictly after TRI availability {tri_available} for RY {ry}")
        if formation >= hold_start:
            raise ValueError(f"Formation {formation} must be before hold_start {hold_start} for RY {ry}")
        rows.append((ry, formation, tri_available, hold_start, hold_end))
    return rows


def enforcement_lags(config: dict) -> tuple[int, int]:
    signals = config["signals"]
    lags = (signals["m4_entry_lag_days"], signals["m4_sensitivity_lag_days"])
    if any(type(lag) is not int or lag < 0 for lag in lags) or lags[0] == lags[1]:
        raise ValueError("M4 lag scenarios must be distinct nonnegative integers")
    return lags


def config_hash(config: dict) -> str:
    encoded = json.dumps(config, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def normalize(value: str | None, rules: dict) -> str:
    text = (value or "").upper().replace("&", " AND ")
    text = re.sub(rules["state_suffix_pattern"], "", text)
    words = re.sub(r"\W", " ", text).split()
    if words and words[0] == rules["leading_article"]:
        words.pop(0)
    words = [rules["expansions"].get(word, word) for word in words]
    while words and words[-1] in rules["legal_suffixes"]:
        words.pop()
    return " ".join(words)


def meaningful(value: str | None, rules: dict) -> bool:
    raw = re.sub(r"\W+", " ", (value or "").upper()).strip()
    normalized = normalize(value, rules)
    for candidate in (raw, normalized):
        if candidate in rules["placeholders"] or candidate == "N A":
            return False
        if re.fullmatch(r"0+|NO (?:(?:U S|US|DOMESTIC|FOREIGN) )?PARENT(?: (?:CO|COMPANY|CORPORATION|NAME))?", candidate):
            return False
    return bool(normalized)


def onsite_pounds(amount: str | None, unit: str | None, form: str, rules: dict) -> float | None:
    if form != rules["form"] or amount in (None, "", "NA", "N/A"):
        return None
    value = float(amount)
    if unit and unit.casefold() == "pounds":
        return value
    if unit and unit.casefold() == "grams":
        return value / rules["grams_per_pound"]
    raise ValueError(f"Unknown release unit for a numeric Form R value: {unit!r}")
