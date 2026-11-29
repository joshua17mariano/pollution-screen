"""Deterministic display formatting for the cached company card names."""

from collections import Counter
import csv
from pathlib import Path
import re


SOURCE_DIR = Path(__file__).with_name("site_data_sources")
APPROVED_ACRONYMS = frozenset((SOURCE_DIR / "approved_acronyms.txt").read_text().split())
FILING_SUFFIX = re.compile(r"(?:\s*/[A-Z]{2,4}/?)+\s*$")
TOKEN = re.compile(r"[^\W_]+")
LEGAL_SUFFIXES = {"INC": "Inc", "CORP": "Corp", "CO": "Co"}


def normalize_display_name(name):
    shortened = FILING_SUFFIX.sub("", name)
    shortened = " ".join(shortened.replace("/", " ").split())

    def display_word(match):
        word = match.group()
        if word in {"s", "S"} and match.start() and shortened[match.start() - 1] in "'’":
            return "s"
        if word.upper() in LEGAL_SUFFIXES:
            return LEGAL_SUFFIXES[word.upper()]
        if word == "PLC" or word in APPROVED_ACRONYMS or not word.isupper():
            return word
        return word.title()

    return TOKEN.sub(display_word, shortened)


def load_overrides():
    overrides = {}
    with (SOURCE_DIR / "display_name_overrides.tsv").open(encoding="utf-8", newline="") as source:
        for name, display in csv.reader(source, delimiter="\t"):
            if not name or not display or name in overrides:
                raise ValueError("Display name overrides require unique, nonempty source keys and values")
            overrides[name] = display
    return overrides


DISPLAY_NAME_OVERRIDES = load_overrides()


def require_unique_override_matches(cards):
    counts = Counter(card["name"] for card in cards)
    invalid_count = sum(counts[name] != 1 for name in DISPLAY_NAME_OVERRIDES)
    if invalid_count:
        raise ValueError(f"{invalid_count} display name override keys lack exactly one card")


def company_display_name(name):
    if name in DISPLAY_NAME_OVERRIDES:
        return DISPLAY_NAME_OVERRIDES[name]
    return normalize_display_name(name)
