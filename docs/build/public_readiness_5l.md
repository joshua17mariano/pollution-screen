# Public readiness, build 5l

Tracked-file snapshot `6afda29553f0b5f1c8df618ed3f7dfb8a6e4af26` on `work` includes the 5l documentation and audit manifest. The readiness and review reports were written afterward.
Byte counts use Git blob sizes and count each tracked path once. Root-level files are grouped together.

## Tracked files and bytes

| Top-level directory | Files | Bytes |
| --- | --- | --- |
| (root files) | 9 | 30,833 |
| `.github/` | 1 | 916 |
| `config/` | 3 | 103,092 |
| `docs/` | 24 | 338,097 |
| `exports/` | 26 | 1,648,847 |
| `ledger/` | 2 | 41,675 |
| `outputs/` | 67 | 5,936,345 |
| `scripts/` | 2 | 8,352 |
| `site/` | 107 | 10,112,996 |
| `src/` | 49 | 307,226 |
| `tests/` | 23 | 98,766 |
| **Total** | 313 | 18,627,145 |

## CIK-like matches outside the frozen site export and site

This byte scan counts runs of exactly ten ASCII digits and case-insensitive CIK words bounded by non-alphanumeric characters, including in field names. Matches are indicators and may be unrelated to SEC identifiers. The table shows paths and counts only.

| Path | Ten-digit runs | CIK words |
| --- | --- | --- |
| `README.md` | 2 | 0 |
| `config/issuer_pool.csv` | 4,907 | 1 |
| `docs/audit_manifest.csv` | 27 | 4 |
| `docs/build/README_build.md` | 0 | 1 |
| `docs/build/ambiguity_report.md` | 0 | 1 |
| `docs/build/companyfacts_gaps.md` | 0 | 2 |
| `docs/build/data_dictionary.md` | 0 | 66 |
| `docs/build/push_report_5i2.md` | 1 | 0 |
| `docs/build/reconciliation.md` | 0 | 3 |
| `docs/build/review_bundle.md` | 0 | 3 |
| `docs/build/review_bundle_3b.md` | 10 | 2 |
| `docs/build/review_bundle_3c.md` | 0 | 1 |
| `docs/build/review_bundle_4c.md` | 2 | 0 |
| `docs/build/review_bundle_5a.md` | 2 | 1 |
| `docs/build/review_bundle_5a2.md` | 2 | 0 |
| `docs/build/review_bundle_s4.md` | 2 | 0 |
| `ledger/alias_ledger.csv` | 15 | 1 |
| `ledger/fuzzy_candidates_unapproved.csv` | 1,099 | 1 |
| `lock.yaml` | 0 | 1 |
| `outputs/ambiguity_dropped_issuers.csv` | 16 | 1 |
| `outputs/ambiguity_parent_candidates.csv` | 42 | 1 |
| `outputs/analysis_4c/run_manifest.json` | 2 | 0 |
| `outputs/companyfacts_gaps.csv` | 600 | 1 |
| `outputs/companyfacts_issuer_year_coverage.csv` | 8,211 | 1 |
| `outputs/companyfacts_requests.csv` | 28 | 1 |
| `outputs/issuer_year.csv` | 19,423 | 1 |
| `outputs/link_summary.csv` | 4 | 0 |
| `outputs/load_manifest.csv` | 2 | 0 |
| `outputs/panel_scenarios.csv` | 1 | 0 |
| `outputs/s1_currency_coverage.csv` | 3 | 0 |
| `outputs/s3_m3_coverage.csv` | 15 | 0 |
| `outputs/s3_m3_first_100.csv` | 1 | 0 |
| `outputs/s4_m3_sign_persistence.csv` | 14 | 0 |
| `outputs/signal_m2.csv` | 5,318 | 1 |
| `outputs/signal_m3.csv` | 3,366 | 1 |
| `outputs/signal_m4.csv` | 10,638 | 1 |
| `outputs/unrecognized_tri_units.csv` | 2 | 0 |
| `scripts/diagnose_market_identity.py` | 0 | 1 |
| `scripts/load_real_market_data.py` | 0 | 7 |
| `src/pollution_screener/__main__.py` | 0 | 1 |
| `src/pollution_screener/altman.py` | 0 | 5 |
| `src/pollution_screener/backtest/events.py` | 0 | 4 |
| `src/pollution_screener/backtest/identity_calibration.py` | 0 | 26 |
| `src/pollution_screener/backtest/identity_dates.py` | 0 | 7 |
| `src/pollution_screener/backtest/identity_retry.py` | 0 | 3 |
| `src/pollution_screener/backtest/locked_inputs.py` | 0 | 10 |
| `src/pollution_screener/backtest/locked_stages.py` | 0 | 16 |
| `src/pollution_screener/backtest/market_quality.py` | 0 | 11 |
| `src/pollution_screener/backtest/placebo.py` | 0 | 4 |
| `src/pollution_screener/backtest/portfolio.py` | 0 | 10 |
| `src/pollution_screener/backtest/prices.py` | 0 | 6 |
| `src/pollution_screener/backtest/security.py` | 0 | 5 |
| `src/pollution_screener/backtest/synthetic.py` | 0 | 2 |
| `src/pollution_screener/backtest/universe.py` | 0 | 13 |
| `src/pollution_screener/diagnostics.py` | 0 | 22 |
| `src/pollution_screener/financial.py` | 0 | 30 |
| `src/pollution_screener/links.py` | 0 | 31 |
| `src/pollution_screener/loaders.py` | 0 | 35 |
| `src/pollution_screener/panel.py` | 0 | 19 |
| `src/pollution_screener/pounds.py` | 0 | 8 |
| `src/pollution_screener/review.py` | 0 | 17 |
| `src/pollution_screener/scoring.py` | 0 | 14 |
| `src/pollution_screener/signals.py` | 0 | 27 |
| `src/pollution_screener/site_cards.py` | 0 | 35 |
| `src/pollution_screener/site_ticker_refresh.py` | 0 | 3 |
| `src/pollution_screener/site_validation.py` | 0 | 2 |
| `src/pollution_screener/survivorship.py` | 0 | 33 |
| `src/pollution_screener/tickers.py` | 0 | 12 |
| `tests/fixtures/alias_ledger.csv` | 2 | 1 |
| `tests/fixtures/f6_output_hashes.json` | 3 | 0 |
| `tests/fixtures/links.sql` | 6 | 3 |
| `tests/test_backtest_engine.py` | 0 | 1 |
| `tests/test_build_outputs.py` | 0 | 10 |
| `tests/test_financial.py` | 0 | 14 |
| `tests/test_links.py` | 8 | 1 |
| `tests/test_locked_analysis.py` | 1 | 2 |
| `tests/test_market_data_gate.py` | 0 | 1 |
| `tests/test_refinements.py` | 0 | 9 |
| `tests/test_review.py` | 0 | 9 |
| `tests/test_signals.py` | 0 | 6 |
| `tests/test_site_data.py` | 1 | 10 |

