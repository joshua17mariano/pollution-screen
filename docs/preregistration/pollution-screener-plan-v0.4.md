# Industrial Pollution and Investment Performance Screener: Scope, Method, and Build Plan

**Status:** historical planning document (plan version 0.4, with an update section added after the November 26, 2026 build). The locked design is lock.yaml with amendment A1; where this document differs, lock.yaml governs. Open questions in Section 12 were resolved before the lock.


Draft v0.4, November 25, 2026 (formation date corrected November 26, 2026). Supersedes the energy transition plan (v0.3), which stays in git history. The repo keeps its name for now. Not investment advice. Educational and analytical only. Results are historical simulation and association, not causal claims.

Amendment note. Every audit so far was report-only. No returns, prices, or performance statistics have been computed. The hypotheses in hypotheses_draft.md and the design below are therefore set before any return data was seen. Commit both files before Phase 5 begins. After any returns are computed, a change is a dated amendment with its reason.

## 0. Project history

1. **Energy transition plan (v0.1 to v0.3, November 24 to 25).** Phase 1 and 1b audits of SEC, SBTi, EIA, Climate TRACE, and prices.
2. **Why it was dropped.** SBTi covers pledges and barely covers US energy companies (0 of 82 oil, gas, and refining candidates; 5 of 63 utilities). The recoded comparison set had 202 companies, with four clear energy names. Usable history was about 2021 onward. Company-level energy emissions did not link.
3. **Source-first review (November 25).** Candidates were checked against filters: outcomes not pledges, independent or regulator-collected, linkable to 100 or more listed companies, 5 or more years, free, stable. EPA TRI, HMDA, OSHA, and DOL enforcement looked strongest. Industrial pollution (TRI) was chosen.
4. **Phase 2a (coverage test).** 487 issuers linked by exact name. Showed a name-normalization bug.
5. **Rematch.** Corrected normalization raised links to 555 issuers.
6. **Phase 2b.** Showed both TRI Type 1A parent fields contain names that predate the company.
7. **Acquisition check.** Plant counts for known mergers and spin-offs were flat, which is consistent with names harmonized to current owners.
8. **Phase 2c.** Found why: Type 1A parent names are fixed per plant (0 of 33,757 plants change), and EPA documents them as the current parent. Type 4 has a separate submitted parent that follows real corporate history. Found plant panel, acquisition counts, exited registrants, and case-level enforcement data.
9. **Phase 2d (Type 4 rematch).** Results in Section 8.
10. **Failed-company set.** SunPower (one plant, blank parent) and Nikola (one plant, 2023 to 2024) do not work. Replaced by exited registrants.

## 1. Reader, decision, and question

Reader: an impact-focused investor, or a recruiter reviewing the work.

Decision: "Within US industrial companies, where should I spend diligence time on pollution, and would a rule-based pollution screen have cost or earned anything, accounting for failures and known risk factors?"

Question type: an investment thesis test, not a causal claim. The study asks what a rule-based screen would have done historically using only information public at the time. It does not claim that pollution caused any return.

Headline thesis: **to be locked before any returns are computed** (Section 5 and hypotheses_draft.md). Candidates: (1) screening out the dirtiest companies within each industry costs little, (2) companies that cut releases at their own plants later outperform, (3) dirty companies earn a premium, (4) enforcement settlements are followed by weaker returns.

Outputs:
- A company-year panel with pollution measures, financial score, and enforcement history.
- Industry-neutral portfolio tests for the locked thesis and the secondary theses.
- A diligence list: intensity within industry, same-plant trend, enforcement history, financial score.
- A filings-based survivorship check on exited registrants.
- Company cards, a one-page memo, and an app.

## 2. Design in plain language

TRI plants report their own releases, with a parent company name. We link each plant to a public company through the parent name EPA recorded for that year (Type 4 submitted parent), add up each company's on-site releases, divide by revenue, and rank companies against same-industry peers. Each year's data is treated as public only from December 1 of the following year. Portfolios are formed from those ranks and compared with a benchmark using standard factor models.

## 3. Universe and linking rules

**Source of company attribution [E1].** Type 4 SUBMITTED PARENT COMPANY NAME only. Type 1A parent fields (reported and standardized) are not used for links, because EPA describes them as current-parent fields and 0 of 33,757 plants change them across years. They are used only in diagnostic comparisons.

