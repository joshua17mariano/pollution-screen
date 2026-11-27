# Phase 3b review bundle

The audited formations are December 31, 2011 through December 31, 2025. The active build uses USD-only revenue, two-digit SIC groups with at least ten eligible issuers, the six-year relaxed M3 rule and the approved Type 1A blank-parent fill. The comparison set consists of eligible issuers in used groups.

## B1. Defaults and fill sensitivity

**Byte-identical Phase 3a CSVs (24)**  `issuer_year.csv`, `link_reconciliation.csv`, `link_summary.csv`, `load_manifest.csv`, `load_reconciliation.csv`, `m2_formation_summary.csv`, `m2_groups_excluded.csv`, `m4_formation_summary.csv`, `panel_scenarios.csv`, `s1_currency_coverage.csv`, `s1_currency_eligibility.csv`, `s2_grouping_summary.csv`, `s2_merged_groups.csv`, `s3_m3_coverage.csv`, `s3_m3_first_100.csv`, `s4_m2_dispersion.csv`, `s4_m2_group_turnover.csv`, `s4_m2_persistence.csv`, `s4_m2_transitions.csv`, `s4_m3_sign_persistence.csv`, `s5_screen_population.csv`, `s6_enforcement_comparison.csv`, `signal_m2.csv`, `signal_m4.csv`.

**Changed Phase 3a files**  `m3_formation_summary.csv`, `signal_formation_counts.csv`, `signal_group_coverage.csv`, `signal_m3.csv`, `table_metadata.json`. The metadata sidecar records the new active choice and table inventories.

**Phase 3a tables with identical ordered-content hashes and schemas (57)**  `alias_ledger`, `ambiguous_plant_links`, `approved_aliases`, `canonical_tri_names`, `echo_cases`, `echo_conclusions`, `echo_facilities`, `echo_milestones`, `echo_penalties`, `enforcement_case_events`, `enforcement_case_links`, `fiscal_revenue_choice`, `frs_tris`, `issuer_master`, `issuer_pool`, `issuer_year`, `link_reconciliation`, `link_summary`, `load_manifest`, `load_reconciliation`, `m2_formation_summary`, `m2_group_coverage`, `m2_groups_excluded`, `m2_review_membership`, `m4_case_formation`, `m4_formation_summary`, `m4_lag_scenarios`, `normalized_sec_names`, `panel_scenarios`, `plant_company_links`, `plant_link_candidates`, `plant_link_inputs`, `plant_parent_sources`, `plant_year_measurements`, `reporting_calendar`, `s1_currency_coverage`, `s1_currency_eligibility`, `s2_grouping_summary`, `s2_merged_groups`, `s3_m3_coverage`, `s3_m3_first_100`, `s4_m2_dispersion`, `s4_m2_group_turnover`, `s4_m2_persistence`, `s4_m2_transitions`, `s4_m3_sign_persistence`, `s5_screen_population`, `s6_enforcement_comparison`, `sec_exchange`, `sec_issuers`, `sec_names`, `sec_revenue_cache_gaps`, `sec_revenue_facts`, `signal_m2`, `signal_m4`, `tri_type1a`, `tri_type4`.

**Phase 3a tables with changed ordered contents**  `m3_formation_summary`, `m3_qualified_plants`, `signal_formation_counts`, `signal_group_coverage`, `signal_m3`. Prior relaxed table names moved to the active M3 slots. The superseded names were `m3_relaxed_plants`, `signal_m3_relaxed`. The table comments record the new effective build hash.

Fill-on SHA-256 `68f5688c1cb66abfe47522bc1f0a9a23130aeb02f43b5a77ff9ef19e509c07e5`. Fill-off SHA-256 `6fa7b066a9bda39c306fa0fa9e495a7f312a1d44fddf5422d63c981b3d3657ca`.

### Issuer-years and comparison-set issuers

[Full CSV](../../outputs/b1_fill_counts.csv)