## Tracked files over 1 MB

Threshold is strictly greater than 1,000,000 bytes.

| Path | Bytes |
| --- | --- |
| `outputs/issuer_year.csv` | 1,951,357 |
| `outputs/signal_m4.csv` | 1,367,720 |

## Paths containing private-data words

This checks delimited words in paths, including simple plurals, case-insensitively. The words are review indicators.

No matches.

## Commit author metadata

96 distinct commits reachable from local refs at scan time (`git log --all`). Names and emails are the author fields stored in Git. Counts are independent and omit committer fields.

| Author name | Commits |
| --- | --- |
| `Joshua Alexander Gomez Mariano` | 93 |
| `joshua17mariano` | 3 |

| Author email | Commits |
| --- | --- |
| `joshua17.mariano@gmail.com` | 3 |
| `joshua_mariano@berkeley.edu` | 93 |

## Scope and remaining review

Earlier safety scans checked Git history for credential patterns and large raw-data files. The pre-site-copy research scan and the scan of added site files are recorded separately. Obfuscated secrets are **NOT VERIFIED**. [Research history scan](../../site/EXPORT_REPORT.md) · [Site copy scan](push_report_5i2.md)

The audit files remain outside Git. The tracked [audit manifest](../audit_manifest.csv) exposes their relative paths, sizes, and checksums. Review those paths and the author metadata before a public launch.
