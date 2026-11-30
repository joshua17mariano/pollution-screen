# Phase 4b market data gate

This bundle contains aggregate market-input coverage and data-quality counts.

## Q1. Guard

The guard accepted local tag `prereg-lock-2026-11-27` at ancestor commit `bb2069c649179f6e3030970bbaaff0271aff4413`. The working and tagged lock and the existing manifest matched SHA-256 `b8b4e7a7cb39861ff0a17b60f725132b8f21cb21c73c3eff5148107c258672a3`. The tagged lock is at the repository root. The requested `docs/preregistration/lock.yaml` did not exist. [Guard check](phase_4b_guard.md) · [Lock](../../lock.yaml) · [Manifest](../../lock_manifest.json)

## Q2. Market input capture

### Yahoo request outcomes

The union of Phase 4a candidates comprises 486 issuers with a ticker. The pinned yfinance 1.8.0 client requested adjusted-close histories in paced batches, and the raw files and checksums stay private. Returned counts precede quality and filing-year checks. An empty response counts as a completed outcome.

| Scope | Live-attempted symbols | Live attempts | Returned | Empty | Errored | Unattempted |
| --- | --- | --- | --- | --- | --- | --- |
| 547 | 547 | 557 | 537 | 0 | 10 | 0 |

History remains NOT VERIFIED for 10 symbols. The live attempt totals preserve failures separately from empty responses.

### French Data Library capture

The private cache preserves exact ZIP bytes. Monthly fields were converted from percent to decimal in memory. [FF5 file](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_5_Factors_2x3_CSV.zip) · [Momentum file](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Momentum_Factor_CSV.zip)

| File | Observed status | Last-Modified | SHA-256 |
| --- | --- | --- | --- |
| FF5 | received | Tue, 27 Oct 2026 15:18:47 GMT | 17d7a575e71d6764a70ddec3f8d887756c0eebf3a60f64d6ba95d2adde3fed26 |
| Momentum | received | Tue, 27 Oct 2026 15:18:48 GMT | 27ed60e5b2caa9ea334a261cddfa864a9926f6bf45e9677c95dfd835c5abb315 |

## Q3. Data-quality counts

### Formation coverage and Phase 4a comparison

The ticker-candidate counts match Phase 4a in all 60 strata. Full-year coverage requires a usable December quote and all 12 holding months. An observed early end counts a series with a formation quote and a final January through November quote before the shared completed-price edge. The December-quote gap excludes unresolved candidates. Market columns in strata with unresolved candidates count observed or confirmed cases only. [Phase 4a benchmark](../../outputs/p2_survivorship_gap.csv)

