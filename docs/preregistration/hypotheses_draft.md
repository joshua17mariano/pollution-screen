# Hypotheses and test definitions (pre-lock draft)

**Status:** historical planning document, written before any return data were loaded. The locked design is lock.yaml, with amendment A1; where this document differs from lock.yaml, lock.yaml governs. Locked on November 27, 2026 (headline T1, tolerance minus 2.0 percent a year, reference minus 0.9 percent).

Draft November 25, 2026. Formation date corrected November 26, 2026 (December 31 of year t+1, not November 30, which preceded the December 1 availability date). This file is committed to git before any return data is read. It is a draft until the headline thesis and the margin in Section 2 are filled in. After locking, changes are dated amendments with a reason. No returns, prices, or performance statistics were used to write this file. Updated November 26, 2026 with four design decisions approved by the investigator (Section 7).

## 1. Common definitions

- **Universe at formation:** issuers with a valid link (Rule C′: on or after the calendar year of the earliest original 10-K and on or before the calendar year of the latest original 10-K), no unresolved ambiguity, annual revenue for the matching fiscal year, and positive numeric on-site pounds in the reporting year.
- **Industry group (primary):** two-digit SIC of the issuer. A group is used in neutral sorts if it has at least 10 eligible issuers at formation. Issuers in other groups are outside the comparison set (excluded from both the screened and the baseline portfolios) and are reported separately. **Scenario B (pre-registered robustness):** a two-digit group with fewer than 10 eligible issuers is merged with other small groups in the same SIC division, and the merged group is used only if it has at least 10 issuers. Mining (SIC 10 to 14) then forms one group.
- **Signals:** M2 (on-site pounds divided by revenue, log; USD revenue only), M3 (same-plant change), M4 (enforcement cases in the prior 3 years), as defined in the plan.
- **M3 rule (primary, relaxed):** at least 3 plants that report in every one of RY t-5 through t and are linked to the same CIK in each of those years. First formation: December 31, 2016 (RY2015), so returns run January 2017 through September 2026 (about 117 months). The strict rule (plants reporting in at least 10 years) is a robustness scenario and starts at the December 2020 formation (about 69 months).
- **Blank-parent fill (primary):** for RY2021 and later, when the Type 4 submitted parent is blank or missing, the Type 1A reported parent is used and flagged. Every result is also reported without the fill. The fill touches 55 to 63 percent of comparison-set issuers in the 2022, 2023, and 2025 formations and 19 percent in 2024 (build report).
- **Comparison set:** at each formation, eligible issuers in used groups. The screened portfolio is a subset of the comparison set.
- **Formation and availability:** reporting year t is usable from December 1 of year t+1. Portfolios are formed at the close of December 31 of year t+1 (after the December 1 availability date) and held from January through December of year t+2, equal weighted, rebalanced annually. First formation: December 31, 2011 (RY2010). Last formation: December 31, 2025 (RY2024), held January through September 2026.
- **Returns:** monthly adjusted total returns for names with price history. Fama-French 5 factors (Mkt-RF, SMB, HML, RMW, CMA) and RF through the last month common to all inputs. Momentum added as a robustness control.
- **Standard errors:** Newey-West, 6 lags.
- **Terciles:** within each industry group, issuers are ranked on the signal. Lowest third is "clean", highest third is "dirty". Groups with 10 or 11 eligible issuers use halves instead. Quintiles are a robustness check.
- **Power statement:** before any alpha estimate is read, compute the smallest alpha or active return each test could detect at 80 percent power from its residual volatility and sample length. Report it beside every result.

## 2. Primary thesis (to be locked)

Fill in one before any returns are computed:

- [x] T1 headline (locked November 27, 2026)
- [ ] T2 headline (secondary)
- [ ] T3 headline (secondary, same regression as T1)
- [ ] T4 headline (secondary)

Non-inferiority margin for T1 (annual active alpha): minus 2.0 percent. The margin cannot be changed after estimates are seen. Locked value: minus 2.0 percent, with a reference line at minus 0.9 percent (the cost implied by the Hsu, Li, and Tsou 2023 premium of 4.42 percent under a linear rank assumption; investigator arithmetic). The result also reports whether the interval excludes the reference line.

Date locked: November 27, 2026 (must be committed and tagged before any return data is read; see lock.yaml)

Survivorship: primary is all formations from December 31, 2011 with survivors only and the limit stated. Sensitivity: formations from December 31, 2017. A delisting-aware analysis is an additional pre-registered analysis only if the Berkeley Library approves.

## 3. Thesis definitions

**T1. Screening costs little.**
- Portfolio S: the comparison set minus the "dirty" third (or half, for groups of 10 or 11) of each used group on M2.
- Portfolio U: the comparison set (all eligible issuers in used groups). Issuers outside used groups are in neither portfolio.
- Active return: S minus U each month.
- Test: regress the active return on the five factors. Report alpha, its 95 percent confidence interval, tracking error, beta differences, and maximum drawdown difference.
- Pass condition for the headline: the lower bound of the alpha confidence interval is above the margin.
- Reported as the largest annual cost that can be ruled out.
- Reading the margin: with equal-sized groups and equal weights, S minus U equals one third of the difference between the retained names and the dirty third. A margin of minus 2 percent on the active return therefore tolerates the dirty third beating the retained names by about 6 percent a year.

**T2. Improvers outperform.**
- Signal: M3 (relaxed rule above), requiring at least 3 plants reporting in each of the six window years and linked to the company throughout.
- Long: the third with the largest decline in on-site pounds within industry. Short: the third with the smallest decline or the largest increase.
- Test: FF5 alpha of the long-short portfolio, and of long-only minus U.

**T3. Dirty premium.**
- Long: "dirty" third on M2. Short: "clean" third. FF5 alpha of the long-short. This is the opposite side of the T1 screen, run as one regression for consistency.

**T4. Enforcement.**
- (a) Event study. Event: the settlement entered date of a formal case attributed
