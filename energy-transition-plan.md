# Energy Transition Screener: Scope, Method, and Build Plan

Draft v0.1, November 24, 2026. Not investment advice. Educational and analytical only.
This is a separate plan from the multi-theme impact screener (impact-screener-plan.md). Differences are listed in Section 10.

## 1. Reader, decision, and question

Reader: an impact-focused investor, or a recruiter reviewing the work.
Decision: "Within US energy transition companies, where should I spend diligence time, and has real decarbonization cost or earned returns once I account for failures, commodity prices, and policy?"
The tension to examine: fossil and gas-heavy companies earn a lot but compromise climate values. Clean companies match the values but have been volatile and, in places, bankrupt.

Outputs: a ranked list, a quadrant and frontier view, a backtest section, company cards for the baseline group, and a one-page memo.

## 2. Universe, defined by rules

Candidate US-listed companies are pulled by industry code and filing type, then tagged into groups. Candidate SIC codes to confirm in the audit (not verified): 4911, 4931, 3674, 1311, 2911. Funds, SPACs, and shells are excluded.

Groups (tags, not separate datasets):
- Baseline: the largest companies by market cap in each sub-sector, with N set from the audit. Illustrative from my own knowledge, not yet verified: NextEra Energy, Duke Energy, Southern Company, Dominion Energy, Constellation Energy, Vistra, First Solar, Enphase.
- Fossil comparators: ExxonMobil, Chevron, ConocoPhillips (illustrative). Kept in the sample so the tension can be tested.
- Explore set: smaller names for deeper work. Illustrative: Ormat Technologies, Clearway Energy, Ameresco, Hannon Armstrong, Fluence Energy, Bloom Energy, Array Technologies, Shoals, Montauk Renewables.
- Failed or delisted: SunPower, Sunnova, Nikola, Hyzon, Li-Cycle (reported bankrupt, closed, or delisted in my search). Included only if the audit finds usable price and filing data for them.

Rule: hand-picked names are labeled "illustrative" in the app and excluded from statistical tests unless they also pass the rule-based screen. Non-US filers (for example Orsted) are excluded from v1 because they file differently.

## 3. Measuring impact without an ESG label

Three tiers, each rule-based and tied to a source row:
1. Verified commitment. A validated Science Based Targets initiative (SBTi) target with a publication date. Limit: a pledge, not an outcome, and skewed to large companies.
2. Observed outcome. Emissions intensity of a company's generation or assets, built from independent data: EIA plant-level fuel and generation data and Climate TRACE asset-level emissions, linked to owning companies. Limit: modeled data, partial ownership coverage, and the plant-to-company link needs name matching.
3. Asset or revenue mix. Share of generation or revenue from clean sources, from EIA capacity data and SEC filings. Limit: tagging rules must be documented and sensitivity-tested.

Rule: AI may help extract and propose matches. A human approves mappings. Fixed rules compute every score. No score is an AI opinion.

## 4. Pre-registered hypotheses and tests

Commit this file to git before running any analysis.
- H1: A portfolio sorted by impact score has Fama-French 5-factor alpha indistinguishable from zero.
- H2: Within power producers, lower emissions intensity is unrelated to returns after controlling for natural gas and oil prices.
- H3: Including failed and delisted companies changes the return gap between clean and fossil-heavy groups (survivorship test).
- H4: SBTi validation dates are not followed by abnormal returns (event study).

Methods: quadrant and frontier of financial versus impact score; tilt portfolios using each signal only from its public date forward; factor regression with robust standard errors; commodity and policy controls (policy dates chosen and committed before testing); placebo test with shuffled impact labels; sector-neutral sorts; subperiod splits. Report nulls as they land.

Limits to state: short sample for SBTi (about 2015 onward), modeled emissions, a small number of companies, policy shocks that dominate returns, and results that are descriptive and not causal.

## 5. Data sources (checked November 2026 unless noted)

| Source | Use | Status and risk |
|---|---|---|
| SEC EDGAR XBRL APIs and bulk files | Financials, filing dates | Official, free, descriptive User-Agent required. Confirm rate limits in the audit. |
| Kenneth French Data Library | Factor returns | Current through mid 2026 on pages checked. Re-download and version each pull, since history can be revised. |
| SBTi Target Dashboard | Tier 1 | Weekly updates. Dashboard changed September 24, 2026, so check the live schema first. |
| EIA open data (API and bulk) | Tier 2 and 3, commodity controls | Free, API key required, normal publication reported. Register for a key before Phase 1. Confirm plant owner fields and mapping rate. |
| Climate TRACE | Tier 2 | Free, monthly data through August 2026 in the October release, ownership for 18 subsectors, BigQuery option. Modeled estimates, not audited. |
| Prices: Yahoo Finance via yfinance (decided Nov 24, 2026) | Backtest | Free, unofficial, personal-use terms, disclosed in the README. Pin the version, cache raw pulls, keep a fallback source. Must test coverage of delisted tickers. Finviz is used by hand to browse current names only, not scraped. |
| EPA TRI and ECHO | Optional secondary signal | TRI data through reporting year 2024 on the status page, TRI Explorer offline in November 2026, EJScreen removed. Treat as optional and use bulk files only. |
| SEC climate disclosure rule, EPA GHGRP | Not used | Federal mandatory climate reporting is stayed, proposed for rescission, or in limbo. Do not build on company self-reports. |