| Formation | Panel on | Panel off | Primary on | Primary off | Division on | Division off |
| --- | --- | --- | --- | --- | --- | --- |
| 2011-12-31 | 560 | 560 | 222 | 222 | 262 | 262 |
| 2012-12-31 | 563 | 563 | 313 | 313 | 380 | 380 |
| 2013-12-31 | 561 | 561 | 318 | 318 | 385 | 385 |
| 2014-12-31 | 569 | 569 | 342 | 342 | 390 | 390 |
| 2015-12-31 | 571 | 571 | 332 | 332 | 385 | 385 |
| 2016-12-31 | 568 | 568 | 340 | 340 | 385 | 385 |
| 2017-12-31 | 557 | 557 | 323 | 323 | 375 | 375 |
| 2018-12-31 | 552 | 552 | 327 | 327 | 365 | 365 |
| 2019-12-31 | 540 | 540 | 415 | 415 | 458 | 458 |
| 2020-12-31 | 537 | 537 | 415 | 415 | 459 | 459 |
| 2021-12-31 | 537 | 537 | 404 | 404 | 445 | 445 |
| 2022-12-31 | 534 | 496 | 407 | 380 | 449 | 418 |
| 2023-12-31 | 532 | 487 | 392 | 359 | 443 | 406 |
| 2024-12-31 | 516 | 508 | 386 | 379 | 438 | 431 |
| 2025-12-31 | 514 | 477 | 382 | 352 | 434 | 401 |

## B2. Annual financial inputs

Monetary facts use USD. Share counts use shares. Qualifying flow periods last 320 to 390 days. Balance inputs use fiscal-end instants. The financial cutoff includes the formation day. The latest qualifying filing is selected for the fiscal period and input field. Filing lineage also records amendments. The source tag counts include prior-year inputs and cover observations before filing reconciliation. [Cached source manifest](../../outputs/b2_source_manifest.csv)

### Observed source tags

[Full CSV](../../outputs/b2_tag_coverage.csv)

| Concept | Taxonomy | Tag | Unit | Observations | Issuers |
| --- | --- | --- | --- | --- | --- |
| assets | us-gaap | Assets | USD | 97011 | 4204 |
| cover_shares | dei | EntityCommonStockSharesOutstanding | shares | 40065 | 3712 |
| current_assets | us-gaap | AssetsCurrent | USD | 70360 | 3438 |
| current_liabilities | us-gaap | LiabilitiesCurrent | USD | 70183 | 3439 |
| diluted_shares | us-gaap | WeightedAverageNumberOfDilutedSharesOutstanding | shares | 99822 | 4003 |
| equity | us-gaap | StockholdersEquity | USD | 126862 | 4083 |
| equity | us-gaap | StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest | USD | 64975 | 2126 |
| liabilities | us-gaap | Liabilities | USD | 71123 | 3694 |
| net_income | us-gaap | NetIncomeLoss | USD | 112244 | 4135 |
| net_income | us-gaap | ProfitLoss | USD | 59998 | 2851 |
| noncurrent_liabilities | us-gaap | LiabilitiesNoncurrent | USD | 11315 | 764 |
| operating_cash | us-gaap | NetCashProvidedByUsedInOperatingActivities | USD | 105433 | 4170 |
| operating_cash | us-gaap | NetCashProvidedByUsedInOperatingActivitiesContinuingOperations | USD | 21463 | 1799 |
| operating_income | us-gaap | OperatingIncomeLoss | USD | 94189 | 3509 |
| retained_earnings | us-gaap | RetainedEarningsAccumulatedDeficit | USD | 85888 | 4075 |
| revenue | us-gaap | ElectricUtilityRevenue | USD | 370 | 24 |
| revenue | us-gaap | OilAndGasRevenue | USD | 468 | 31 |
| revenue | us-gaap | RegulatedAndUnregulatedOperatingRevenue | USD | 650 | 29 |
| revenue | us-gaap | RevenueFromContractWithCustomerExcludingAssessedTax | USD | 37282 | 2486 |
| revenue | us-gaap | RevenueFromContractWithCustomerIncludingAssessedTax | USD | 8102 | 732 |
| revenue | us-gaap | Revenues | USD | 48003 | 2496 |
| revenue | us-gaap | SalesRevenueNet | USD | 18219 | 1108 |
| revenue | us-gaap | UtilityRevenue | USD | 135 | 9 |

### Selected input coverage by fiscal-end year

Issuer-years with a usable observation at formation. [Full CSV](../../outputs/b2_field_coverage.csv)

