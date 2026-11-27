# Phase 4b2 identity calibration

This diagnostic compares filing bounds and quote dates. The active identity rule stays in place.

## D1. Current rule and filing-cache evidence

The detector evaluates the full history, with first and last usable quote years F and L and earliest and latest original 10-K calendar years A and B. It flags `F < A - 1`, `L > B + 1`, `L < A - 1` or `F > B + 1`. Thresholds are strict. If either 10-K bound is absent, the outcome is NOT VERIFIED. The earliest filing of any form is used only for the diagnostic reason breakdown. [Current detector](../../src/pollution_screener/backtest/security.py)

The cache-only Date projection inspected 192,944 observations from 537 histories. The comparison window runs from January 2010 through October 2026, the last completed price month. Raw dates with duplicate calendar months are excluded. Quote-value eligibility is NOT VERIFIED by this projection.

### Cached submission completeness

The verified archive matches the loader manifest. The loader read every referenced older page for the full pool. All candidate bounds were independently checked, including 415 candidate issuers with older pages. Filings preceding the cached archive remain NOT VERIFIED. [Current rule evidence](phase_4b2_current_rule.md)

| Scope | Issuers | Earliest filing after 2001 | Incomplete cached lists | After 2001 or incomplete | Earliest filing unknown |
| --- | --- | --- | --- | --- | --- |
| completed issuer pool | 4,907 | 3,046 | 0 | 3,046 | 3 |
| candidate issuers | 486 | 136 | 0 | 136 | 0 |

## D2. Overlapping date-conflict reasons

Phase 4b reports 332 flagged histories and 3,635 affected issuer-formations. The dates-only reconstruction flags 333 histories and reproduces 3,635 affected issuer-formations. The exact per-reason breakdown of the original 332-history set is NOT VERIFIED from dates alone. The counts below use the dates-only set. [Phase 4b coverage](review_bundle_4b.md)

### Date-only flags

A history can appear in several categories. Issuer-formations are deduplicated across grouping and fill. A pre-2010-only flag clears under R0 when supplied only dates from January 2010 through October 2026. The other category identifies a quote more than one year after the last original 10-K.

| Reason | Year gap | Distinct histories | Distinct issuer-formations |
| --- | --- | --- | --- |
| starts_before_first_10k | all | 333 | 3,635 |
| starts_before_first_10k | 1 | 0 | 0 |
| starts_before_first_10k | 2 to 3 | 37 | 327 |
| starts_before_first_10k | 4 to 5 | 29 | 290 |
| starts_before_first_10k | more than 5 | 267 | 3,018 |
| starts_before_first_filing | all | 312 | 3,449 |
| starts_before_first_filing | 1 | 16 | 163 |
| starts_before_first_filing | 2 to 3 | 31 | 316 |
| starts_before_first_filing | 4 to 5 | 14 | 146 |
| starts_before_first_filing | more than 5 | 251 | 2,824 |
| ends_before_last_10k | all | 0 | 0 |
| ends_before_last_10k | 1 | 0 | 0 |
| ends_before_last_10k | 2 to 3 | 0 | 0 |
| ends_before_last_10k | more than 3 | 0 | 0 |
| starts_after_first_10k | all | 0 | 0 |
| starts_after_first_10k | 1 | 0 | 0 |
| starts_after_first_10k | 2 to 3 | 0 | 0 |
| starts_after_first_10k | 4 to 5 | 0 | 0 |
| starts_after_first_10k | more than 5 | 0 | 0 |
| no_overlap | all | 0 | 0 |
| starts_before_2010 | all | 328 | 3,618 |
| pre_2010_start_only | all | 312 | 3,518 |
| other_post_last_10k | all | 0 | 0 |

34 flagged histories belong to issuers with multiple candidate tickers. 0 belong to issuers with incomplete cached filing lists.

## D3. Alternative rules and December coverage

### Flag handling and policy definitions

| Rule | Counterfactual |
| --- | --- |
| R0 | Original full-history one-year buffer |
| R1 | No observed quote calendar year within the original 10-K year interval |
| R2 | First quote more than five calendar years before the earliest original 10-K, or R1 |
| R3 | R2, or last quote more than three years before the latest original 10-K |
| R4 | R3 applied only to complete cached filing lists |
| R5 | Retain the R0 review flags and waive the date-based holdout |
| R6 | Use January 2010 through October 2026 quotes and apply the window comparisons below |
| R7 | R6 applied only to complete cached filing lists |

