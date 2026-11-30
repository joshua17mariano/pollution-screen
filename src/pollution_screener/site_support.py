"""Methodology, source notes and frozen input vintages for the site data."""

from collections import Counter

from .site_cards import SIC_SOURCE, SIC_TITLES
from .site_data import ANALYSIS, FIXUP_TIMESTAMP, NOT_VERIFIED, ROOT, digest, envelope
from .site_ticker_refresh import SEC_TICKERS_URL

# Commit that publishes the completed Build 4c manifest and final checkpoint.
PIPELINE_COMMIT = "7a29ccb438c572100a5f8f7a6a98e6dd59477b46"
EPA_TERMS = (
    "EPA's general copyright notice describes noncommercial, scientific and educational use "
    "of EPA-site documents. A dataset-specific reuse license is NOT VERIFIED."
)
EPA_TERMS_URL = "https://www.epa.gov/web-policies-and-procedures/epa-disclaimers"
FRENCH_LIBRARY = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html"
SOURCES = (
    ("EPA TRI Basic Plus", "https://www.epa.gov/node/17437",
     "Facility on-site releases, Form A use and reported parent fields.", EPA_TERMS_URL, EPA_TERMS),
    ("EPA ECHO ICIS-FE&C", "https://echo.epa.gov/tools/data-downloads/icis-fec-download-summary",
     "Civil enforcement settlement dates and assessed penalty components.", EPA_TERMS_URL, EPA_TERMS),
    ("EPA Facility Registry Service", "https://echo.epa.gov/tools/data-downloads/frs-download-summary",
     "Facility identifiers used to connect ECHO cases to TRI facilities.", EPA_TERMS_URL, EPA_TERMS),
    ("SEC EDGAR", "https://www.sec.gov/search-filings/edgar-application-programming-interfaces",
     "Public filing identifiers, company names, filing dates, SIC codes and financial facts.",
     "https://www.sec.gov/about/privacy-information",
     "Public access is subject to SEC website policy and fair access guidance. "
     "A dataset-specific redistribution license is NOT VERIFIED."),
    ("SEC company ticker and exchange list", SEC_TICKERS_URL,
     "National-exchange symbols by issuer identifier for cards with no cached symbol.",
     "https://www.sec.gov/about/privacy-information",
     "The file's terms for reuse are NOT VERIFIED."),
    ("OSHA SIC Manual", SIC_SOURCE,
     "Standard SIC major group titles used for the industry display.",
     "https://www.osha.gov/aboutosha/website-policies",
     "A dataset-specific reuse license is NOT VERIFIED."),
    ("Yahoo Finance via yfinance", "https://finance.yahoo.com/",
     "Adjusted histories used to compute the locked study aggregates.",
     "https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html",
     "The yfinance documentation describes Yahoo data as intended for personal use. "
     "Data redistribution rights are NOT VERIFIED."),
    ("Kenneth R. French Data Library", FRENCH_LIBRARY,
     "Five-factor and momentum controls used for the locked estimates.", FRENCH_LIBRARY,
     "An explicit redistribution license is NOT VERIFIED in the library page or ZIP headers."),
)
GLOSSARY = {
    "on-site releases": "TRI Form R quantities released at a reporting facility, expressed in pounds. "
                       "The total excludes transfers to other facilities.",
    "Form A": "A TRI certification statement that eligible reporters may submit in place of Form R. "
              "It records certification without quantities used for the on-site measure.",
    "intensity": "On-site pounds per million dollars of reported revenue in USD.",
    "percentile within group": "Position from 0 to 100 among peers. Intensity percentiles increase "
                              "with pounds per revenue. Ties receive the average of their positions. "
                              "Financial score percentiles use the peers with a complete score.",
    "position band": "The saved intensity group assignment. Groups of 10 or 11 use halves. "
                     "Groups of at least 12 use thirds.",
    "same-plant change": "Natural log of the ratio of mean on-site pounds in 2022 to 2024 "
                         "to mean pounds in 2019 to 2021 for the same qualifying plants.",
    "enforcement penalty bands": "Cases with a settlement entered in the prior three years are "
                                 "counted by assessed penalty in dollars. No penalty assessed is the "
                                 "zero-dollar band. Cases total is the sum across the bands.",
    "formation": "December 31 of the year after the TRI reporting year. "
                 "The holding period covers the following calendar year.",
    "alpha": "The regression intercept after accounting for the stated factors, expressed here "
             "as an annual percentage using 12 times the monthly intercept.",
    "margin": "The locked annual alpha threshold of -2.0 percent. "
              "The headline rule passes when the lower confidence bound exceeds it.",
    "reference line": "The locked annual reference of -0.9 percent. "
                      "The study reports whether the headline confidence interval excludes it.",
    "comparison set": "Issuers with eligible on-site pounds and USD revenue in SIC groups "
                      "that meet the minimum size for the formation.",
    "survivors-only": "The locked market sample uses histories tied to issuers with available "
                      "current ticker mappings. Companies lacking usable histories may be absent.",
    "ticker symbols": "Up to four current national-exchange symbols per issuer, listed alphabetically "
                      "from cached SEC submissions and the exchange snapshot. A symbol claimed by more "
                      "than one issuer is omitted and recorded as a symbol conflict.",
    "display name": "The company name shown on its card. Formatting removes filing qualifiers and slashes, "
                    "normalizes Inc, Corp and Co, and uses title case for uppercase words outside the "
                    "approved acronym list. The source spelling of plc or PLC is preserved. Exact "
                    "name overrides supply brand spelling, capitalization and punctuation. The source name is retained.",
    "very_small_reported_total": "The on-site TRI total is under one pound before display rounding.",
    "fill": "From reporting year 2021, eligible blank submitted-parent entries can use the reported "
            "parent on Type 1A. The resulting links retain a flag.",
}