| Fiscal year | Revenue | Op. income | Net income | Assets | Liab. | Op. cash | Shares | Current assets | Current liabilities | Noncurrent liabilities | Retained earnings | Equity | Altman equity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010 | 759 | 733 | 971 | 972 | 968 | 976 | 765 | 797 | 795 | 137 | 923 | 959 | 850 |
| 2011 | 1539 | 1630 | 2066 | 2155 | 2149 | 2146 | 1895 | 1694 | 1688 | 301 | 1996 | 2121 | 1996 |
| 2012 | 1608 | 1705 | 2130 | 2224 | 2216 | 2214 | 2185 | 1755 | 1742 | 314 | 2042 | 2186 | 2073 |
| 2013 | 1692 | 1768 | 2217 | 2307 | 2298 | 2307 | 2261 | 1798 | 1794 | 323 | 2112 | 2258 | 2145 |
| 2014 | 1761 | 1837 | 2309 | 2404 | 2393 | 2390 | 2336 | 1874 | 1867 | 323 | 2244 | 2355 | 2237 |
| 2015 | 1832 | 1940 | 2414 | 2496 | 2486 | 2493 | 2434 | 1949 | 1942 | 331 | 2364 | 2450 | 2333 |
| 2016 | 1892 | 2028 | 2510 | 2585 | 2575 | 2585 | 2519 | 2029 | 2027 | 338 | 2453 | 2538 | 2413 |
| 2017 | 1990 | 2117 | 2644 | 2698 | 2687 | 2689 | 2599 | 2121 | 2118 | 354 | 2571 | 2644 | 2518 |
| 2018 | 2453 | 2184 | 2764 | 2796 | 2786 | 2795 | 2694 | 2201 | 2192 | 358 | 2674 | 2745 | 2610 |
| 2019 | 2553 | 2261 | 2878 | 2923 | 2919 | 2898 | 2796 | 2299 | 2295 | 368 | 2789 | 2869 | 2740 |
| 2020 | 2614 | 2361 | 3004 | 3076 | 3072 | 3021 | 2897 | 2429 | 2419 | 377 | 2940 | 3022 | 2887 |
| 2021 | 2917 | 2732 | 3420 | 3471 | 3464 | 3434 | 3298 | 2784 | 2779 | 414 | 3343 | 3416 | 3259 |
| 2022 | 3007 | 2843 | 3581 | 3603 | 3595 | 3594 | 3497 | 2865 | 2856 | 429 | 3467 | 3543 | 3362 |
| 2023 | 3124 | 2939 | 3698 | 3717 | 3710 | 3706 | 3625 | 2953 | 2948 | 455 | 3588 | 3661 | 3488 |
| 2024 | 3250 | 3050 | 3813 | 3835 | 3830 | 3825 | 3767 | 3052 | 3043 | 483 | 3700 | 3779 | 3587 |

### Cover-share matching

The cache exposes entity-wide observations. Separate class identities and any required class sums are NOT VERIFIED. If competing cover values lack a verified class breakdown, the diluted weighted-average fallback may supply shares. [Full CSV](../../outputs/b2_share_coverage.csv)

| Case | Filings |
| --- | --- |
| report period NOT VERIFIED | 148 |
| usable entity-wide cover fact | 39866 |

## B3. Financial score coverage

### Coverage by formation, grouping and fill

Metric gaps can overlap. Derived liabilities, fallback shares and staleness are counted among scored issuers. At least two complete cases are needed in a group to calculate percentiles. [Full CSV](../../outputs/b3_metrics_coverage.csv)