**Name normalization.** Uppercase; "&" to "AND"; remove one trailing state suffix such as "/DE/" or "/NEW/"; replace remaining punctuation with spaces; remove a leading "THE"; repeatedly remove trailing INC, INCORPORATED, CORP, CORPORATION, CO, COMPANY, LTD, LIMITED, LLC, LP, PLC, THE. Keep HOLDINGS and GROUP.

**Candidate issuers.** Exchange-listed domestic operating companies (current roster) plus historical SEC registrants found through the SEC CIK lookup file, using current and former SEC names.

**Date window rule (Rule C′) [E2].** A link is valid for reporting year RY only if RY is on or after the calendar year of the issuer's earliest original 10-K and on or before the calendar year of its latest original 10-K. The lower bound was in Phase 2d. The upper bound was not. Phase 2d shows 62 of 65 linked exited CIKs in RY2024 had a latest 10-K before 2024, so links continue after the registrant stopped filing. The upper bound is added in Phase 2e.

**Ambiguity handling [E3].**
- A plant-year whose parent string matches more than one CIK in the valid window is held out of company totals and counted in an "ambiguous" flag.
- Name reuse and spin-offs (Crane, Core Laboratories, Linde, Danaher, Marathon Oil, Kraft Foods, Dow) are resolved in the mapping ledger, with reviewer, date, evidence, and effective dates.
- Fuzzy matches are never used until approved in the ledger.
- Parent strings that are subsidiary names (for example nVent) are missed. This is a stated limit.

**Panel eligibility.** An issuer-year enters the analysis panel if the link is valid, annual revenue is available for the fiscal year matching the reporting year, and numeric on-site pounds are positive.

**Industry groups.** Two-digit SIC of the issuer. A group is used in neutral sorts if it has at least 10 eligible issuers at the formation date. Smaller groups are excluded from neutral sorts and reported separately.

## 4. Measurement dictionary

### 4.1 Pollution measures

| ID | Measure | Definition | Notes |
| --- | --- | --- | --- |
| M1 | On-site releases | Sum of Form R 1a on-site totals across a company's linked plants in the RY, grams converted at 453.59237 per pound | Form A excluded from numeric statistics (7.46% of attributed forms). Zeros kept. Transfers to other sites excluded, because they appear at two plants. |
| M2 | Release intensity | M1 divided by annual revenue for the matching fiscal year | Log transform. Ranked within industry group. Pounds are not toxicity weighted. |
| M3 | Same-plant change | Log ratio of mean on-site pounds over RY t-2 to t versus RY t-5 to t-3, across plants that report in at least 10 years and are linked to the company throughout | Requires at least 3 qualifying plants. Isolates operational change from acquisitions. |
| M4 | Enforcement history | Count of formal cases attributed to the company in the prior 3 years, by case date definition and penalty band | Penalty is the sum of the federal and state or local assessed components, because the master field is blank for linked cases. |
| M5 | Total releases (robustness) | M1 plus off-site disposal as in Phase 2a | Includes double counting of transfers. |

### 4.2 Financial score (Track A from v0.3, kept)

Metrics: revenue growth, operating margin, return on assets, liabilities to assets, operating cash flow margin, share count growth. Each is a percentile rank within industry group, oriented so higher is better. Buckets (growth, profitability, cash generation, balance sheet, dilution) are averaged with equal weight. Tag priority lists, derived liabilities (assets minus equity as fallback, flagged), filing-level fallback for custom tags, and staleness flags carry over. Valuation is excluded from the score.

### 4.3 Availability and lag rules

- Pollution data for RY t is usable from December 1 of year t+1. EPA posted preliminary files about 7 months after year-end and revised files in late October or mid November, so the lag is conservative. The files used are the November 2025 vintage. Whether early values changed after first publication is NOT VERIFIED.
- Fundamentals are usable from the original filing date.
- Enforcement events are usable from the event date used by the thesis (Section 5).
- RY2025 data was not posted as of November 25, 2026. The latest usable year is RY2024.

## 5. Hypotheses

Full definitions are in hypotheses_draft.md. Summary:

