# Phase 4a review bundle

All market inputs and all reported returns, betas and alpha estimates in this bundle are invented. The security counts use only cached non-market identifiers and comparison sets.

## P0. Pre-registration tag

Local tag `prereg-lock-2026-11-27` points to `bb2069c649179f6e3030970bbaaff0271aff4413`. Its commit is an ancestor of the build. The working lock, tag and manifest agree on SHA-256 `b8b4e7a7cb39861ff0a17b60f725132b8f21cb21c73c3eff5148107c258672a3`. The lock parses as locked. [Lock](../../lock.yaml) · [Manifest](../../lock_manifest.json)

## P1. Lock guard fixtures

### Guard outcomes

The original checkout contains legacy audit market caches. The synthetic runs used an isolated worktree. Only the paths were checked.

| Fixture | Outcome |
| --- | --- |
| Tagged lock on an ancestor | Accepted |
| Missing tag | Rejected before loading |
| Working lock modified after the tag | Rejected by SHA-256 |
| Tag on a different ancestry | Rejected |
| Legacy or new market cache marker present in synthetic mode | Rejected before generation |
| Real entry with missing lock tag | Rejected before database or loader access |

## P2. Security master and survivorship gap

### Cached comparison-set coverage

Cells give comparison set / with current ticker / without current ticker. Current symbols come from the November 24, 2026 frozen SEC and exchange evidence. Ticker history and vendor availability are NOT VERIFIED. [Full counts](../../outputs/p2_survivorship_gap.csv)

| Formation | Primary fill on | Primary fill off | Division fill on | Division fill off |
| --- | --- | --- | --- | --- |
| 2011-12-31 | 222/162/60 | 222/162/60 | 262/185/77 | 262/185/77 |
| 2012-12-31 | 313/221/92 | 313/221/92 | 380/262/118 | 380/262/118 |
| 2013-12-31 | 318/230/88 | 318/230/88 | 385/272/113 | 385/272/113 |
| 2014-12-31 | 342/256/86 | 342/256/86 | 390/284/106 | 390/284/106 |
| 2015-12-31 | 332/249/83 | 332/249/83 | 385/283/102 | 385/283/102 |
| 2016-12-31 | 340/267/73 | 340/267/73 | 385/295/90 | 385/295/90 |
| 2017-12-31 | 323/265/58 | 323/265/58 | 375/301/74 | 375/301/74 |
| 2018-12-31 | 327/275/52 | 327/275/52 | 365/300/65 | 365/300/65 |
| 2019-12-31 | 415/356/59 | 415/356/59 | 458/388/70 | 458/388/70 |
| 2020-12-31 | 415/362/53 | 415/362/53 | 459/396/63 | 459/396/63 |
| 2021-12-31 | 404/360/44 | 404/360/44 | 445/393/52 | 445/393/52 |
| 2022-12-31 | 407/365/42 | 380/339/41 | 449/400/49 | 418/371/47 |
| 2023-12-31 | 392/366/26 | 359/333/26 | 443/410/33 | 406/374/32 |
| 2024-12-31 | 386/366/20 | 379/359/20 | 438/412/26 | 431/405/26 |
| 2025-12-31 | 382/366/16 | 352/337/15 | 434/414/20 | 401/382/19 |

The local master contains 4,907 pool CIKs and 9,984 source-coded ticker candidate rows. 830 pool CIKs have no current ticker. The cached collision flag appears on 2 CIKs in the master. The filing-year bounds fixture flagged implausibly early and late series and marked missing filing metadata NOT VERIFIED.

## P3. Price loader fixtures

The guarded loader was tested against three invented requested symbols. Two returned adjusted-close histories, one was missing and one returned series was flagged for possible reuse and held out. One invented issuer series was usable. A second read used the SHA-256 cache manifests and made zero fixture fetches. The pinned provider client is yfinance 1.8.0. Live Yahoo response coverage and historical identity are NOT VERIFIED.

## P4. Factor loader fixtures

Invented ZIPs exercised the monthly headers, percent-to-decimal conversion, annual-section exclusion and exchange-month alignment. The fixture retained two common months ending February 2021. It stored the fixture Last-Modified value and SHA-256 for each file and replayed both without fetches. Live French Data Library availability and current vintage are NOT VERIFIED.

## P5. Portfolio construction on synthetic data

### Started membership by annual formation