| Formation | Grouping | Fill | Comparison | Scored | Dropped | Singleton | Missing A5 | Missing A6 | Missing A7 | Missing A8 | Missing A9 | Missing A10 | Derived liab. | Fallback shares | Median months since fiscal end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2011-12-31 | division_merge | false | 262 | 81 | 181 | 1 | 4 | 44 | 6 | 4 | 0 | 152 | 37 | 1 | 12.0 |
| 2011-12-31 | primary | false | 222 | 71 | 151 | 1 | 3 | 34 | 5 | 4 | 0 | 130 | 36 | 1 | 12.0 |
| 2011-12-31 | division_merge | true | 262 | 81 | 181 | 1 | 4 | 44 | 6 | 4 | 0 | 152 | 37 | 1 | 12.0 |
| 2011-12-31 | primary | true | 222 | 71 | 151 | 1 | 3 | 34 | 5 | 4 | 0 | 130 | 36 | 1 | 12.0 |
| 2012-12-31 | division_merge | false | 380 | 170 | 210 | 0 | 5 | 53 | 18 | 2 | 3 | 164 | 78 | 8 | 12.0 |
| 2012-12-31 | primary | false | 313 | 149 | 164 | 0 | 3 | 39 | 13 | 1 | 1 | 130 | 73 | 8 | 12.0 |
| 2012-12-31 | division_merge | true | 380 | 170 | 210 | 0 | 5 | 53 | 18 | 2 | 3 | 164 | 78 | 8 | 12.0 |
| 2012-12-31 | primary | true | 313 | 149 | 164 | 0 | 3 | 39 | 13 | 1 | 1 | 130 | 73 | 8 | 12.0 |
| 2013-12-31 | division_merge | false | 385 | 284 | 101 | 0 | 0 | 48 | 17 | 0 | 0 | 42 | 115 | 17 | 12.0 |
| 2013-12-31 | primary | false | 318 | 243 | 75 | 0 | 0 | 37 | 13 | 0 | 0 | 31 | 101 | 15 | 12.0 |
| 2013-12-31 | division_merge | true | 385 | 284 | 101 | 0 | 0 | 48 | 17 | 0 | 0 | 42 | 115 | 17 | 12.0 |
| 2013-12-31 | primary | true | 318 | 243 | 75 | 0 | 0 | 37 | 13 | 0 | 0 | 31 | 101 | 15 | 12.0 |
| 2014-12-31 | division_merge | false | 390 | 315 | 75 | 0 | 2 | 46 | 18 | 2 | 2 | 19 | 138 | 14 | 12.0 |
| 2014-12-31 | primary | false | 342 | 281 | 61 | 0 | 1 | 39 | 14 | 1 | 2 | 17 | 126 | 11 | 12.0 |
| 2014-12-31 | division_merge | true | 390 | 315 | 75 | 0 | 2 | 46 | 18 | 2 | 2 | 19 | 138 | 14 | 12.0 |
| 2014-12-31 | primary | true | 342 | 281 | 61 | 0 | 1 | 39 | 14 | 1 | 2 | 17 | 126 | 11 | 12.0 |
| 2015-12-31 | division_merge | false | 385 | 315 | 70 | 0 | 3 | 45 | 15 | 1 | 2 | 15 | 127 | 17 | 12.0 |
| 2015-12-31 | primary | false | 332 | 275 | 57 | 0 | 3 | 36 | 13 | 0 | 2 | 14 | 113 | 13 | 12.0 |
| 2015-12-31 | division_merge | true | 385 | 315 | 70 | 0 | 3 | 45 | 15 | 1 | 2 | 15 | 127 | 17 | 12.0 |
| 2015-12-31 | primary | true | 332 | 275 | 57 | 0 | 3 | 36 | 13 | 0 | 2 | 14 | 113 | 13 | 12.0 |
| 2016-12-31 | division_merge | false | 385 | 308 | 77 | 0 | 13 | 46 | 13 | 1 | 2 | 27 | 128 | 15 | 12.0 |
| 2016-12-31 | primary | false | 340 | 275 | 65 | 0 | 10 | 37 | 13 | 1 | 2 | 24 | 118 | 12 | 12.0 |
| 2016-12-31 | division_merge | true | 385 | 308 | 77 | 0 | 13 | 46 | 13 | 1 | 2 | 27 | 128 | 15 | 12.0 |
| 2016-12-31 | primary | true | 340 | 275 | 65 | 0 | 10 | 37 | 13 | 1 | 2 | 24 | 118 | 12 | 12.0 |
| 2017-12-31 | division_merge | false | 375 | 302 | 73 | 0 | 4 | 46 | 13 | 1 | 4 | 20 | 123 | 15 | 12.0 |
| 2017-12-31 | primary | false | 323 | 264 | 59 | 0 | 4 | 35 | 12 | 1 | 3 | 17 | 105 | 13 | 12.0 |
| 2017-12-31 | division_merge | true | 375 | 302 | 73 | 0 | 4 | 46 | 13 | 1 | 4 | 20 | 123 | 15 | 12.0 |
| 2017-12-31 | primary | true | 323 | 264 | 59 | 0 | 4 | 35 | 12 | 1 | 3 | 17 | 105 | 13 | 12.0 |
| 2018-12-31 | division_merge | false | 365 | 311 | 54 | 0 | 1 | 41 | 8 | 0 | 1 | 8 | 127 | 16 | 12.0 |
| 2018-12-31 | primary | false | 327 | 283 | 44 | 0 | 1 | 34 | 7 | 0 | 1 | 5 | 112 | 14 | 12.0 |
| 2018-12-31 | division_merge | true | 365 | 311 | 54 | 0 | 1 | 41 | 8 | 0 | 1 | 8 | 127 | 16 | 12.0 |
| 2018-12-31 | primary | true | 327 | 283 | 44 | 0 | 1 | 34 | 7 | 0 | 1 | 5 | 112 | 14 | 12.0 |
| 2019-12-31 | division_merge | false | 458 | 387 | 71 | 0 | 4 | 56 | 8 | 0 | 5 | 10 | 146 | 22 | 12.0 |
| 2019-12-31 | primary | false | 415 | 352 | 63 | 0 | 4 | 48 | 8 | 0 | 5 | 10 | 135 | 19 | 12.0 |
| 2019-12-31 | division_merge | true | 458 | 387 | 71 | 0 | 4 | 56 | 8 | 0 | 5 | 10 | 146 | 22 | 12.0 |
| 2019-12-31 | primary | true | 415 | 352 | 63 | 0 | 4 | 48 | 8 | 0 | 5 | 10 | 135 | 19 | 12.0 |
| 2020-12-31 | division_merge | false | 459 | 392 | 67 | 0 | 2 | 53 | 4 | 1 | 4 | 10 | 151 | 22 | 12.0 |
| 2020-12-31 | primary | false | 415 | 357 | 58 | 0 | 2 | 45 | 4 | 1 | 4 | 9 | 141 | 19 | 12.0 |
| 2020-12-31 | division_merge | true | 459 | 392 | 67 | 0 | 2 | 53 | 4 | 1 | 4 | 10 | 151 | 22 | 12.0 |
| 2020-12-31 | primary | true | 415 | 357 | 58 | 0 | 2 | 45 | 4 | 1 | 4 | 9 | 141 | 19 | 12.0 |
| 2021-12-31 | division_merge | false | 445 | 381 | 64 | 0 | 3 | 53 | 4 | 0 | 4 | 10 | 133 | 23 | 12.0 |
| 2021-12-31 | primary | false | 404 | 347 | 57 | 0 | 3 | 46 | 4 | 0 | 4 | 10 | 125 | 20 | 12.0 |
| 2021-12-31 | division_merge | true | 445 | 381 | 64 | 0 | 3 | 53 | 4 | 0 | 4 | 10 | 133 | 23 | 12.0 |
| 2021-12-31 | primary | true | 404 | 347 | 57 | 0 | 3 | 46 | 4 | 0 | 4 | 10 | 125 | 20 | 12.0 |
| 2022-12-31 | division_merge | false | 418 | 343 | 75 | 0 | 16 | 53 | 5 | 1 | 5 | 24 | 117 | 19 | 12.0 |
| 2022-12-31 | primary | false | 380 | 314 | 66 | 0 | 15 | 46 | 5 | 1 | 5 | 21 | 111 | 16 | 12.0 |
| 2022-12-31 | division_merge | true | 449 | 369 | 80 | 0 | 17 | 56 | 5 | 1 | 5 | 26 | 121 | 23 | 12.0 |
| 2022-12-31 | primary | true | 407 | 337 | 70 | 0 | 16 | 48 | 5 | 1 | 5 | 23 | 114 | 20 | 12.0 |
| 2023-12-31 | division_merge | false | 406 | 341 | 65 | 0 | 7 | 50 | 3 | 1 | 3 | 13 | 121 | 19 | 12.0 |
| 2023-12-31 | primary | false | 359 | 303 | 56 | 0 | 7 | 43 | 3 | 1 | 3 | 11 | 110 | 16 | 12.0 |
| 2023-12-31 | division_merge | true | 443 | 374 | 69 | 0 | 7 | 54 | 3 | 1 | 3 | 13 | 125 | 22 | 12.0 |
| 2023-12-31 | primary | true | 392 | 333 | 59 | 0 | 7 | 46 | 3 | 1 | 3 | 11 | 113 | 19 | 12.0 |
| 2024-12-31 | division_merge | false | 431 | 369 | 62 | 0 | 3 | 50 | 1 | 0 | 3 | 10 | 122 | 21 | 12.0 |
| 2024-12-31 | primary | false | 379 | 327 | 52 | 0 | 3 | 42 | 1 | 0 | 3 | 8 | 111 | 19 | 12.0 |
| 2024-12-31 | division_merge | true | 438 | 374 | 64 | 0 | 3 | 52 | 1 | 0 | 3 | 10 | 123 | 21 | 12.0 |
| 2024-12-31 | primary | true | 386 | 332 | 54 | 0 | 3 | 44 | 1 | 0 | 3 | 8 | 112 | 19 | 12.0 |
| 2025-12-31 | division_merge | false | 401 | 345 | 56 | 0 | 1 | 44 | 1 | 0 | 1 | 10 | 116 | 19 | 12.0 |
| 2025-12-31 | primary | false | 352 | 304 | 48 | 0 | 1 | 37 | 1 | 0 | 1 | 9 | 104 | 17 | 12.0 |
| 2025-12-31 | division_merge | true | 434 | 375 | 59 | 0 | 2 | 47 | 1 | 0 | 2 | 10 | 122 | 20 | 12.0 |
| 2025-12-31 | primary | true | 382 | 331 | 51 | 0 | 2 | 40 | 1 | 0 | 2 | 9 | 110 | 18 | 12.0 |