def support_exports(run, cards, sec_provenance):
    counts = Counter(row["group_key"] for row in cards["records"])
    industries = [dict(code=code, name=SIC_TITLES[code], group_size=count,
                       formation_date=cards["formation_date"])
                  for code, count in sorted(counts.items())]
    if any(row["group_size"] != counts[row["group_key"]] for row in cards["records"]):
        raise ValueError("Card group size does not reconcile to industry membership")

    inputs = run["inputs"]
    config_raw = (ROOT / "config/pollution.yaml").read_bytes()
    if digest(config_raw) != inputs["config_file_sha256"]:
        raise ValueError("Configuration differs from the committed analysis manifest")
    manifest_sha = digest((ANALYSIS / "run_manifest.json").read_bytes())
    provenance = envelope(
        "run_manifest.json", manifest_sha, build_timestamp=FIXUP_TIMESTAMP, **run["tags"],
        pipeline_commit=PIPELINE_COMMIT,
        config_sha256=inputs["config_sha256"], config_file_sha256=inputs["config_file_sha256"],
        data_vintages=dict(
            tri_file_vintage=dict(reporting_year=2024, basic_plus_update_date="2025-11-17",
                                  forms_processed_through="2025-11-05"),
            echo_snapshot_date="2026-11-25", frs_snapshot_date="2026-11-25",
            historical_case_entry_timing=NOT_VERIFIED,
            sec_company_tickers_exchange=sec_provenance,
            ff5_last_modified=inputs["ff5_last_modified"],
            momentum_last_modified=inputs["momentum_last_modified"],
        ),
        placebo_draws=dict(status="VERIFIED", detail="Guarded, cache-only replay with seed 20261127. "
                           "All five statistics matched the committed precision for each fill setting. "
                           "Each setting has 1000 finite draws."),
        card_identity_r6=dict(status=NOT_VERIFIED, detail="Build 4c preserved counts only."),
        sec_two_digit_sic_labels=dict(status=NOT_VERIFIED, source_used=SIC_SOURCE),
    )
    return {
        "industries": envelope(cards["source_file"], cards["source_sha256"], records=industries,
                               industry_label_source=SIC_SOURCE),
        "provenance": provenance,
        "sources": envelope("run_manifest.json", manifest_sha, records=[
            dict(name=name, url=url, supplies=supplies, terms_url=terms_url, terms_note=note)
            for name, url, supplies, terms_url, note in SOURCES]),
        "glossary": envelope("lock.yaml", run["tags"]["lock_sha256"], build_timestamp=FIXUP_TIMESTAMP, records=[
            dict(term=term, definition=text) for term, text in GLOSSARY.items()]),
    }
