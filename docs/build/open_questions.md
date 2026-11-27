# Open questions

- The original Phase 2d fuzzy seed is archived as `ledger/fuzzy_candidates_unapproved.csv`. The operative ledger contains the supplied review rows with blank approvals.
- The proposed plan `pollution-screener-plan-v0.4.md` and `hypotheses_draft.md` were absent from the checkout. This build follows the pasted specification.
- The unmatched review candidates contain `N.A.` and `USA` in some company names, for example AJINOMOTO N.A. INC and BP PRODUCTS N.A. INC. Whether a token refers to a geographic division or is part of its legal identity remains NOT VERIFIED. The build applies the specified COS and INTL expansions.
- The configured November 30 formation date is one day ahead of the December 1 availability date for the same RY. M2 and M3 emit zero rows under both specified defaults and the no-look-ahead rule.
- The cached Company Facts archive lacks 600 pool CIKs. SEC returned HTTP 404 for the 14 gap CIKs with active issuer-years. Revenue coverage for them is NOT VERIFIED. [Company Facts gaps](companyfacts_gaps.md)
- The enforcement and FRS cache verifies availability on November 25, 2026. Point-in-time case field, Registry ID and cumulative assessed penalty availability for earlier formations is NOT VERIFIED. M4 uses the verified snapshot date.
- Revenue units remain attached to fiscal facts. Currency conversion is NOT VERIFIED. The intensity formula uses the reported revenue units.