Synthetic T1 uses 15 formations and 177 holding months through September 2026. These sample counts use continuous invented quotes. The separate attrition fixture removes one quote at formation and another midyear. See P7.

| Formation | U fill on | S fill on | U fill off | S fill off |
| --- | --- | --- | --- | --- |
| 2011-12-31 | 36 | 24 | 36 | 24 |
| 2012-12-31 | 36 | 24 | 36 | 24 |
| 2013-12-31 | 36 | 24 | 36 | 24 |
| 2014-12-31 | 36 | 24 | 36 | 24 |
| 2015-12-31 | 36 | 24 | 36 | 24 |
| 2016-12-31 | 36 | 24 | 36 | 24 |
| 2017-12-31 | 36 | 24 | 36 | 24 |
| 2018-12-31 | 36 | 24 | 36 | 24 |
| 2019-12-31 | 36 | 24 | 36 | 24 |
| 2020-12-31 | 36 | 24 | 36 | 24 |
| 2021-12-31 | 36 | 24 | 36 | 24 |
| 2022-12-31 | 36 | 24 | 33 | 18 |
| 2023-12-31 | 36 | 24 | 33 | 18 |
| 2024-12-31 | 36 | 24 | 33 | 18 |
| 2025-12-31 | 36 | 24 | 33 | 18 |

T1 membership is fixed before testing for formation quotes. U and S then start equal-weight and drift through the holding year. An issuer exits on the first missing monthly return and cannot re-enter that holding year. Each remaining weight is renormalized. T2 and T3 use within-used-group terciles. T4 uses the settlement-entered indicator.

## P6. Engine output on synthetic data

### Primary FF5 regressions with fill

Annual alpha is 12 times monthly alpha. Inference uses six Newey-West calendar-month lags and normal 95 percent intervals. The detectable return uses residual volatility and 80 percent power. T3 is the dirty-minus-clean tercile contrast. T3_T1_reverse gives U minus S. T5 remains a descriptive filings-only output.

| Series | Months | Annual alpha % | 95% CI % | Detectable % | Tracking error % | Drawdown difference pp | Market / SMB / HML / RMW / CMA betas | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U | 177 | 2.167 | [2.132, 2.201] | 0.042 | 0.000 | 0.000 | 0.651 / 0.200 / -0.100 / 0.150 / -0.080 | n/a |
| S | 177 | 1.234 | [1.197, 1.271] | 0.052 | 0.040 | 0.702 | 0.651 / 0.200 / -0.100 / 0.150 / -0.079 | n/a |
| clean | 177 | -0.070 | [-0.123, -0.016] | 0.079 | 0.086 | 1.595 | 0.650 / 0.199 / -0.100 / 0.149 / -0.080 | n/a |
| dirty | 177 | 4.010 | [3.948, 4.072] | 0.071 | 0.079 | -1.396 | 0.652 / 0.201 / -0.100 / 0.150 / -0.081 | n/a |
| improver | 177 | 2.174 | [2.051, 2.296] | 0.103 | 0.138 | -0.238 | 0.650 / 0.198 / -0.098 / 0.149 / -0.081 | n/a |
| worsener | 177 | 2.179 | [2.044, 2.315] | 0.109 | 0.149 | -0.217 | 0.649 / 0.198 / -0.098 / 0.148 / -0.081 | n/a |
| enforcement | 177 | 2.157 | [2.098, 2.215] | 0.083 | 0.098 | -0.017 | 0.651 / 0.200 / -0.101 / 0.148 / -0.079 | n/a |
| no_enforcement | 177 | 2.170 | [2.131, 2.209] | 0.049 | 0.033 | 0.006 | 0.651 / 0.200 / -0.100 / 0.150 / -0.080 | n/a |
| T1 | 177 | -0.933 | [-0.956, -0.910] | 0.029 | 0.040 | 0.702 | -0.000 / -0.000 / -0.000 / -0.000 / 0.001 | n/a |
| T2 | 177 | -0.006 | [-0.073, 0.062] | 0.094 | 0.129 | -0.022 | 0.002 / -0.000 / -0.000 / 0.001 / -0.000 | 1.00000 |
| T3 | 177 | 4.079 | [4.001, 4.157] | 0.105 | 0.144 | -2.991 | 0.002 / 0.001 / -0.000 / 0.001 / -0.001 | 0.00000 |
| T3_T1_reverse | 177 | 0.933 | [0.910, 0.956] | 0.029 | 0.040 | -0.702 | 0.000 / 0.000 / 0.000 / 0.000 / -0.001 | n/a |
| T4 | 177 | -0.013 | [-0.080, 0.053] | 0.095 | 0.130 | -0.022 | 0.000 / 0.000 / -0.001 / -0.002 / 0.001 | 1.00000 |

