# Hypotheses and test definitions (draft, not yet locked)

Draft November 25, 2026. This file is committed to git before any return data is read. It is a draft until the headline thesis and the margin in Section 2 are filled in. After locking, changes are dated amendments with a reason. No returns, prices, or performance statistics were used to write this file.

## 1. Common definitions

- **Universe at formation:** issuers with a valid link (Rule C′: on or after the calendar year of the earliest original 10-K and on or before the calendar year of the latest original 10-K), no unresolved ambiguity, annual revenue for the matching fiscal year, and positive numeric on-site pounds in the reporting year.
- **Industry group:** two-digit SIC of the issuer. A group is used in neutral sorts if it has at least 10 eligible issuers at formation. Other groups are excluded from neutral sorts and reported separately.
- **Signals:** M2 (on-site pounds divided by revenue, log), M3 (same-plant change, at least 3 qualifying plants), M4 (enforcement cases in the prior 3 years), as defined in the plan.
- **Formation and availability:** reporting year t is usable from December 1 of year t+1. Portfolios are formed at the close of November 30 of year t+1 and held for 12 months, equal weighted, rebalanced annually. First formation: November 30, 2011 (RY2010). Last formation: November 30, 2025 (RY2024), held through September 2026.
- **Returns:** monthly adjusted total returns for names with price history. Fama-French 5 factors (Mkt-RF, SMB, HML, RMW, CMA) and RF through the last month common to all inputs. Momentum added as a robustness control.
- **Standard errors:** Newey-West, 6 lags.
- **Terciles:** within each industry group, issuers are ranked on the signal. Lowest third is "clean", highest third is "dirty". Groups with fewer than 12 eligible issuers use halves instead. Quintiles are a robustness check.
- **Power statement:** before any alpha estimate is read, compute the smallest alpha or active return each test could detect at 80 percent power from its residual volatility and sample length. Report it beside every result.

## 2. Primary thesis (to be locked)

Fill in one before any returns are computed:

- [ ] T1 headline
- [ ] T2 headline
- [ ] T3 headline
- [ ] T4 headline

Non-inferiority margin for T1 (annual active alpha): default minus 2.0 percent. The margin cannot be changed after estimates are seen. Locked value: ________

Date locked: ________ (must be before any return data is read)

## 3. Thesis definitions

**T1. Screening costs little.**
- Portfolio S: all eligible issuers except the "dirty" third of each industry on M2.
- Portfolio U: all eligible issuers.
- Active return: S minus U each month.
- Test: regress the active return on the five factors. Report alpha, its 95 percent confidence interval, tracking error, beta differences, and maximum drawdown difference.
- Pass condition for the headline: the lower bound of the alpha confidence interval is above the margin.
- Reported as the largest annual cost that can be ruled out.

**T2. Improvers outperform.**
- Signal: M3, requiring at least 3 plants reporting in at least 10 years and linked to the company throughout.
- Long: the third with the largest decline in on-site pounds within industry. Short: the third with the smallest decline or the largest increase.
- Test: FF5 alpha of the long-short portfolio, and of long-only minus U.

**T3. Dirty premium.**
- Long: "dirty" third on M2. Short: "clean" third. FF5 alpha of the long-short. This is the opposite side of the T1 screen, run as one regression for consistency.

**T4. Enforcement.**
- (a) Event study. Event: the settlement entered date of a formal case attributed to the issuer. Subsets: assessed component sum of at least $100,000, and of at least $1,000,000. Cumulative abnormal return over trading days minus 1 to plus 5, using a market model estimated over the prior 250 trading days. Requires daily returns. Reported as descriptive because there are about 313 and 58 events respectively across 15 years.
- (b) Portfolio. Issuers with at least one attributed case in the prior 3 years versus none, within industry. FF5 alpha of the difference.

**T5. Survivorship and financial health (descriptive, always runs).**
- Sample: exited registrants (latest 10-K before 2024, including those with an Item 1.03 8-K) linked to TRI plants within their valid window, plus surviving peers in the same industry.
- Compare the financial score and M2 in the last full year with data before exit against the surviving peers' distribution. Report ranks and percentiles. No significance test is claimed.
- Revenue facts for exits before XBRL are missing. Coverage is reported.

## 4. Robustness (all reported, none used to pick the headline)

- Total releases (M5) instead of on-site pounds.
- Link rule B (first filing of any form) instead of C′.
- Exclude plant-years with multi-CIK matches versus allocating them.
- Subperiods: 2011 to 2018 and 2019 to 2026.
- Placebo: shuffle M2 within industry 1,000 times and report the placebo distribution of alpha.
- Exclude companies with fewer than 3 plants.
- Exclude issuers with more than 25 percent of forms as Form A.

## 5. Reporting rules

- Report every test listed here, including nulls.
- Count the number of tests. Secondary tests are labeled secondary, and a Holm adjustment is shown beside their p-values.
- Language: "historical simulation" and "association." No causal claims.
- Include: the universe size by year, the number of excluded ambiguous plant-years, coverage of revenue, and the share of forms unlinked (blank, unmatched, date-removed).
- Include: not investment advice, results use survivor prices unless a delisting-aware source was approved, and releases are self-reported pounds without toxicity weighting.

## 6. Pre-lock checklist

- [ ] Upper date bound added and the panel recounted (Phase 2e).
- [ ] Multi-CIK names resolved in the mapping ledger.
- [ ] Headline and margin filled in above.
- [ ] Delisting data decision made (or T5 only for survivorship).
- [ ] This file committed before any return data is read.
