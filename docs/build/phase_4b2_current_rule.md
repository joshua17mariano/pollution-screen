# Current filing-year rule

The rule applies to the full Yahoo history, including dates before the study window. It uses the first and last usable monthly quote dates and the issuer's earliest and latest original 10-K calendar years. The earliest filing of any form is a diagnostic input only.

With first and last quote years F and L and original 10-K bounds A and B, the code flags `F < A - 1`, `L > B + 1`, `L < A - 1` or `F > B + 1`. The comparisons are strict. Missing original 10-K bounds produce NOT VERIFIED. The current rule and its treatment of candidate collisions remain in place. [Detector](../../src/pollution_screener/backtest/security.py)

The completed SEC loader reads the recent block and every referenced older page. It stops if a referenced page is missing. The diagnostic checks the archive hash and independently checks filing dates and paginated coverage for all in-scope issuers. Completeness applies to the cached archive. Earlier filings absent from the archive are NOT VERIFIED. [Loader](../../src/pollution_screener/loaders.py)