R6 flags a quote before A − 1 when A is 2011 or later, absence of a window quote within A − 1 through B + 1, or a last window quote before B − 3 when B is 2011 or later. Candidate collisions, unknown 10-K bounds and ambiguous monthly dates remain held out in the comparisons.

### Flag counts, fill on

Counts show flags and associated issuer-formations. R5 applies zero date-based exclusions.

| Rule | Histories across both groupings | Primary histories | Primary issuer-formations | Division histories | Division issuer-formations |
| --- | --- | --- | --- | --- | --- |
| R0 | 333 | 297 | 3,282 | 333 | 3,635 |
| R1 | 0 | 0 | 0 | 0 | 0 |
| R2 | 267 | 239 | 2,722 | 267 | 3,018 |
| R3 | 267 | 239 | 2,722 | 267 | 3,018 |
| R4 | 267 | 239 | 2,722 | 267 | 3,018 |
| R5 | 333 | 297 | 3,282 | 333 | 3,635 |
| R6 | 22 | 18 | 126 | 22 | 132 |
| R7 | 22 | 18 | 126 | 22 | 132 |

### December date coverage by formation and grouping, fill on

Each rule shows usable December dates / share of ticker-holding comparison issuers. The published 4b usable-quote count appears beside every row. A date-only counterfactual is subject to the original unresolved candidate histories.

