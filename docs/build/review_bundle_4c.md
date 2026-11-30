# Phase 4c locked analysis

The tables report the preregistered statistics and decision outputs. NULL marks an unavailable or inapplicable statistic. Every return estimate uses the frozen private cache. T5 uses filings only.

## Checkpoints

- Stage 1, A1 and lock provenance completed.

- Stage 2, Universe, coverage and T1 completed.

- Stage 3, Secondary tests and T5 completed.

- Stage 4, Robustness completed.

- Stage 5, Placebo completed.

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

## Stage 3. Secondary tests and T5

### Secondary regression tests

| scenario | series | months | first_month | last_month | annual_alpha_pct | ci_lower_pct | ci_upper_pct | tracking_error_annual_pct | max_drawdown_difference_pct_points | beta_Mkt-RF | beta_SMB | beta_HML | beta_RMW | beta_CMA | minimum_detectable_annual_pct | alpha_p_value | holm_p_value | passes_locked_margin | excludes_locked_reference | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| primary | T2 | 117 | 2017-01-01 | 2026-09-01 | -1.39527 | -4.41916 | 1.62862 | 6.6838 | 1.70492 | 0.0616851 | -0.00100894 | 0.0199468 | -0.0880955 | 0.010144 | 6.01812 | 0.365805 | 0.731611 | NULL | NULL | estimated |
| primary | T3 | 177 | 2012-01-01 | 2026-09-01 | -2.01005 | -4.62885 | 0.608743 | 6.67531 | 6.78062 | 0.120153 | 0.0632748 | 0.166286 | -0.136442 | 0.0175873 | 4.35696 | 0.132487 | 0.39746 | NULL | NULL | estimated |
| primary | T3_T1_reverse | 177 | 2012-01-01 | 2026-09-01 | -0.348775 | -1.01718 | 0.319633 | 1.78531 | 2.08632 | 0.0285002 | 0.0305254 | 0.0431157 | -0.0200189 | 0.00948525 | 1.15729 | 0.306446 | NULL | NULL | NULL | estimated |
| primary | T4 | 177 | 2012-01-01 | 2026-09-01 | -1.45321 | -4.94067 | 2.03424 | 7.29818 | 7.15005 | 0.0506676 | -0.152564 | 0.15042 | 0.14343 | 0.135569 | 4.89417 | 0.414092 | 0.731611 | NULL | NULL | estimated |
| primary | clean | 177 | 2012-01-01 | 2026-09-01 | 2.27986 | -0.245266 | 4.80498 | 3.22775 | -2.43729 | 0.923674 | 0.479933 | 0.11981 | 0.153075 | 0.171602 | 3.94828 | 0.0767951 | NULL | NULL | NULL | estimated |
| primary | dirty | 177 | 2012-01-01 | 2026-09-01 | 0.269802 | -3.09885 | 3.63845 | 4.00545 | 4.34334 | 1.04383 | 0.543208 | 0.286097 | 0.0166334 | 0.18919 | 4.64701 | 0.875262 | NULL | NULL | NULL | estimated |
| primary | improver | 117 | 2017-01-01 | 2026-09-01 | 0.789171 | -3.24597 | 4.82432 | 3.98076 | 0.202867 | 0.993558 | 0.444372 | 0.24993 | 0.108419 | 0.18643 | 6.59505 | 0.701483 | NULL | NULL | NULL | estimated |
| primary | worsener | 117 | 2017-01-01 | 2026-09-01 | 2.18444 | -2.63065 | 6.99953 | 5.59649 | -1.50206 | 0.931873 | 0.445381 | 0.229983 | 0.196514 | 0.176286 | 8.11454 | 0.373912 | NULL | NULL | NULL | estimated |
| primary | enforcement | 177 | 2012-01-01 | 2026-09-01 | 0.309164 | -3.61839 | 4.23671 | 5.52866 | 5.67363 | 1.01439 | 0.376299 | 0.305433 | 0.188914 | 0.265101 | 5.29015 | 0.877387 | NULL | NULL | NULL | estimated |
| primary | no_enforcement | 177 | 2012-01-01 | 2026-09-01 | 1.76238 | -1.11 | 4.63476 | 1.81052 | -1.47641 | 0.963724 | 0.528863 | 0.155013 | 0.0454837 | 0.129532 | 3.98905 | 0.229148 | NULL | NULL | NULL | estimated |

