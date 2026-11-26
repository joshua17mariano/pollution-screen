"""Pure transformations for source fields."""

import hashlib
import json
import re
from pathlib import Path


def load_config(path: Path) -> dict:
    # The configuration uses JSON syntax, a subset of YAML 1.2.
    return json.loads(path.read_text())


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
        if candidate in rules["placeholders"] or candidate in ("N A", "N A N"):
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