| ID | Thesis | Test | Status |
| --- | --- | --- | --- |
| T1 | Excluding the dirtiest tercile within each industry does not cost risk-adjusted return | Non-inferiority of the screened portfolio's alpha relative to the unscreened universe | Candidate headline |
| T2 | Companies that cut releases at their own plants later earn higher risk-adjusted returns | Within-industry long-short on M3 | Secondary |
| T3 | Dirtier companies earn a premium | Within-industry long-short on M2, the reverse of T1's screen | Same regression as T1 |
| T4 | Enforcement settlements are followed by abnormal returns | Event study and prior-case sorts | Descriptive |
| T5 | Intensity and the financial score do not separate exited registrants from survivors before exit | Filings-only comparison | Always runs, descriptive |

**Lock rule.** One headline is chosen and the non-inferiority margin is fixed before any returns are computed. All other theses are labeled secondary and corrected for the number of tests.

**Decision guide from the audit counts (pre-upper-bound):**
- T1 and T3: about 580 to 690 issuers per year and 13 to 16 industry groups with 10 or more issuers. Well supported.
- T2: needs a recount of continuing plants under Type 4. Under the Type 1A links, 13,393 plants had both comparison windows, and 301 of 541 issuers had 3 or more long-reporting plants.
- T4: 58 settlement-entered cases with assessed components over $1 million and 313 over $100,000, spread over 15 years. Weak for an event study.
- T5: 87 of 89 exited CIKs link in at least one year, but revenue facts are sparse for older exits.

## 6. Methods

- Returns: monthly adjusted total returns from Yahoo for names with price history. Survivors only unless a delisting-aware source is approved. Window: first formation December 31, 2011 (RY2010), returns from January 2012 through September 2026, about 177 months.
- Portfolios: equal weight, annual formation on December 31 (after the December 1 availability date), 12-month holding period from January.
- Factor model: Fama-French 5-factor with Newey-West standard errors. Momentum as a robustness control. Industry-neutral construction.
- Robustness: terciles versus quintiles, M5 instead of M1, Rule B instead of C′, subperiod split (2011 to 2018, 2019 to 2026), placebo (intensity shuffled within industry), excluding Form A-only companies.
- Power: before looking at any estimate, compute the smallest alpha or active return each test can detect from its residual volatility and sample length. Report it with every result.
- Non-inferiority: report the confidence interval of the active alpha and the margin.
- Survivorship: filings-only check (T5) always. A returns version depends on delisting data (Section 10).
- Report nulls as they land.

## 7. Data sources and terms

| Source | Use | Status |
| --- | --- | --- |
| EPA TRI Basic Plus (Type 1A, Type 4), November 2025 vintage | Plant releases, submitted parent | Downloaded RY2010 to RY2024. General EPA copyright notice allows noncommercial and educational use. Dataset-specific license NOT VERIFIED. Do not commit raw files. |
| EDGI Zenodo deposit (November 2024 vintage) | Vintage comparison | Verified checksums. |
| EPA ECHO Exporter, FRS, ICIS-FE&C | Plant-to-enforcement bridge, case dates, penalties | Downloaded. License NOT VERIFIED beyond the general notice. |
| SEC EDGAR (Company Facts, submissions, CIK lookup) | Revenue, filing dates, historical names | Reused from cache. |
| Fama-French factors | Factor returns | Through September 2026. Redistribution NOT VERIFIED. Do not commit. |
| Yahoo Finance | Survivor prices | Personal use. Not redistributed. |
| WRDS and CRSP | Possible delisting returns | WRDS prohibits loading CRSP data into AI tools. Keep CRSP data out of the repo and out of AI tools. Ask the library whether derived summaries may be shared. |

Attribution footer: EPA, SEC, Fama-French, and the Yahoo personal-use caveat, plus "not investment advice."

## 8. Phase 2d results (Type 4 rematch)