| Formation | Grouping | Fill | Comparison set | Ticker | Phase 4a ticker / gap | Returned | December quote | Full holding year | Observed early end | No usable December | Unresolved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2011-12-31 | division_merge | Off | 262 | 185 | 185 / 77 | 185 | 28 | 28 | 0 | 230 | 4 |
| 2011-12-31 | division_merge | On | 262 | 185 | 185 / 77 | 185 | 28 | 28 | 0 | 230 | 4 |
| 2011-12-31 | primary | Off | 222 | 162 | 162 / 60 | 162 | 26 | 26 | 0 | 193 | 3 |
| 2011-12-31 | primary | On | 222 | 162 | 162 / 60 | 162 | 26 | 26 | 0 | 193 | 3 |
| 2012-12-31 | division_merge | Off | 380 | 262 | 262 / 118 | 262 | 55 | 55 | 0 | 320 | 5 |
| 2012-12-31 | division_merge | On | 380 | 262 | 262 / 118 | 262 | 55 | 55 | 0 | 320 | 5 |
| 2012-12-31 | primary | Off | 313 | 221 | 221 / 92 | 221 | 44 | 44 | 0 | 265 | 4 |
| 2012-12-31 | primary | On | 313 | 221 | 221 / 92 | 221 | 44 | 44 | 0 | 265 | 4 |
| 2013-12-31 | division_merge | Off | 385 | 272 | 272 / 113 | 272 | 63 | 63 | 0 | 317 | 5 |
| 2013-12-31 | division_merge | On | 385 | 272 | 272 / 113 | 272 | 63 | 63 | 0 | 317 | 5 |
| 2013-12-31 | primary | Off | 318 | 230 | 230 / 88 | 230 | 51 | 51 | 0 | 263 | 4 |
| 2013-12-31 | primary | On | 318 | 230 | 230 / 88 | 230 | 51 | 51 | 0 | 263 | 4 |
| 2014-12-31 | division_merge | Off | 390 | 284 | 284 / 106 | 284 | 70 | 70 | 0 | 315 | 5 |
| 2014-12-31 | division_merge | On | 390 | 284 | 284 / 106 | 284 | 70 | 70 | 0 | 315 | 5 |
| 2014-12-31 | primary | Off | 342 | 256 | 256 / 86 | 256 | 60 | 60 | 0 | 278 | 4 |
| 2014-12-31 | primary | On | 342 | 256 | 256 / 86 | 256 | 60 | 60 | 0 | 278 | 4 |
| 2015-12-31 | division_merge | Off | 385 | 283 | 283 / 102 | 283 | 76 | 76 | 0 | 304 | 5 |
| 2015-12-31 | division_merge | On | 385 | 283 | 283 / 102 | 283 | 76 | 76 | 0 | 304 | 5 |
| 2015-12-31 | primary | Off | 332 | 249 | 249 / 83 | 249 | 63 | 63 | 0 | 265 | 4 |
| 2015-12-31 | primary | On | 332 | 249 | 249 / 83 | 249 | 63 | 63 | 0 | 265 | 4 |
| 2016-12-31 | division_merge | Off | 385 | 295 | 295 / 90 | 295 | 77 | 77 | 0 | 303 | 5 |
| 2016-12-31 | division_merge | On | 385 | 295 | 295 / 90 | 295 | 77 | 77 | 0 | 303 | 5 |
| 2016-12-31 | primary | Off | 340 | 267 | 267 / 73 | 267 | 68 | 68 | 0 | 268 | 4 |
| 2016-12-31 | primary | On | 340 | 267 | 267 / 73 | 267 | 68 | 68 | 0 | 268 | 4 |
| 2017-12-31 | division_merge | Off | 375 | 301 | 301 / 74 | 301 | 83 | 83 | 0 | 287 | 5 |
| 2017-12-31 | division_merge | On | 375 | 301 | 301 / 74 | 301 | 83 | 83 | 0 | 287 | 5 |
| 2017-12-31 | primary | Off | 323 | 265 | 265 / 58 | 265 | 68 | 68 | 0 | 251 | 4 |
| 2017-12-31 | primary | On | 323 | 265 | 265 / 58 | 265 | 68 | 68 | 0 | 251 | 4 |
| 2018-12-31 | division_merge | Off | 365 | 300 | 300 / 65 | 300 | 85 | 85 | 0 | 276 | 4 |
| 2018-12-31 | division_merge | On | 365 | 300 | 300 / 65 | 300 | 85 | 85 | 0 | 276 | 4 |
| 2018-12-31 | primary | Off | 327 | 275 | 275 / 52 | 275 | 73 | 73 | 0 | 250 | 4 |
| 2018-12-31 | primary | On | 327 | 275 | 275 / 52 | 275 | 73 | 73 | 0 | 250 | 4 |
| 2019-12-31 | division_merge | Off | 458 | 388 | 388 / 70 | 388 | 113 | 113 | 0 | 340 | 5 |
| 2019-12-31 | division_merge | On | 458 | 388 | 388 / 70 | 388 | 113 | 113 | 0 | 340 | 5 |
| 2019-12-31 | primary | Off | 415 | 356 | 356 / 59 | 356 | 103 | 103 | 0 | 308 | 4 |
| 2019-12-31 | primary | On | 415 | 356 | 356 / 59 | 356 | 103 | 103 | 0 | 308 | 4 |
| 2020-12-31 | division_merge | Off | 459 | 396 | 396 / 63 | 396 | 114 | 114 | 0 | 340 | 5 |
| 2020-12-31 | division_merge | On | 459 | 396 | 396 / 63 | 396 | 114 | 114 | 0 | 340 | 5 |
| 2020-12-31 | primary | Off | 415 | 362 | 362 / 53 | 362 | 103 | 103 | 0 | 308 | 4 |
| 2020-12-31 | primary | On | 415 | 362 | 362 / 53 | 362 | 103 | 103 | 0 | 308 | 4 |
| 2021-12-31 | division_merge | Off | 445 | 393 | 393 / 52 | 393 | 123 | 123 | 0 | 317 | 5 |
| 2021-12-31 | division_merge | On | 445 | 393 | 393 / 52 | 393 | 123 | 123 | 0 | 317 | 5 |
| 2021-12-31 | primary | Off | 404 | 360 | 360 / 44 | 360 | 111 | 111 | 0 | 289 | 4 |
| 2021-12-31 | primary | On | 404 | 360 | 360 / 44 | 360 | 111 | 111 | 0 | 289 | 4 |
| 2022-12-31 | division_merge | Off | 418 | 371 | 371 / 47 | 371 | 115 | 115 | 0 | 298 | 5 |
| 2022-12-31 | division_merge | On | 449 | 400 | 400 / 49 | 400 | 123 | 123 | 0 | 320 | 6 |
| 2022-12-31 | primary | Off | 380 | 339 | 339 / 41 | 339 | 103 | 103 | 0 | 273 | 4 |
| 2022-12-31 | primary | On | 407 | 365 | 365 / 42 | 365 | 110 | 110 | 0 | 292 | 5 |
| 2023-12-31 | division_merge | Off | 406 | 374 | 374 / 32 | 374 | 119 | 119 | 0 | 282 | 5 |
| 2023-12-31 | division_merge | On | 443 | 410 | 410 / 33 | 410 | 130 | 130 | 0 | 307 | 6 |
| 2023-12-31 | primary | Off | 359 | 333 | 333 / 26 | 333 | 104 | 104 | 0 | 251 | 4 |
| 2023-12-31 | primary | On | 392 | 366 | 366 / 26 | 366 | 114 | 114 | 0 | 273 | 5 |
| 2024-12-31 | division_merge | Off | 431 | 405 | 405 / 26 | 405 | 133 | 133 | 0 | 294 | 5 |
| 2024-12-31 | division_merge | On | 438 | 412 | 412 / 26 | 412 | 135 | 135 | 0 | 298 | 6 |
| 2024-12-31 | primary | Off | 379 | 359 | 359 / 20 | 359 | 114 | 114 | 0 | 262 | 4 |
| 2024-12-31 | primary | On | 386 | 366 | 366 / 20 | 366 | 116 | 116 | 0 | 266 | 5 |
| 2025-12-31 | division_merge | Off | 401 | 382 | 382 / 19 | 382 | 131 | 0 | 0 | 266 | 5 |
| 2025-12-31 | division_merge | On | 434 | 414 | 414 / 20 | 414 | 144 | 0 | 0 | 285 | 6 |
| 2025-12-31 | primary | Off | 352 | 337 | 337 / 15 | 337 | 113 | 0 | 0 | 236 | 4 |
| 2025-12-31 | primary | On | 382 | 366 | 366 / 16 | 366 | 124 | 0 | 0 | 254 | 5 |

