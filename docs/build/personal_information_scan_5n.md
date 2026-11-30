# Tracked-file personal-information rescan

Snapshot `26ecd0332c06a6f3e0c37b7d55c69d208805917b` contains 319 tracked files before the scan and review reports were added. The scan uses the 5m patterns and counts repeated, case-insensitive matches. Files omitted from the table had zero matches. Git metadata and untracked files are outside this scan.

The longer-name column checks for one or more middle components. The domain column checks 2 distinct author email domains obtained from local commit metadata. The surname column includes name matches and repository handles. Other address formats and text in images are **NOT VERIFIED**.

| Tracked path | Email | Phone | Street | Full name | Longer name | Surname | Author email domain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `.github/workflows/pages.yml` | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| `DATA_NOTICE.md` | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| `LICENSE` | 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| `README.md` | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| `site/EXPORT_REPORT.md` | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| `site/PUSH_REPORT.md` | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| `site/preview/404.html` | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| `site/preview/companies.html` | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| `site/preview/index.html` | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| `site/preview/method.html` | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| `site/preview/results.html` | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| `site/src/site-config.json` | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| `src/pollution_screener/panel.py` | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `tests/test_backtest_loaders.py` | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `tests/test_backtest_lock.py` | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `tests/test_market_data_gate.py` | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | 3 | 0 | 1 | 1 | 0 | 22 | 0 |

## Classification

- `tests/test_backtest_loaders.py:37`, `tests/test_backtest_lock.py:20`, and `tests/test_market_data_gate.py:33` each contain a reserved-domain placeholder.
- `src/pollution_screener/panel.py:82` is a street-pattern false positive in an SQL expression.
- The full name appears in the license.
- All remaining surname matches are handles in repository or Pages URLs.

The removed text is absent from this snapshot. Earlier commits still contain their original text and author metadata.