| Measure | Result |
| --- | --- |
| Backdating (original pool) | Issuer-years before first filing 579 (Type 1A) to 190 (Type 4). Before first 10-K 753 to 319. |
| Rule C issuers, original pool only | 561 issuers, 6,392 issuer-years (Type 1A: 541, 6,777) |
| Rule C issuers, expanded pool | 931 issuers, 9,882 issuer-years. 775 with 5 or more years. 563 with 10 or more consecutive. |
| Issuers per year (Rule C) | 651 in 2010, 584 in 2024. 13 to 16 industry groups with 10 or more. |
| Gained and lost vs Type 1A Rule C | Gained 397, lost 7 |
| Panel with revenue and positive on-site pounds | 6,716 issuer-years, 730 issuers, 445 with 8 or more years, 350 with 10 or more |
| Revenue availability | 7,216 of 9,882 issuer-years (73%) |
| On-site pounds per issuer-year | Median 32,578. Q3 308,808. Maximum 456 million. |
| Facilities per issuer-year | Median 4, Q3 9, maximum 224 |
| Plant ownership changes | 9,658 of 33,735 plants have 2 or more distinct submitted parents. 775 adjacent-year changes between two different linked CIKs. |
| Facility-count step changes | Type 4: 27 issuers with a rise, 64 with a fall. Type 1A: 4 and 2. |
| Enforcement (settlement entered) | 1,365 linked cases, 429 issuers, 159 with 3 or more, 80 with 5 or more |
| Enforcement penalty bands (settlement entered) | Zero 425, under $10k 186, $10k to $100k 441, $100k to $1M 255, over $1M 58 |
| Exited registrants | 89 CIKs, 87 linked in at least one year |

Caveats: these counts are before the upper date bound (E2), so exited and historical registrants are over-counted in later years. Some step changes may reflect parent string spelling changes, not real deals. Type 4 reflects the most recent submission for each year, not necessarily the first.

## 9. Known data problems register

| Problem | Effect | Plan |
| --- | --- | --- |
| No upper date bound on links | Exited registrants linked after exit, inflating counts and attributing a successor's plants | Add upper bound in Phase 2e and recount |
| Name reuse and spin-offs | Two CIKs for one name (Crane, Linde, Danaher, Marathon Oil, Kraft) | Mapping ledger, ambiguous plant-years held out |
| Subsidiary-named parents | Missed links (nVent, Dow Chemical versus Dow Inc) | Stated limit. Optional alias list for the largest names. |
| Parent string spelling changes | False steps in facility counts | Review the 91 step issuers |
| Blank parents | About 20% of forms cannot be linked | Report the share |
| Form A | No quantities | Excluded from numeric statistics |
| Skew and zeros | A few plants dominate | Log and rank, not sums |
| Self-reported releases | Reporting quality unknown | Stated limit |
| Pounds not toxicity weighted | A pound is not equal to harm | RSEI optional only, license NOT VERIFIED |
| Early-year values | Possible later revisions | Stated limit |
| Survivorship in returns | Current-listing prices only | Section 10 |
| Revenue gaps for exited firms | Few facts before XBRL | Report coverage. Filings-only check uses what exists. |
| Enforcement events small | Penalties are mostly small relative to company size | T4 descriptive |

## 10. Phases, gates, and schedule (target live around December 22)

Phase 2e (recount, about 1 to 2 days). Add the upper date bound, recount the panel and exited registrants, resolve multi-CIK names in the ledger, review the step issuers. Can be done locally from the Phase 2d CSVs. Gate: counts recomputed and ledger committed.

Phase 3 (lock). Decide the headline thesis and margin. Commit hypotheses_draft.md. Gate: committed before any return data is read.

Phase 4 (ingestion and scores). DuckDB schemas, security master with effective dates (ticker, exchange, CIK), loaders, panel build, financial score, M1 to M4. Gate: row counts reconcile, scores recompute by hand, no look-ahead test passes (lag rules), plant-year multiplicity test passes.

Phase 5 (analysis). Portfolios, regressions, robustness, T5. Gate: results reported exactly against the committed file, nulls included, with power statements.

Phase 6 (app, cards, memo, README). Gate: public link works, limitations and "not investment advice" on the first screen, fresh clone runs from the README with precomputed results and a manual step for any restricted data.

Delisting returns for exited registrants. Options: (a) a delisting-aware vendor, (b) CRSP through WRDS under the library's rules, no CRSP data shared with AI tools, (c) fundamentals-only survivorship (T5). Decision by December 1. If unresolved, (c).

Cut triggers:
- December 1: no delisting data approved, so T5 only for survivorship.
- December 8: ledger review incomplete, so restrict the panel to issuers with at least 10 linked years and no ambiguity.
- December 12: base backtest not done, so drop T4 and subperiods.
- If Codex credits are tight, use Sol for scaffolding and tests and keep prompts narrow.