CSV SHA-256 `ff3a1f1c29b876fed2d8b479db7e951d4382f0bb89bb384e1fceb9fd5ffb9037`. [Full secondary CSV](../../outputs/analysis_4c/secondary.csv)

### T4 descriptive event windows

| fill_enabled | assessed_threshold | event_month_offset | events_in_stratum | event_observations | mean_event_excess_pct | months | first_month | last_month |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| True | 0 | -3 | 812 | 657 | 0.552392 | 166 | 2012-01-01 | 2026-06-01 |
| True | 0 | -2 | 812 | 662 | 1.55757 | 167 | 2012-01-01 | 2026-07-01 |
| True | 0 | -1 | 812 | 664 | 1.40171 | 168 | 2012-01-01 | 2026-08-01 |
| True | 0 | 0 | 812 | 666 | 1.03464 | 169 | 2012-01-01 | 2026-09-01 |
| True | 0 | 1 | 812 | 660 | 0.932301 | 168 | 2012-02-01 | 2026-09-01 |
| True | 0 | 2 | 812 | 656 | 1.03486 | 167 | 2012-03-01 | 2026-09-01 |
| True | 0 | 3 | 812 | 654 | 0.703567 | 166 | 2012-04-01 | 2026-09-01 |
| True | 100000 | -3 | 185 | 144 | -0.500802 | 86 | 2012-02-01 | 2026-06-01 |
| True | 100000 | -2 | 185 | 145 | 2.32346 | 87 | 2012-01-01 | 2026-07-01 |
| True | 100000 | -1 | 185 | 145 | 1.5756 | 87 | 2012-02-01 | 2026-08-01 |
| True | 100000 | 0 | 185 | 145 | 0.614707 | 87 | 2012-03-01 | 2026-09-01 |
| True | 100000 | 1 | 185 | 143 | 0.399072 | 86 | 2012-04-01 | 2026-09-01 |
| True | 100000 | 2 | 185 | 142 | 0.430557 | 85 | 2012-05-01 | 2026-09-01 |
| True | 100000 | 3 | 185 | 141 | 0.53027 | 84 | 2012-06-01 | 2026-09-01 |
| True | 1000000 | -3 | 35 | 25 | 0.539177 | 22 | 2012-05-01 | 2025-12-01 |
| True | 1000000 | -2 | 35 | 25 | 0.397722 | 22 | 2012-06-01 | 2026-01-01 |
| True | 1000000 | -1 | 35 | 25 | 4.30395 | 22 | 2012-07-01 | 2026-02-01 |
| True | 1000000 | 0 | 35 | 25 | 1.02728 | 22 | 2012-08-01 | 2026-03-01 |
| True | 1000000 | 1 | 35 | 25 | 0.413532 | 22 | 2012-09-01 | 2026-04-01 |
| True | 1000000 | 2 | 35 | 25 | 0.77084 | 22 | 2012-10-01 | 2026-05-01 |
| True | 1000000 | 3 | 35 | 25 | 1.30344 | 22 | 2012-11-01 | 2026-06-01 |
| False | 0 | -3 | 785 | 633 | 0.690183 | 163 | 2012-01-01 | 2026-06-01 |
| False | 0 | -2 | 785 | 638 | 1.57524 | 164 | 2012-01-01 | 2026-07-01 |
| False | 0 | -1 | 785 | 640 | 1.27727 | 165 | 2012-01-01 | 2026-08-01 |
| False | 0 | 0 | 785 | 642 | 0.975759 | 166 | 2012-01-01 | 2026-09-01 |
| False | 0 | 1 | 785 | 636 | 0.971068 | 165 | 2012-02-01 | 2026-09-01 |
| False | 0 | 2 | 785 | 634 | 1.14423 | 164 | 2012-03-01 | 2026-09-01 |
| False | 0 | 3 | 785 | 632 | 0.730932 | 163 | 2012-04-01 | 2026-09-01 |
| False | 100000 | -3 | 176 | 136 | -0.52855 | 81 | 2012-02-01 | 2026-06-01 |
| False | 100000 | -2 | 176 | 137 | 2.46526 | 82 | 2012-01-01 | 2026-07-01 |
| False | 100000 | -1 | 176 | 137 | 1.10661 | 82 | 2012-02-01 | 2026-08-01 |
| False | 100000 | 0 | 176 | 137 | 0.881539 | 82 | 2012-03-01 | 2026-09-01 |
| False | 100000 | 1 | 176 | 135 | 0.26008 | 81 | 2012-04-01 | 2026-08-01 |
| False | 100000 | 2 | 176 | 135 | 0.942605 | 81 | 2012-05-01 | 2026-09-01 |
| False | 100000 | 3 | 176 | 134 | 0.669504 | 80 | 2012-06-01 | 2026-09-01 |
| False | 1000000 | -3 | 34 | 24 | 1.28127 | 21 | 2012-05-01 | 2025-12-01 |
| False | 1000000 | -2 | 34 | 24 | 0.129995 | 21 | 2012-06-01 | 2026-01-01 |
| False | 1000000 | -1 | 34 | 24 | 3.95187 | 21 | 2012-07-01 | 2026-02-01 |
| False | 1000000 | 0 | 34 | 24 | 1.29127 | 21 | 2012-08-01 | 2026-03-01 |
| False | 1000000 | 1 | 34 | 24 | -0.0364381 | 21 | 2012-09-01 | 2026-04-01 |
| False | 1000000 | 2 | 34 | 24 | 0.991732 | 21 | 2012-10-01 | 2026-05-01 |
| False | 1000000 | 3 | 34 | 24 | 1.26759 | 21 | 2012-11-01 | 2026-06-01 |