Not verified (audit tasks): whether failed companies have usable price history, EIA plant owner coverage, Climate TRACE to SEC company match rate.

## 6. Phases and gates (about four weeks, target live around December 22)

Phase 0 (you, by hand): hypotheses file, data dictionary skeleton, memo outline. Gate: committed to git.
Phase 1 (Codex audit): prompt in Section 8. Gate: go or no-go per source, thresholds for later gates set from audit evidence.
Phase 2 (ingestion to DuckDB): schemas, loaders, cached raw data, tests. Gate: row counts reconcile, company match rates meet audit thresholds, no look-ahead test passes.
Phase 3 (scores): rule-based financial score and impact tiers, every row linked to a source ID. Gate: scores recompute by hand from stored inputs.
Phase 4 (tension analysis and backtest): hypotheses H1 to H4, robustness. Gate: results reported exactly against the pre-registered file, nulls included.
Phase 5 (Streamlit app, company cards, memo, README): Gate: public link works, a fresh clone runs from the README, limitations and "not investment advice" appear on the first screen.

Cut triggers, set now:
1. If Phase 3 gates are not passed by the end of Week 2, drop Tier 2 (observed emissions) and use Tiers 1 and 3 only.
2. If the base backtest is not done by mid Week 3, drop H4 (event study) and the subperiod tests first.
3. If more than half your Codex credits are used by the end of Week 2, cut company cards to the baseline group only.

Model guidance: use the strongest Codex model for the audit, the statistical logic, and the code review. Use a faster, cheaper model for scaffolding, tests, and Streamlit layout. Check the model picker for current names and credit costs.

## 7. Skills this demonstrates

SQL window functions and joins in DuckDB, entity resolution between plants, assets, and SEC filers, factor regression with honest statistics, look-ahead and survivorship control, event study design, tests and a one-command rebuild, data validation, and reading XBRL tags.

## 8. Phase 1 audit prompt for Codex

```
Role: You are auditing data sources for a student portfolio project, an energy
transition investing screener. Do not build the product. Verify facts and report.

Rules:
- Do not invent data, endpoints, counts, or results. If something cannot be
  reached or confirmed, write "NOT VERIFIED" and explain what you tried.
- Work in a new repo. Put outputs in docs/audit/. Keep raw samples in data/raw_samples/.
- Use Python and DuckDB. Set a descriptive User-Agent with a contact email for
  SEC requests and read the SEC fair access guidance first.
- No em dashes in any document you write.

Sample: 30 US-listed names across four groups: large utilities and power
producers, clean equipment makers, fossil comparators, and failed or delisted
companies (include SunPower, Sunnova, Nikola, Hyzon, Li-Cycle if data exists).

Tasks:
1. SEC: map names to CIKs, pull companyfacts and submissions, report which core
   fields (revenue, net income, assets, liabilities, equity, operating cash flow,
   shares) exist per company and year, with tag variants. For failed companies,
   report the last filing date and whether financials exist up to failure.
2. Prices: pull monthly adjusted prices from the planned source. Report coverage
   of delisted tickers explicitly: which exist, earliest and latest dates, and
   any survivorship gaps. Compare a sample against a second source.
3. SBTi: download the current dashboard data. Report schema, identifiers,
   status values, date fields, match rate to the sample, and recent schema changes.
4. EIA: using the API key I provide, pull plant-level generation, fuel, and
   generator capacity data. Report whether owner or operator fields exist and
   the share of sample companies you can link to plants.
5. Climate TRACE: download the power sector files. Report ownership fields,
   coverage, and the match rate of owners to sample companies, listing every
   fuzzy match that needs human review.
6. Fama-French: download monthly 3 and 5 factor files, report the date range.
7. EPA TRI and ECHO: report availability only. Do not build on them.
8. Cross-source join: a table of join keys and where each fails.

Deliverables: docs/audit/source_audit.md (per source: URL, access method,
schema, coverage, cadence, terms, risks, go or no-go), docs/audit/join_failures.md,
docs/audit/open_questions.md, and a short note on time or credits used.

Stop after the audit and wait for review.
```

## 9. Open questions for Joshua

1. Finals dates and heavy weeks to avoid?
2. Decided: Yahoo prices with the personal-use caveat disclosed in the README.
3. Can you register for a free EIA API key before the audit starts?

## 10. Differences from the original multi-theme plan

| | Original plan | This plan |
|---|---|---|
| Theme | Four SDG-style themes | One theme, energy transition |
| Private track | Form D layer | Dropped |
| Impact signals | SBTi, SDG mapping, optional EPA | SBTi plus independent observed emissions (EIA, Climate TRACE) and asset mix |
| Key new test | Placebo and mapping sensitivity | Survivorship (failed companies), commodity and policy controls, event study |
| Strength | Breadth | Depth and a sharper story |
| Main risk | Too much scope for a month | Plant-to-company matching and policy-driven returns |

## Sources

- https://sec.gov/edgar/sec-api-documentation
- https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
- https://sciencebasedtargets.org/blog/upcoming-changes-to-the-sbti-target-dashboard
- https://www.eia.gov/opendata/
- https://climatetrace.org/data
- https://www.epa.gov/toxics-release-inventory-tri-program/current-status-and-planned-updates-tri-tools
- https://eelp.law.harvard.edu/wp-content/uploads/2026/06/SEC-Climate-Rescission.pdf