## B4. Altman Z-double-prime coverage

### Benchmark coverage

Counts are issuers with a benchmark / issuers in the stated population. The CSV also gives missing counts for each of X1 through X4. [Full CSV](../../outputs/b4_altman_coverage.csv)

| Formation | Pool with inputs | Primary on | Primary off | Division on | Division off |
| --- | --- | --- | --- | --- | --- |
| 2011-12-31 | 597 / 994 | 160 / 222 | 160 / 222 | 186 / 262 | 186 / 262 |
| 2012-12-31 | 1335 / 2191 | 243 / 313 | 243 / 313 | 294 / 380 | 294 / 380 |
| 2013-12-31 | 1396 / 2253 | 247 / 318 | 247 / 318 | 301 / 385 | 301 / 385 |
| 2014-12-31 | 1441 / 2333 | 269 / 342 | 269 / 342 | 307 / 390 | 307 / 390 |
| 2015-12-31 | 1520 / 2428 | 262 / 332 | 262 / 332 | 301 / 385 | 301 / 385 |
| 2016-12-31 | 1637 / 2524 | 270 / 340 | 270 / 340 | 303 / 385 | 303 / 385 |
| 2017-12-31 | 1708 / 2615 | 256 / 323 | 256 / 323 | 293 / 375 | 293 / 375 |
| 2018-12-31 | 1798 / 2722 | 257 / 327 | 257 / 327 | 286 / 365 | 286 / 365 |
| 2019-12-31 | 1889 / 2820 | 331 / 415 | 331 / 415 | 366 / 458 | 366 / 458 |
| 2020-12-31 | 1986 / 2937 | 339 / 415 | 339 / 415 | 374 / 459 | 374 / 459 |
| 2021-12-31 | 2071 / 3091 | 324 / 404 | 324 / 404 | 356 / 445 | 356 / 445 |
| 2022-12-31 | 2415 / 3492 | 327 / 407 | 305 / 380 | 359 / 449 | 334 / 418 |
| 2023-12-31 | 2516 / 3622 | 314 / 392 | 287 / 359 | 351 / 443 | 321 / 406 |
| 2024-12-31 | 2612 / 3731 | 311 / 386 | 306 / 379 | 348 / 438 | 343 / 431 |
| 2025-12-31 | 2690 / 3856 | 312 / 382 | 286 / 352 | 351 / 434 | 323 / 401 |