CSV SHA-256 `911832ee802939eda6e8985a239fafebecf0491a81d193fe99d984abb1856780`. [Full enforcement event windows CSV](../../outputs/analysis_4c/enforcement_event_windows.csv)

### T5 filings-only restatement

| filing_table | fill_enabled | coverage_reason | coverage_detail | score_fifth | issuers | item_1_03_issuers | altman_covered |
| --- | --- | --- | --- | --- | --- | --- | --- |
| b6_exit_coverage | False | missing metric | NULL | NULL | 17 | 1 | 0 |
| b6_exit_coverage | False | no link in usable year | NULL | NULL | 12 | 1 | 0 |
| b6_exit_coverage | False | no qualifying XBRL facts | NULL | NULL | 18 | 2 | 0 |
| b6_exit_coverage | False | outside comparison set | no eligible M2 inputs | NULL | 29 | 5 | 0 |
| b6_exit_coverage | False | outside comparison set | no group of 10 | NULL | 30 | 9 | 0 |
| b6_exit_coverage | False | scored | NULL | NULL | 93 | 17 | 71 |
| b6_exit_coverage | True | missing metric | NULL | NULL | 17 | 1 | 0 |
| b6_exit_coverage | True | no link in usable year | NULL | NULL | 12 | 1 | 0 |
| b6_exit_coverage | True | no qualifying XBRL facts | NULL | NULL | 18 | 2 | 0 |
| b6_exit_coverage | True | outside comparison set | no eligible M2 inputs | NULL | 29 | 5 | 0 |
| b6_exit_coverage | True | outside comparison set | no group of 10 | NULL | 30 | 9 | 0 |
| b6_exit_coverage | True | scored | NULL | NULL | 93 | 17 | 71 |
| b6_exit_fifths | False | NULL | NULL | 1 | 23 | NULL | NULL |
| b6_exit_fifths | False | NULL | NULL | 2 | 19 | NULL | NULL |
| b6_exit_fifths | False | NULL | NULL | 3 | 20 | NULL | NULL |
| b6_exit_fifths | False | NULL | NULL | 4 | 18 | NULL | NULL |
| b6_exit_fifths | False | NULL | NULL | 5 | 13 | NULL | NULL |
| b6_exit_fifths | True | NULL | NULL | 1 | 23 | NULL | NULL |
| b6_exit_fifths | True | NULL | NULL | 2 | 19 | NULL | NULL |
| b6_exit_fifths | True | NULL | NULL | 3 | 20 | NULL | NULL |
| b6_exit_fifths | True | NULL | NULL | 4 | 17 | NULL | NULL |
| b6_exit_fifths | True | NULL | NULL | 5 | 14 | NULL | NULL |

CSV SHA-256 `eb77083a34f94a1cadaf1defe06406f067954fd19f0fd43afa30af0c48cb3f74`. [Full t5 filings only CSV](../../outputs/analysis_4c/t5_filings_only.csv)

