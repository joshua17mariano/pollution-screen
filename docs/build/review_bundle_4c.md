# Phase 4c locked analysis

The tables report the preregistered statistics and decision outputs. NULL marks an unavailable or inapplicable statistic. Every return estimate uses the frozen private cache. T5 uses filings only.

## Checkpoints

- Stage 1, A1 and lock provenance completed.

- Stage 2, Universe, coverage and T1 completed.

- Stage 3, Secondary tests and T5 NOT STARTED.

- Stage 4, Robustness NOT STARTED.

- Stage 5, Placebo NOT STARTED.

## A1 tag and hashes

- lock tag `prereg-lock-2026-11-27`.

- lock commit `bb2069c649179f6e3030970bbaaff0271aff4413`.

- lock sha256 `b8b4e7a7cb39861ff0a17b60f725132b8f21cb21c73c3eff5148107c258672a3`.

- amendment tag `prereg-A1-2026-11-27`.

- amendment commit `4cfed346f4c1994c2581529108e6301b96648128`.

- amendment sha256 `ccca12b68aef8b60e897b51202946ddcf75d621359e565f3e8cc703cfb35e148`.

The locked T1 conditions are lower 95 percent annual-alpha bound above -2.0% and interval exclusion of the -0.9% reference. A1 applies window-restricted R6 to the primary analysis. [A1 amendment](../preregistration/amendment_A1.yaml) · [Original lock](../../lock.yaml)

## Frozen configuration and factor provenance

- config sha256 `68f5688c1cb66abfe47522bc1f0a9a23130aeb02f43b5a77ff9ef19e509c07e5`.

- config file sha256 `c0464d68e8b727def62e0060c6c787df0e96ff333310a3f1a22117fc6b88f73e`.

- pollution database sha256 `ebe0d9aa03d8c4952b4aa2132ba19e76345c9e7c0d3c5c18a9249242a4d50c4e`.

- price inputs sha256 `e86731b06c7f66fe81594249a68545eacb77839edce753e2719d28f0e083ef28`.

- price cutoff exclusive `2026-11-01`.

- ff5 last modified `Tue, 27 Oct 2026 15:18:47 GMT`.

- ff5 sha256 `17d7a575e71d6764a70ddec3f8d887756c0eebf3a60f64d6ba95d2adde3fed26`.

- momentum last modified `Tue, 27 Oct 2026 15:18:48 GMT`.

- momentum sha256 `27ed60e5b2caa9ea334a261cddfa864a9926f6bf45e9677c95dfd835c5abb315`.

- Result-affecting source SHA-256 `fa1950423b62c89480d459f8b05bcfd96c274f16e71a251c73af8f4a5b2b62b0`.

Both factor vintages are stamped on every CSV row. The common return calendar excludes the capture month. The ten unresolved Yahoo symbols and uncached robustness-only candidates are unpriced. Issuer identity over time and historical enforcement snapshot availability are NOT VERIFIED.

## Stage 2. Universe, coverage and T1

### Universe and coverage by formation

| formation | comparison_set | ticker_holders | held_out_by_r6 | unpriced_no_ticker_or_history | U_priced_at_formation | U_included | U_formation_price_drops | U_series_end_exits | U_gap_exits | S_priced_at_formation | S_included | S_formation_price_drops | S_series_end_exits | S_gap_exits | months |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2011-12-31 | 222 | 162 | 0 | 60 | 158 | 158 | 64 | 0 | 0 | 117 | 117 | 33 | 0 | 0 | 12 |
| 2012-12-31 | 313 | 221 | 0 | 92 | 214 | 214 | 99 | 0 | 0 | 161 | 161 | 52 | 0 | 0 | 12 |
| 2013-12-31 | 318 | 230 | 0 | 88 | 225 | 225 | 93 | 0 | 0 | 164 | 164 | 52 | 0 | 0 | 12 |
| 2014-12-31 | 342 | 256 | 0 | 86 | 250 | 250 | 92 | 0 | 0 | 178 | 178 | 49 | 0 | 0 | 12 |
| 2015-12-31 | 332 | 249 | 1 | 83 | 242 | 242 | 90 | 0 | 0 | 174 | 174 | 50 | 0 | 0 | 12 |
| 2016-12-31 | 340 | 267 | 2 | 73 | 258 | 258 | 82 | 0 | 0 | 178 | 178 | 50 | 0 | 0 | 12 |
| 2017-12-31 | 323 | 265 | 3 | 58 | 255 | 255 | 68 | 0 | 0 | 178 | 178 | 39 | 0 | 0 | 12 |
| 2018-12-31 | 327 | 275 | 5 | 52 | 264 | 264 | 63 | 0 | 0 | 180 | 180 | 39 | 0 | 0 | 12 |
| 2019-12-31 | 415 | 356 | 10 | 59 | 339 | 339 | 76 | 0 | 0 | 229 | 229 | 52 | 0 | 0 | 12 |
| 2020-12-31 | 415 | 362 | 14 | 53 | 342 | 342 | 73 | 0 | 0 | 233 | 233 | 50 | 0 | 0 | 12 |
| 2021-12-31 | 404 | 360 | 14 | 44 | 341 | 341 | 63 | 0 | 0 | 233 | 233 | 40 | 0 | 0 | 12 |
| 2022-12-31 | 407 | 365 | 15 | 42 | 344 | 344 | 63 | 0 | 0 | 232 | 232 | 41 | 0 | 0 | 12 |
| 2023-12-31 | 392 | 366 | 15 | 26 | 345 | 345 | 47 | 0 | 0 | 232 | 232 | 30 | 0 | 0 | 12 |
| 2024-12-31 | 386 | 366 | 16 | 20 | 344 | 344 | 42 | 0 | 0 | 233 | 233 | 26 | 0 | 0 | 12 |
| 2025-12-31 | 382 | 366 | 16 | 16 | 346 | 346 | 36 | 0 | 0 | 231 | 231 | 24 | 0 | 0 | 9 |