| Formation | Grouping | Ticker issuers | 4b usable | R0 | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2011-12-31 | division_merge | 185 | 28 | 28 / 15.1% | 180 / 97.3% | 48 / 25.9% | 48 / 25.9% | 48 / 25.9% | 180 / 97.3% | 180 / 97.3% | 180 / 97.3% |
| 2011-12-31 | primary | 162 | 26 | 26 / 16.0% | 158 / 97.5% | 43 / 26.5% | 43 / 26.5% | 43 / 26.5% | 158 / 97.5% | 158 / 97.5% | 158 / 97.5% |
| 2012-12-31 | division_merge | 262 | 55 | 55 / 21.0% | 252 / 96.2% | 88 / 33.6% | 88 / 33.6% | 88 / 33.6% | 252 / 96.2% | 252 / 96.2% | 252 / 96.2% |
| 2012-12-31 | primary | 221 | 44 | 44 / 19.9% | 214 / 96.8% | 74 / 33.5% | 74 / 33.5% | 74 / 33.5% | 214 / 96.8% | 214 / 96.8% | 214 / 96.8% |
| 2013-12-31 | division_merge | 272 | 63 | 63 / 23.2% | 264 / 97.1% | 95 / 34.9% | 95 / 34.9% | 95 / 34.9% | 264 / 97.1% | 264 / 97.1% | 264 / 97.1% |
| 2013-12-31 | primary | 230 | 51 | 51 / 22.2% | 225 / 97.8% | 79 / 34.3% | 79 / 34.3% | 79 / 34.3% | 225 / 97.8% | 225 / 97.8% | 225 / 97.8% |
| 2014-12-31 | division_merge | 284 | 70 | 70 / 24.6% | 277 / 97.5% | 101 / 35.6% | 101 / 35.6% | 101 / 35.6% | 277 / 97.5% | 277 / 97.5% | 277 / 97.5% |
| 2014-12-31 | primary | 256 | 60 | 60 / 23.4% | 250 / 97.7% | 90 / 35.2% | 90 / 35.2% | 90 / 35.2% | 250 / 97.7% | 250 / 97.7% | 250 / 97.7% |
| 2015-12-31 | division_merge | 283 | 76 | 76 / 26.9% | 276 / 97.5% | 109 / 38.5% | 109 / 38.5% | 109 / 38.5% | 276 / 97.5% | 275 / 97.2% | 275 / 97.2% |
| 2015-12-31 | primary | 249 | 63 | 63 / 25.3% | 243 / 97.6% | 94 / 37.8% | 94 / 37.8% | 94 / 37.8% | 243 / 97.6% | 242 / 97.2% | 242 / 97.2% |
| 2016-12-31 | division_merge | 295 | 77 | 77 / 26.1% | 287 / 97.3% | 108 / 36.6% | 108 / 36.6% | 108 / 36.6% | 287 / 97.3% | 285 / 96.6% | 285 / 96.6% |
| 2016-12-31 | primary | 267 | 68 | 68 / 25.5% | 260 / 97.4% | 98 / 36.7% | 98 / 36.7% | 98 / 36.7% | 260 / 97.4% | 258 / 96.6% | 258 / 96.6% |
| 2017-12-31 | division_merge | 301 | 83 | 83 / 27.6% | 294 / 97.7% | 117 / 38.9% | 117 / 38.9% | 117 / 38.9% | 294 / 97.7% | 291 / 96.7% | 291 / 96.7% |
| 2017-12-31 | primary | 265 | 68 | 68 / 25.7% | 258 / 97.4% | 101 / 38.1% | 101 / 38.1% | 101 / 38.1% | 258 / 97.4% | 255 / 96.2% | 255 / 96.2% |
| 2018-12-31 | division_merge | 300 | 85 | 85 / 28.3% | 294 / 98.0% | 118 / 39.3% | 118 / 39.3% | 118 / 39.3% | 294 / 98.0% | 289 / 96.3% | 289 / 96.3% |
| 2018-12-31 | primary | 275 | 73 | 73 / 26.5% | 269 / 97.8% | 106 / 38.5% | 106 / 38.5% | 106 / 38.5% | 269 / 97.8% | 264 / 96.0% | 264 / 96.0% |
| 2019-12-31 | division_merge | 388 | 113 | 113 / 29.1% | 381 / 98.2% | 165 / 42.5% | 165 / 42.5% | 165 / 42.5% | 381 / 98.2% | 371 / 95.6% | 371 / 95.6% |
| 2019-12-31 | primary | 356 | 103 | 103 / 28.9% | 349 / 98.0% | 150 / 42.1% | 150 / 42.1% | 150 / 42.1% | 349 / 98.0% | 339 / 95.2% | 339 / 95.2% |
| 2020-12-31 | division_merge | 396 | 114 | 114 / 28.8% | 390 / 98.5% | 167 / 42.2% | 167 / 42.2% | 167 / 42.2% | 390 / 98.5% | 375 / 94.7% | 375 / 94.7% |
| 2020-12-31 | primary | 362 | 103 | 103 / 28.5% | 356 / 98.3% | 151 / 41.7% | 151 / 41.7% | 151 / 41.7% | 356 / 98.3% | 342 / 94.5% | 342 / 94.5% |
| 2021-12-31 | division_merge | 393 | 123 | 122 / 31.0% | 388 / 98.7% | 171 / 43.5% | 171 / 43.5% | 171 / 43.5% | 388 / 98.7% | 373 / 94.9% | 373 / 94.9% |
| 2021-12-31 | primary | 360 | 111 | 111 / 30.8% | 355 / 98.6% | 155 / 43.1% | 155 / 43.1% | 155 / 43.1% | 355 / 98.6% | 341 / 94.7% | 341 / 94.7% |
| 2022-12-31 | division_merge | 400 | 123 | 122 / 30.5% | 394 / 98.5% | 171 / 42.8% | 171 / 42.8% | 171 / 42.8% | 394 / 98.5% | 378 / 94.5% | 378 / 94.5% |
| 2022-12-31 | primary | 365 | 110 | 110 / 30.1% | 359 / 98.4% | 154 / 42.2% | 154 / 42.2% | 154 / 42.2% | 359 / 98.4% | 344 / 94.2% | 344 / 94.2% |
| 2023-12-31 | division_merge | 410 | 130 | 130 / 31.7% | 404 / 98.5% | 181 / 44.1% | 181 / 44.1% | 181 / 44.1% | 404 / 98.5% | 389 / 94.9% | 389 / 94.9% |
| 2023-12-31 | primary | 366 | 114 | 114 / 31.1% | 360 / 98.4% | 159 / 43.4% | 159 / 43.4% | 159 / 43.4% | 360 / 98.4% | 345 / 94.3% | 345 / 94.3% |
| 2024-12-31 | division_merge | 412 | 135 | 135 / 32.8% | 406 / 98.5% | 187 / 45.4% | 187 / 45.4% | 187 / 45.4% | 406 / 98.5% | 389 / 94.4% | 389 / 94.4% |
| 2024-12-31 | primary | 366 | 116 | 116 / 31.7% | 360 / 98.4% | 161 / 44.0% | 161 / 44.0% | 161 / 44.0% | 360 / 98.4% | 344 / 94.0% | 344 / 94.0% |
| 2025-12-31 | division_merge | 414 | 144 | 144 / 34.8% | 410 / 99.0% | 195 / 47.1% | 195 / 47.1% | 195 / 47.1% | 410 / 99.0% | 392 / 94.7% | 392 / 94.7% |
| 2025-12-31 | primary | 366 | 124 | 124 / 33.9% | 362 / 98.9% | 168 / 45.9% | 168 / 45.9% | 168 / 45.9% | 362 / 98.9% | 346 / 94.5% | 346 / 94.5% |