## Stage 4. Robustness

The full robustness CSV reports all 429 estimates and nulls with flags, factor betas, tracking error, drawdown, p-values and detectable returns. The display gives T1 and the T2 strict-rule and T4 90-day counterparts.

### Robustness

| scenario | series | identity_policy | months | first_month | last_month | annual_alpha_pct | ci_lower_pct | ci_upper_pct | minimum_detectable_annual_pct | passes_locked_margin | excludes_locked_reference | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| primary_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.432415 | -0.240847 | 1.10568 | 1.19691 | True | True | estimated |
| quintiles | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.147729 | -0.347389 | 0.642848 | 0.858407 | True | True | estimated |
| quintiles_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.180139 | -0.290558 | 0.650836 | 0.869038 | True | True | estimated |
| total_releases_m5 | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.376231 | -0.322106 | 1.07457 | 1.25668 | True | True | estimated |
| total_releases_m5_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.446238 | -0.259273 | 1.15175 | 1.29945 | True | True | estimated |
| link_rule_b | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.396046 | -0.280022 | 1.07211 | 1.1591 | True | True | estimated |
| link_rule_b_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.492005 | -0.18985 | 1.17386 | 1.19951 | True | True | estimated |
| strict_m3 | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.348775 | -0.319633 | 1.01718 | 1.15729 | True | True | estimated |
| strict_m3 | T2 | R6 | 69 | 2021-01-01 | 2026-09-01 | -2.78832 | -5.46332 | -0.113307 | 6.42517 | NULL | NULL | estimated |
| strict_m3_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.432415 | -0.240847 | 1.10568 | 1.19691 | True | True | estimated |
| strict_m3_no_fill | T2 | R6 | 69 | 2021-01-01 | 2026-09-01 | -3.05704 | -5.87776 | -0.236323 | 6.2087 | NULL | NULL | estimated |
| division_merge | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.434385 | -0.235711 | 1.10448 | 1.17603 | True | True | estimated |
| division_merge_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.509505 | -0.173875 | 1.19288 | 1.22045 | True | True | estimated |
| one_pound_floor | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.258739 | -0.443315 | 0.960792 | 1.17639 | True | True | estimated |
| one_pound_floor_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.305116 | -0.420486 | 1.03072 | 1.19828 | True | True | estimated |
| exclude_gram_records | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.351369 | -0.316783 | 1.01952 | 1.15849 | True | True | estimated |
| exclude_gram_records_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.431602 | -0.240291 | 1.10349 | 1.19957 | True | True | estimated |
| enforcement_lag_90 | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.348775 | -0.319633 | 1.01718 | 1.15729 | True | True | estimated |
| enforcement_lag_90 | T4 | R6 | 177 | 2012-01-01 | 2026-09-01 | -1.14165 | -4.70887 | 2.42556 | 4.96992 | NULL | NULL | estimated |
| enforcement_lag_90_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.432415 | -0.240847 | 1.10568 | 1.19691 | True | True | estimated |
| enforcement_lag_90_no_fill | T4 | R6 | 177 | 2012-01-01 | 2026-09-01 | -0.894925 | -4.35776 | 2.56791 | 4.94926 | NULL | NULL | estimated |
| 2012_to_2018 | T1 | R6 | 84 | 2012-01-01 | 2018-12-01 | 1.14813 | 0.400142 | 1.89612 | 1.28499 | True | True | estimated |
| 2012_to_2018_no_fill | T1 | R6 | 84 | 2012-01-01 | 2018-12-01 | 1.14813 | 0.400142 | 1.89612 | 1.28499 | True | True | estimated |
| 2019_to_2026 | T1 | R6 | 93 | 2019-01-01 | 2026-09-01 | -0.501561 | -1.47054 | 0.467415 | 1.80834 | True | False | estimated |
| 2019_to_2026_no_fill | T1 | R6 | 93 | 2019-01-01 | 2026-09-01 | -0.335643 | -1.3398 | 0.668513 | 1.91106 | True | False | estimated |
| survivorship_from_2017 | T1 | R6 | 105 | 2018-01-01 | 2026-09-01 | -0.200267 | -1.15339 | 0.752852 | 1.65201 | True | False | estimated |
| survivorship_from_2017_no_fill | T1 | R6 | 105 | 2018-01-01 | 2026-09-01 | -0.0586611 | -1.03328 | 0.915961 | 1.73825 | True | False | estimated |
| at_least_3_plants | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.32012 | -0.405963 | 1.0462 | 1.50465 | True | True | estimated |
| at_least_3_plants_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.38468 | -0.348619 | 1.11798 | 1.56149 | True | True | estimated |
| form_a_at_most_25_pct | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.515244 | -0.0952271 | 1.12571 | 1.17061 | True | True | estimated |
| form_a_at_most_25_pct_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.654142 | 0.0576003 | 1.25068 | 1.18414 | True | True | estimated |
| momentum_control | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.196333 | -0.507401 | 0.900067 | 1.13545 | True | True | estimated |
| momentum_control_no_fill | T1 | R6 | 177 | 2012-01-01 | 2026-09-01 | 0.266851 | -0.436918 | 0.970621 | 1.17161 | True | True | estimated |
| identity_R5 | T1 | R5 | 177 | 2012-01-01 | 2026-09-01 | 0.348818 | -0.327578 | 1.02521 | 1.14615 | True | True | estimated |
| identity_R5_no_fill | T1 | R5 | 177 | 2012-01-01 | 2026-09-01 | 0.412355 | -0.274231 | 1.09894 | 1.17627 | True | True | estimated |
| exclude_moves_over_80 | T1 | R6_quality | 177 | 2012-01-01 | 2026-09-01 | 0.383595 | -0.141466 | 0.908656 | 1.02441 | True | True | estimated |
| exclude_moves_over_80_no_fill | T1 | R6_quality | 177 | 2012-01-01 | 2026-09-01 | 0.365547 | -0.204997 | 0.93609 | 1.04315 | True | True | estimated |