## B5. Data-quality diagnostic

The December 31, 2022 formation uses group `SIC:26` with 16 issuers under both grouping scenarios. Its sample log-intensity standard deviation is 8.96. The group has 2 sub-pound observations and 0 USD observations below $1 million in revenue. Excluding the sub-pound records gives a standard deviation of 2.02. [Group statistics](../../outputs/b5_group_diagnostic.csv)

Tiny reported pounds explain most of the dispersion. The lowest panel total is 0.000000030 lb from one positive Form R quantity in grams, using the configured grams-to-pounds conversion. The other total is 0.004 lb from one positive Form R quantity in pounds. A scaling or reporting error in the underlying quantities is NOT VERIFIED.

### Log-scale quantiles

[Full CSV](../../outputs/b5_group_quantiles.csv)

| Quantile | log10 USD revenue | log10 on-site pounds |
| --- | --- | --- |
| 0.00 | 9.012204296030744 | -7.522878745280337 |
| 0.25 | 9.22604868175004 | 5.173662618312731 |
| 0.50 | 9.649657398998762 | 6.190634091010766 |
| 0.75 | 9.86191191445765 | 6.790068925591532 |
| 1.00 | 10.288696260590255 | 7.597864775136541 |

### Group sensitivity to fill

[Full CSV](../../outputs/b5_group_sensitivity.csv)

