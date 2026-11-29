"""Deterministic display formatting for the cached company card names."""

from pathlib import Path
import re


SOURCE_DIR = Path(__file__).with_name("site_data_sources")
APPROVED_ACRONYMS = frozenset((SOURCE_DIR / "approved_acronyms.txt").read_text().split())
FILING_SUFFIX = re.compile(r"(?:\s*/[A-Z]{2,4}/?)+\s*$")
TOKEN = re.compile(r"[^\W_]+")
LEGAL_SUFFIXES = {"INC": "Inc", "CORP": "Corp", "CO": "Co"}


def company_display_name(name):
    shortened = FILING_SUFFIX.sub("", name)
    shortened = " ".join(shortened.replace("/", " ").split())

    def display_word(match):
        word = match.group()
        if word.upper() in LEGAL_SUFFIXES:
            return LEGAL_SUFFIXES[word.upper()]
        if word == "PLC" or word in APPROVED_ACRONYMS or not word.isupper():
            return word
        return word.title()

    return TOKEN.sub(display_word, shortened)