### Headline robustness and no-fill pairs

The locked margin is -2.0% and the reference is -0.9%. Comparison sets built from the offline data layer were also checked for all 30 scenario strata without opening market inputs.

| Scenario | Model | Months | Annual alpha % | 95% CI % | Detectable % | Pass margin | Excludes reference |
| --- | --- | --- | --- | --- | --- | --- | --- |
| primary | FF5 | 177 | -0.933 | [-0.956, -0.910] | 0.029 | Yes | Yes |
| primary_no_fill | FF5 | 177 | -1.008 | [-1.068, -0.949] | 0.042 | Yes | Yes |
| quintiles | FF5 | 177 | -0.365 | [-0.376, -0.354] | 0.017 | Yes | Yes |
| quintiles_no_fill | FF5 | 177 | -0.375 | [-0.392, -0.359] | 0.019 | Yes | Yes |
| total_releases_m5 | FF5 | 177 | -0.933 | [-0.956, -0.910] | 0.029 | Yes | Yes |
| total_releases_m5_no_fill | FF5 | 177 | -1.008 | [-1.068, -0.949] | 0.042 | Yes | Yes |
| link_rule_b | FF5 | 177 | -0.826 | [-0.855, -0.798] | 0.030 | Yes | Yes |
| link_rule_b_no_fill | FF5 | 177 | -0.838 | [-0.865, -0.810] | 0.030 | Yes | Yes |
| strict_m3 | FF5 | 177 | -0.933 | [-0.956, -0.910] | 0.029 | Yes | Yes |
| strict_m3_no_fill | FF5 | 177 | -1.008 | [-1.068, -0.949] | 0.042 | Yes | Yes |
| division_merge | FF5 | 177 | -0.933 | [-0.956, -0.910] | 0.029 | Yes | Yes |
| division_merge_no_fill | FF5 | 177 | -0.934 | [-0.961, -0.907] | 0.032 | Yes | Yes |
| one_pound_floor | FF5 | 177 | -1.124 | [-1.152, -1.097] | 0.037 | Yes | Yes |
| one_pound_floor_no_fill | FF5 | 177 | -1.155 | [-1.199, -1.112] | 0.042 | Yes | Yes |
| exclude_gram_records | FF5 | 177 | -0.746 | [-0.768, -0.725] | 0.028 | Yes | Yes |
| exclude_gram_records_no_fill | FF5 | 177 | -0.860 | [-0.940, -0.780] | 0.052 | Yes | No |
| enforcement_lag_90 | FF5 | 177 | -0.933 | [-0.956, -0.910] | 0.029 | Yes | Yes |
| enforcement_lag_90_no_fill | FF5 | 177 | -1.008 | [-1.068, -0.949] | 0.042 | Yes | Yes |
| 2012_to_2018 | FF5 | 84 | -0.942 | [-0.977, -0.907] | 0.039 | Yes | Yes |
| 2012_to_2018_no_fill | FF5 | 84 | -0.942 | [-0.977, -0.907] | 0.039 | Yes | Yes |
| 2019_to_2026 | FF5 | 93 | -0.927 | [-0.963, -0.891] | 0.044 | Yes | No |
| 2019_to_2026_no_fill | FF5 | 93 | -1.080 | [-1.175, -0.984] | 0.068 | Yes | Yes |
| survivorship_from_2017 | FF5 | 105 | -0.921 | [-0.952, -0.890] | 0.041 | Yes | No |
| survivorship_from_2017_no_fill | FF5 | 105 | -1.055 | [-1.145, -0.964] | 0.063 | Yes | Yes |
| at_least_3_plants | FF5 | 177 | -1.213 | [-1.254, -1.173] | 0.044 | Yes | Yes |
| at_least_3_plants_no_fill | FF5 | 177 | -1.251 | [-1.315, -1.188] | 0.052 | Yes | Yes |
| form_a_at_most_25_pct | FF5 | 177 | -1.218 | [-1.252, -1.185] | 0.041 | Yes | Yes |
| form_a_at_most_25_pct_no_fill | FF5 | 177 | -1.254 | [-1.296, -1.211] | 0.044 | Yes | Yes |
| momentum_control | FF5+Mom | 177 | -0.933 | [-0.956, -0.910] | 0.030 | Yes | Yes |
| momentum_control_no_fill | FF5+Mom | 177 | -1.008 | [-1.067, -0.949] | 0.042 | Yes | Yes |