| Fill | Grouping | Group | Size | Sample SD |
| --- | --- | --- | --- | --- |
| false | division_merge | SIC:26 | 16 | 8.867086582887044 |
| false | primary | SIC:26 | 16 | 8.867086582887044 |
| true | division_merge | SIC:26 | 16 | 8.961380527095615 |
| true | primary | SIC:26 | 16 | 8.961380527095615 |

### Diagnostic observations

This data-quality diagnostic carries no issuer ranking. The five largest absolute deviations from the group median were selected. Display order is by CIK.

| CIK | Name | Revenue | Unit | Tag | Accession | Fiscal period | Pounds | Plants | RY2020 revenue | RY2020 pounds | RY2022 revenue | RY2022 pounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0000008818 | Avery Dennison Corp | 6,971,500,000 | USD | RevenueFromContractWithCustomerExcludingAssessedTax | 0001193125-22-049910 | 2019-12-29 to 2021-01-02 | 128,531.6 | 11 | NOT VERIFIED | 125,652.501 | 9,039,300,000 USD | 116,254.7 |
| 0000055785 | KIMBERLY CLARK CORP | 19,440,000,000 | USD | Revenues | 0000055785-22-000010 | 2021-01-01 to 2021-12-31 | 935,381 | 5 | 19,140,000,000 USD | 793,158.44 | 20,175,000,000 USD | 780,226 |
| 0001000623 | Mativ Holdings, Inc. | 1,440,000,000 | USD | RevenueFromContractWithCustomerExcludingAssessedTax | 0001000623-22-000016 | 2021-01-01 to 2021-12-31 | 0.00000003 | 1 | 1,074,400,000 USD | 1,146.000010704 | 2,167,400,000 USD | 107,603.000000049 |
| 0001527508 | Pactiv Evergreen Inc. | 5,437,000,000 | USD | RevenueFromContractWithCustomerExcludingAssessedTax | 0001564590-22-006686 | 2021-01-01 to 2021-12-31 | 22,156.25 | 3 | NOT VERIFIED | NOT VERIFIED | 6,220,000,000 USD | 16,144 |
| 0001786431 | Reynolds Consumer Products Inc. | 3,445,000,000 | USD | RevenueFromContractWithCustomerExcludingAssessedTax | 0001564590-22-004307 | 2021-01-01 to 2021-12-31 | 0.004 | 2 | 3,147,000,000 USD | 6.664 | 3,716,000,000 USD | 3.204 |

### Annual panel anomalies

Each flag compares against either available adjacent year of the same issuer and fill setting. Revenue comparisons require USD in both years and the comparison denominator must be positive. [Full CSV](../../outputs/b5_annual_anomalies.csv)

| RY | Fill | Panel | Revenue < $1M | Pounds < 1 | Revenue > 50x | Revenue < 1/50 | Pounds > 50x | Pounds < 1/50 | Any jump |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010 | false | 560 | 0 | 37 | 1 | 0 | 5 | 11 | 17 |
| 2010 | true | 560 | 0 | 37 | 1 | 0 | 5 | 11 | 17 |
| 2011 | false | 563 | 4 | 41 | 1 | 2 | 13 | 16 | 32 |
| 2011 | true | 563 | 4 | 41 | 1 | 2 | 13 | 16 | 32 |
| 2012 | false | 561 | 4 | 42 | 5 | 2 | 13 | 16 | 35 |
| 2012 | true | 561 | 4 | 42 | 5 | 2 | 13 | 16 | 35 |
| 2013 | false | 569 | 7 | 46 | 3 | 5 | 10 | 24 | 42 |
| 2013 | true | 569 | 7 | 46 | 3 | 5 | 10 | 24 | 42 |
| 2014 | false | 571 | 7 | 44 | 3 | 2 | 13 | 12 | 29 |
| 2014 | true | 571 | 7 | 44 | 3 | 2 | 13 | 12 | 29 |
| 2015 | false | 568 | 6 | 45 | 1 | 3 | 9 | 15 | 27 |
| 2015 | true | 568 | 6 | 45 | 1 | 3 | 9 | 15 | 27 |
| 2016 | false | 557 | 7 | 49 | 2 | 5 | 7 | 16 | 30 |
| 2016 | true | 557 | 7 | 49 | 2 | 5 | 7 | 16 | 30 |
| 2017 | false | 552 | 2 | 41 | 2 | 3 | 3 | 16 | 24 |
| 2017 | true | 552 | 2 | 41 | 2 | 3 | 3 | 16 | 24 |
| 2018 | false | 540 | 2 | 37 | 0 | 2 | 12 | 12 | 25 |
| 2018 | true | 540 | 2 | 37 | 0 | 2 | 12 | 12 | 25 |
| 2019 | false | 537 | 0 | 36 | 2 | 0 | 8 | 15 | 25 |
| 2019 | true | 537 | 0 | 36 | 2 | 0 | 8 | 15 | 25 |
| 2020 | false | 537 | 0 | 36 | 0 | 0 | 24 | 11 | 35 |
| 2020 | true | 537 | 0 | 36 | 0 | 0 | 17 | 13 | 30 |
| 2021 | false | 496 | 1 | 41 | 0 | 0 | 18 | 34 | 52 |
| 2021 | true | 534 | 1 | 40 | 0 | 0 | 11 | 20 | 31 |
| 2022 | false | 487 | 0 | 46 | 0 | 0 | 22 | 33 | 54 |
| 2022 | true | 532 | 0 | 47 | 0 | 0 | 18 | 20 | 37 |
| 2023 | false | 508 | 0 | 41 | 0 | 0 | 24 | 22 | 46 |
| 2023 | true | 516 | 0 | 40 | 0 | 0 | 10 | 20 | 30 |
| 2024 | false | 477 | 0 | 41 | 0 | 0 | 7 | 24 | 31 |
| 2024 | true | 514 | 0 | 40 | 0 | 0 | 6 | 10 | 16 |

