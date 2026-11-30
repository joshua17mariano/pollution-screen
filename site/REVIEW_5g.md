# Build 5g review

## Ticker coverage

The cards use the cached SEC submissions and exchange snapshot through the existing
security master. The export keeps up to four distinct national-exchange symbols
per issuer in alphabetical order. It drops conflicted symbols and records the
conflict in the status. The legacy ticker is populated when exactly one symbol is shown.

| Symbols shown | Cards | Ticker status | Cards |
| --- | ---: | --- | ---: |
| Zero | 19 | None found | 19 |
| One | 337 | One symbol | 337 |
| Two or more | 26 | Several symbols | 26 |
| | | Symbol conflict | 0 |

Research commit `02c604e` is on `work`. A fixture covers conflict removal because
none occurred in the cached cards. The regression test matched all other fields
across the 382 cards against build 5a3, excluding the ticker and display fields.
No locked outputs or signals changed. No market data was used and no data-source
requests were made.

## Verification

- Research `make site-data` passed. `make test` completed with 16 build-dependent
  skips, and `make test-build` with replay fixtures passed all 103 tests.
- Site build, checks, all 10 unit tests, and standalone preview rebuild passed.
  The data manifest was refreshed and all 13 copied exports validated.
- Chromium verified comma-separated symbols in the table and detail, search by an
  alternate symbol, and consistent “not shown” wording on mobile. It ran on the
  loopback preview with outside requests blocked.
- Impeccable exited 2 with three existing findings. The static scan flagged the
  Overview h1 and reported mixed-theme contrast on Companies and Method and data.
  No ignores were added.

## Screenshots

- `docs/screens/companies-1280-food-tickers.png` (293,484 bytes)
- `docs/screens/companies-390-symbol-not-shown.png` (102,285 bytes)

Live listing changes since the cached snapshot were **NOT VERIFIED**. Direct
`file://` viewing under managed Chromium also remains **NOT VERIFIED** due to
its navigation policy. Nothing was pushed or deployed.