R0 matches 28 of 30 fill-on Phase 4b counts. The remaining differences are 2021 division merge (-1), 2022 division merge (-1). The exact cause of the count differences is NOT VERIFIED by a dates-only projection.

## D4. Missing histories and retry

Cache-only replay found no files for the 10 unresolved symbols. Each belongs to an issuer in the union of comparison sets. The original Phase 4b exception type counts are NOT VERIFIED because the capture recorded aggregate errors only.

### Guarded single retry on missing histories

The retry retained no new series. Its exception counts describe this attempt.

| Retry result | Histories |
| --- | --- |
| YFInvalidPeriodError | 10 |

### Comparison-set exposure to the missing histories

Cells show affected comparison issuers / missing symbol histories.

| Formation | Primary on | Primary off | Division on | Division off |
| --- | --- | --- | --- | --- |
| 2011-12-31 | 3 / 7 | 3 / 7 | 4 / 8 | 4 / 8 |
| 2012-12-31 | 4 / 8 | 4 / 8 | 5 / 9 | 5 / 9 |
| 2013-12-31 | 4 / 8 | 4 / 8 | 5 / 9 | 5 / 9 |
| 2014-12-31 | 4 / 8 | 4 / 8 | 5 / 9 | 5 / 9 |
| 2015-12-31 | 4 / 8 | 4 / 8 | 5 / 9 | 5 / 9 |
| 2016-12-31 | 4 / 8 | 4 / 8 | 5 / 9 | 5 / 9 |
| 2017-12-31 | 4 / 8 | 4 / 8 | 5 / 9 | 5 / 9 |
| 2018-12-31 | 4 / 8 | 4 / 8 | 4 / 8 | 4 / 8 |
| 2019-12-31 | 4 / 8 | 4 / 8 | 5 / 9 | 5 / 9 |
| 2020-12-31 | 4 / 8 | 4 / 8 | 5 / 9 | 5 / 9 |
| 2021-12-31 | 4 / 8 | 4 / 8 | 5 / 9 | 5 / 9 |
| 2022-12-31 | 5 / 9 | 4 / 8 | 6 / 10 | 5 / 9 |
| 2023-12-31 | 5 / 9 | 4 / 8 | 6 / 10 | 5 / 9 |
| 2024-12-31 | 5 / 9 | 4 / 8 | 6 / 10 | 5 / 9 |
| 2025-12-31 | 5 / 9 | 4 / 8 | 6 / 10 | 5 / 9 |

## Tests

### make test

```text
Ran 75 tests in 6.934s
OK (skipped=16)
```

### Cached build and date-rule fixtures

```text
Ran 75 tests in 6.697s
OK
```

## Run note

Phase 4b2 ran on November 27, 2026, Pacific time. Elapsed time was approximately 6 minutes. Credit use is NOT VERIFIED because the workspace exposes no meter. The preregistration guard passed. Ten absent symbols were probed once through the guarded Yahoo client. No new French Data Library or SEC requests were made.

The diagnostic retained all existing histories and left the active rule unchanged. The inherited synthetic tests used invented fixtures in disposable directories. Rule adoption and the real backtest are NOT STARTED.