Week plan: Week 1 (Nov 25 to Dec 1) Phase 2e and lock. Week 2 (Dec 2 to 8) Phase 4. Week 3 (Dec 9 to 15) Phase 5. Week 4 (Dec 16 to 22) Phase 6. Finals and the WRDS account over winter break may shift this.

## 11. Skills demonstrated

Entity resolution across regulatory and SEC data with an effective-dated security master, data-vintage auditing, point-in-time and lag control, survivorship handling, industry-neutral portfolio construction, factor regression with honest power statements, non-inferiority testing, event study design, and respecting data licenses.

## 12. Open questions (as of the plan date; resolved before the lock)

- Which thesis is the headline, and what non-inferiority margin (default minus 2 percent a year)?
- Does your library allow derived CRSP summaries to be shared with AI tools or published? Until answered, share nothing derived from CRSP.
- Finals dates and WRDS access over winter break?
- Can you upload the Phase 2d CSVs listed in the review so the Phase 2e recount can run here?

## 13. Change log from v0.3 and effect on output

| ID | Change | Evidence | Effect on output |
| --- | --- | --- | --- |
| E1 | Topic changed to industrial pollution (TRI), SBTi dropped as the backbone | SBTi coverage of energy, short history | Panel of about 600 to 700 issuers per year, 15 years, not 202 companies over 5 years |
| E2 | Links use Type 4 submitted parent, with first 10-K lower bound and a last 10-K upper bound to be added | Type 1A parents are fixed per plant | Fewer false pre-existence links. Company history includes acquisitions and divestitures. |
| E3 | Ambiguous plant-years held out and ledger review | Multi-CIK names | Slightly lower coverage, fewer wrong attributions |
| E4 | Primary measure is on-site releases per revenue, ranked within industry. Same-plant change is a second measure. | Skew, perimeter changes | Industry-neutral rankings. Improver tests become possible. |
| E5 | Investment thesis framing with a locked headline and non-inferiority test | Cause cannot be established | Results stated as historical simulation with the size of cost that can be ruled out |
| E6 | Failed set replaced by exited registrants and a filings-only check | SunPower and Nikola unusable | Survivorship check on up to 89 companies, with revenue gaps |
| E7 | Enforcement used as a flag and a descriptive event study | Penalties small, few large events | Diligence list includes case history. T4 cannot carry the headline. |
| E8 | Lag rule: RY t usable from December 1 of t+1, portfolios formed December 31 of t+1 | EPA posting dates | Returns window is January 2012 to September 2026. RY2025 not yet available. The first draft formed portfolios on November 30, before the availability date. Corrected November 26, 2026. |
| E9 | Energy transition work retired but preserved | Pivot | Earlier audit files stay in the repo. Energy may return as one industry slice. |

## Sources

EPA TRI Basic Plus catalog and file guides, EPA ECHO downloads, EPA parent company rule, SEC EDGAR, Kenneth French Data Library, WRDS terms and AI policy, EDGI deposit on Zenodo (November 2024 vintage). Audit files in docs/audit/ (Phases 1, 1b, 2a, 2b, 2c, 2d).

## 14. Updates after the Phase 3a build (November 26, 2026)

The data layer is built and tested (32 tests, deterministic rebuilds). Signals M2, M3, and M4 populate at all 15 December 31 formations from 2011 to 2025. Four design decisions were approved by the investigator and are recorded in hypotheses_draft.md Section 7: primary grouping is two-digit SIC with a minimum of 10 eligible issuers (division merge as a pre-registered robustness scenario), M3 uses the relaxed rule (3 or more plants reporting in each of the six window years, about 117 months of returns), the blank-parent fill is on in the primary build with every result also reported without it, and the baseline portfolio is the comparison set only. USD-only revenue is the M2 default.

Findings that change the plan text: the same-tercile share is 80 to 88 percent year to year (signals are persistent), within-group dispersion of log intensity is large (standard deviation about 2.6 to 3.8), the primary comparison set is 222 to 415 issuers (14 to 21 percent of eligible issuers fall outside used groups), and metal miners are outside the primary sorts. Open: headline thesis and margin, the delisting data route, financial score (build 3b), an unexplained dispersion outlier at the December 2022 formation.