CSV SHA-256 `45540eea900707ab90f7f1b13874617f1144907270d6d481a86f15e8bf131336`. [Full universe coverage CSV](../../outputs/analysis_4c/universe_coverage.csv)

### T1 headline and S and U

| scenario | series | months | first_month | last_month | annual_alpha_pct | ci_lower_pct | ci_upper_pct | tracking_error_annual_pct | max_drawdown_difference_pct_points | beta_Mkt-RF | beta_SMB | beta_HML | beta_RMW | beta_CMA | minimum_detectable_annual_pct | alpha_p_value | holm_p_value | passes_locked_margin | excludes_locked_reference | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| primary | T1 | 177 | 2012-01-01 | 2026-09-01 | 0.348775 | -0.319633 | 1.01718 | 1.78531 | -2.08632 | -0.0285002 | -0.0305254 | -0.0431157 | 0.0200189 | -0.00948525 | 1.15729 | 0.306446 | NULL | True | True | estimated |
| primary | S | 177 | 2012-01-01 | 2026-09-01 | 1.67022 | -1.12426 | 4.4647 | 1.78531 | -2.08632 | 0.947319 | 0.454836 | 0.149675 | 0.100229 | 0.155182 | 3.98696 | 0.241422 | NULL | True | False | estimated |
| primary | U | 177 | 2012-01-01 | 2026-09-01 | 1.32144 | -1.45374 | 4.09663 | 0 | 0 | 0.975819 | 0.485362 | 0.19279 | 0.0802104 | 0.164668 | 3.77841 | 0.350683 | NULL | True | False | estimated |

CSV SHA-256 `8626e9ea290bb2cb13a853ea5564d42290fbd6c2b7a2f753eda5fce5ca1dec50`. [Full headline CSV](../../outputs/analysis_4c/headline.csv)

### Market input counts

| first_month | flagged_symbols | last_month | months | returned_symbols | unpriced_symbols |
| --- | --- | --- | --- | --- | --- |
| 2012-01-01 | 21 | 2026-09-01 | 177 | 537 | 21 |

CSV SHA-256 `8dec878bf6d4679469cef877d03de8f43c1d1221e4c47b8294c254d7bc073ffe`. [Full market inputs CSV](../../outputs/analysis_4c/market_inputs.csv)

## Power statements

The smallest detectable annual active return is reported beside every estimated regression. It uses residual volatility, sample length, two-sided 5 percent size and 80 percent power. T4 event-window means are descriptive. T5 is filings-only. Placebo summaries describe the 1,000 shuffled estimates in each fill setting.

## Tests

Ran 80 tests in 8.313s. All tests passed. The reproducibility fixture re-rendered headline summary bytes from cached invented portfolios.

## Run note

Run started 2026-11-27T02:30:32.986996-08:00 Pacific time. Elapsed through the last checkpoint 14.2 seconds. Credit usage is NOT VERIFIED. The market loaders used the cache-only mode. No Yahoo, French Data Library or SEC requests were made by this analysis. WRDS and CRSP were not accessed. Delisting-aware analysis is NOT STARTED.

T4 counts distinct issuer and settlement-entered date pairs in the common calendar with prior December comparison membership. If several linked cases share a date, each threshold includes the event when any available assessed component sum reaches it. Offset mean excess returns use available event-month observations.