### Within-group placebo draws

Each draw permutes intensity within annual used groups, reconstructs S, and fits S minus the corresponding unchanged U.

| Fill | Draws estimated | Mean annual alpha % | SD % | Median % | Central 95% |
| --- | --- | --- | --- | --- | --- |
| Yes | 1000 | -0.0019 | 0.0557 | -0.0033 | [-0.109, 0.108] |
| No | 1000 | -0.0009 | 0.0621 | -0.0011 | [-0.120, 0.122] |

### Descriptive T4 settlement-entered event window

The display uses event-month offsets around invented settlement-entered dates.

| Fill | Relative month | Invented event-month observations | Mean excess return % |
| --- | --- | --- | --- |
| Yes | -3 | 135 | 0.682 |
| Yes | -2 | 135 | 0.613 |
| Yes | -1 | 135 | 0.146 |
| Yes | 0 | 135 | -0.042 |
| Yes | 1 | 135 | 1.172 |
| Yes | 2 | 135 | 0.086 |
| Yes | 3 | 135 | -0.059 |
| No | -3 | 135 | 0.682 |
| No | -2 | 135 | 0.613 |
| No | -1 | 135 | 0.146 |
| No | 0 | 135 | -0.042 |
| No | 1 | 135 | 1.172 |
| No | 2 | 135 | 0.086 |
| No | 3 | 135 | -0.059 |

M5 uses reported on-site releases plus off-site disposal. Adjustment for national double counting is NOT VERIFIED. Historical case-entry timing is NOT VERIFIED. T5's offline filings-only source is the existing [Phase 3c exit coverage](../../outputs/b6_exit_coverage.csv).

## P7. Synthetic validation table

### Acceptance checks

Invented factors use seed 420401, initial prices 420402, issuer-month noise 420403 and placebos 20261127. Alpha recovery tolerance is 0.12 percentage points. Placebo mean tolerance is 0.08 percentage points. The shifted signal requires at least 0.50 percentage points of change and a nonoverlapping interval.

| Check | Planted % | Observed % | 95% CI % | Tolerance or minimum pp | Locked margin result | Validation |
| --- | --- | --- | --- | --- | --- | --- |
| planted T1 screen cost | -0.900 | -0.933 | n/a | 0.120 | n/a | Passed |
| planted dirty minus clean | 4.000 | 4.079 | n/a | 0.120 | n/a | Passed |
| locked margin at planted 0% | 0.000 | -0.004 | [-0.026, 0.018] | 0.120 | Yes | Passed |
| locked margin at planted -1% | -1.000 | -1.036 | [-1.059, -1.013] | 0.120 | Yes | Passed |
| locked margin at planted -3% | -3.000 | -3.071 | [-3.096, -3.046] | 0.120 | No | Passed |
| placebo centered at zero | 0.000 | -0.002 | n/a | 0.080 | n/a | Passed |
| one-year forward signal changes T1 | n/a | -0.178 | [-0.199, -0.157] | 0.500 | n/a | Passed |
| formation drop and permanent holding-year exit in S and U | n/a | n/a | n/a | n/a | n/a | Passed |

The one-year forward shift moved T1 by 0.755 percentage points. S and U each dropped 1 unpriced name at formation and each recorded 1 permanent holding-year exit. The later quote did not restore that name.

## P8. Tests and replay

### make test

```text
Ran 62 tests in 5.855s
OK (skipped=16)
```

### Cached build and invented rebuilds

```text
Ran 62 tests in 5.966s
OK
```

Two independent CLI runs produced byte-identical synthetic CSVs. The non-market security gap export was independently rebuilt and matched byte for byte. Each synthetic output carries its mode in every row.

## Run note

Phase 4a ran on November 27, 2026, Pacific time. Elapsed time was approximately 16 minutes. Credit usage is NOT VERIFIED because the workspace exposes no credit meter. The run used the frozen non-market cache and invented market fixtures. It made zero SEC, market-price or factor requests.

Live loader execution, any real-data backtest and the approval-dependent delisting-aware analysis are NOT STARTED. The synthetic run has no invented exit-filings fixture. T5 coverage remains available from the existing filings-only aggregate. Real vendor behavior is NOT VERIFIED.