### Filing-year identity flags

The Phase 4a detector allows one calendar year on either side of the filing window. A flag is a review item. Historical ticker identity is NOT VERIFIED.

| Measure | Count |
| --- | --- |
| Returned symbols flagged on original 10-K year bounds | 332 |
| Distinct issuer-formations affected | 3,635 |
| Issuer-formation strata affected across groups and fill settings | 13,697 |

### Returned-series checks

The threshold check compares positive prices from consecutive completed months within each series. An interior gap spans more than one calendar month between usable quotes.

| Condition | Count |
| --- | --- |
| Returned series inspected | 537 |
| Series with duplicate source dates | 0 |
| Series with duplicate calendar months | 0 |
| Series with a nonpositive price | 1 |
| Series with an internal gap | 2 |
| Series with a consecutive-month move beyond either 80% threshold | 107 |
| Series with an increase beyond 80% | 107 |
| Series with a decrease beyond 80% | 5 |
| Flagged series-month observations across both directions | 206 |
| Flagged series-month observations above the upward threshold | 201 |
| Flagged series-month observations below the downward threshold | 5 |
| Distinct calendar months with at least one threshold flag | 114 |
| Series with adjusted close differing from close | 445 |

### Factor field checks

The threshold count measures months with any field beyond 50 percent in absolute value. The FF5 file includes RF.

| File | First month | Last month | Monthly rows | Missing fields | Months past absolute 50% |
| --- | --- | --- | --- | --- | --- |
| ff5 | 1963-07-01 | 2026-09-01 | 759 | 0 | 0 |
| momentum | 1927-01-01 | 2026-09-01 | 1,197 | 0 | 1 |

### Calendar overlap

The capture month is excluded from completed price coverage. A common price month has a usable quote for at least one identity-cleared issuer.

| Measure | Value |
| --- | --- |
| Formations checked | 15 |
| Formations with a complete factor holding year | 14 |
| Latest completed month with a usable adjusted close | 2026-10-01 |
| Last common month for FF5, momentum and usable prices | 2026-09-01 |
| Inclusive calendar months from January 2012 through the common endpoint | 177 |
| Overlap status | observed |

## Blocked hosts

No proxy denial was observed during the two provider captures.

## Tests

### make test

```text
Ran 70 tests in 6.296s
OK (skipped=16)
```

### Cached build and gate fixtures

```text
Ran 70 tests in 7.107s
OK
```

## Run note

Phase 4b ran on November 27, 2026, Pacific time. Elapsed time was approximately 20 minutes. Credit use is NOT VERIFIED because the workspace exposes no meter.

The market cache and SHA-256 manifests remain private and Git-ignored. The verified cache-only replay made zero live requests. The market data gate made no SEC requests and ran only single-series and coverage counts. The inherited synthetic tests used invented fixtures in disposable directories.

The real-data backtest, portfolio calculations and approval-dependent delisting-aware analysis are NOT STARTED.
