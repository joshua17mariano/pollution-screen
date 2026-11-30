# Open questions

- The original Phase 2d fuzzy seed is archived as `ledger/fuzzy_candidates_unapproved.csv`. The operative ledger contains the supplied review rows with blank approvals.
- The proposed plan `pollution-screener-plan-v0.4.md` and `hypotheses_draft.md` were absent from the checkout. This build follows the pasted specification.
- The unmatched review candidates contain `N.A.` and `USA` in some company names, for example AJINOMOTO N.A. INC and BP PRODUCTS N.A. INC. Whether a token refers to a geographic division or is part of its legal identity remains NOT VERIFIED. The build applies the specified COS and INTL expansions.
- The cached Company Facts archive lacks 600 pool CIKs. SEC returned HTTP 404 for the 14 gap CIKs with active issuer-years. Revenue coverage for them is NOT VERIFIED. [Company Facts gaps](companyfacts_gaps.md)
- The ECHO and FRS snapshot is dated November 25, 2026. Historical case entry timing and point-in-time case attributes, Registry ID links and assessed penalties are NOT VERIFIED. M4 uses event date plus a 0-day baseline lag or a 90-day sensitivity lag.
- Revenue units remain attached to fiscal facts. Currency conversion is NOT VERIFIED. The intensity formula uses the reported revenue units.