CSV SHA-256 `5a94bf68a8fb00138a8d2eb76738df315b6b7f33e631c0c0a319d2cdbef946b3`. [Full robustness CSV](../../outputs/analysis_4c/robustness.csv)

## Stage 5. Placebo

### Placebo distributions

| fill_enabled | months | first_month | last_month | draws | estimated_draws | seed | mean_alpha_pct | sd_alpha_pct | median_alpha_pct | percentile_2_5_pct | percentile_97_5_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| True | 177 | 2012-01-01 | 2026-09-01 | 1000 | 1000 | 20261127 | 0.00261133 | 0.333636 | 0.021841 | -0.653477 | 0.636735 |
| False | 177 | 2012-01-01 | 2026-09-01 | 1000 | 1000 | 20261127 | -0.00753823 | 0.340308 | -0.00404211 | -0.651082 | 0.65072 |

CSV SHA-256 `485b86f4bc47ad7c7157d07a04b2f186d4f9b8cac694c6f1c88976af090014e6`. [Full placebo CSV](../../outputs/analysis_4c/placebo.csv)

## Power statements

The smallest detectable annual active return is reported beside every estimated regression. It uses residual volatility, sample length, two-sided 5 percent size and 80 percent power. T4 event-window means are descriptive. T5 is filings-only. Placebo summaries describe the 1,000 shuffled estimates in each fill setting.

## Tests

Ran 80 tests in 8.313s. All tests passed. The reproducibility fixture re-rendered headline summary bytes from cached invented portfolios.

## A3. Checkpoint verification

All eight aggregate CSV hashes and the private checkpoint hashes verified. The headline summary regenerated byte for byte from the saved stage 2 portfolios and frozen factor cache. The replay reused those portfolios and left the completed checkpoint outputs in place. The committed export contains aggregate columns only. Run manifest SHA-256 `e387766bb62f5dedb9c1148ca08cd17d679483c251db8531c3bfe131b87ed3b3`. [Run manifest](../../outputs/analysis_4c/run_manifest.json)

## Run note

Run started 2026-11-27T02:30:32.986996-08:00 Pacific time. Elapsed through the last checkpoint 18.8 seconds. Credit usage is NOT VERIFIED. The market loaders used the cache-only mode. No Yahoo, French Data Library or SEC requests were made by this analysis. WRDS and CRSP were not accessed. Delisting-aware analysis is NOT STARTED.

T4 counts distinct issuer and settlement-entered date pairs in the common calendar with prior December comparison membership. If several linked cases share a date, each threshold includes the event when any available assessed component sum reaches it. Offset mean excess returns use available event-month observations.