## B6. Exited registrants

### Financial score coverage

Exited means the cached latest original 10-K predates 2024 and the issuer has at least one valid link. Membership and score are restricted to dates on or before that latest 10-K. Both percentiles use all scored members of the primary group at the selected formation. Item 1.03 refers to an observed cached 8-K. [Full CSV](../../outputs/b6_exit_coverage.csv)

| Fill | Coverage | Detail | Issuers | Observed Item 1.03 | Altman available |
| --- | --- | --- | --- | --- | --- |
| false | missing metric | None | 23 | 2 | 0 |
| false | no link in usable year | None | 12 | 1 | 0 |
| false | no qualifying XBRL facts | None | 18 | 2 | 0 |
| false | outside comparison set | no eligible M2 inputs | 29 | 5 | 0 |
| false | outside comparison set | no group of 10 | 30 | 9 | 0 |
| false | scored | None | 87 | 16 | 73 |
| true | missing metric | None | 23 | 2 | 0 |
| true | no link in usable year | None | 12 | 1 | 0 |
| true | no qualifying XBRL facts | None | 18 | 2 | 0 |
| true | outside comparison set | no eligible M2 inputs | 29 | 5 | 0 |
| true | outside comparison set | no group of 10 | 30 | 9 | 0 |
| true | scored | None | 87 | 16 | 73 |

### Score fifths

[Full CSV](../../outputs/b6_exit_fifths.csv)

| Fill | Fifth | Issuers |
| --- | --- | --- |
| false | 1 | 20 |
| false | 2 | 22 |
| false | 3 | 17 |
| false | 4 | 13 |
| false | 5 | 15 |
| true | 1 | 20 |
| true | 2 | 22 |
| true | 3 | 17 |
| true | 4 | 13 |
| true | 5 | 15 |

**Score totals**  Fill on had 87 scored and 112 unscored exited issuers. Fill off had 87 scored and 112 unscored exited issuers.

## B7. Tests

### make test

```text
Ran 38 tests in 2.770s
OK (skipped=13)
```

### Cached build and replay

```text
Ran 38 tests in 4.827s
OK
```

## Run note

Phase 3b ran on November 26, 2026, Pacific time. Elapsed time was approximately 15 minutes. The final rebuilds took 6 minutes and 6 minutes 5 seconds. Credit use is NOT VERIFIED because this workspace exposes no meter. The run made zero SEC requests. All eight steps completed.

Both full rebuilds produced identical SHA-256 hashes for all 41 generated CSVs and the metadata sidecar. The schemas, table comments and ordered-content hashes matched for all 129 DuckDB tables. The binary database files had different byte-level hashes.

The two optional project drafts were absent from the checkout. Their contents are NOT VERIFIED. Share-class breakdowns and class sums are NOT VERIFIED in the cached Company Facts. Historical enforcement case entry timing remains NOT VERIFIED.
