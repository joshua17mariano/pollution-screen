# Build 5h review

## Missing-symbol diagnostic

| Reason among the 19 cards | Count | Code path |
| --- | ---: | --- |
| No ticker candidate rows | 16 | The cached submissions ticker arrays were empty and the snapshot supplied no candidate. The master had only its null left-join row. |
| Non-national or missing exchange only | 2 | Both had OTC listings only, which the cards exclude. |
| Conflict flag | 0 | The card projection removes symbols claimed by multiple issuers. |
| Another rule | 0 | No other rule excluded a card. |
| Cached SEC symbol and national exchange unused | 1 | The submissions NYSE pair reached the master, but the cards used only its null snapshot flag. |
| Other | 0 | All 19 were classified. |

## Card and site checks

The card-only fallback uses the cached SEC submissions exchange when the snapshot flag
is missing and the submissions exchange is on the configured national list. Explicit
non-national flags and conflicts still exclude symbols. Research commit `d8796b0`
restored one missing symbol and added a second symbol to one already-matched card.
The resulting status counts are 337 one symbol, 27 several symbols, 18 none found,
and zero symbol conflicts. Comparison against 5g confirmed that only ticker fields
changed. Live listings remain **NOT VERIFIED**.

- Research `make site-data` and `make test` passed. The latter had 16 build-dependent skips. With replay fixtures, `make test-build` passed all 104 tests.
- Site build, checks, all 10 unit tests and the preview rebuild passed. Chromium confirmed the short table text, tooltip, unchanged detail wording and at most two header lines.
- Impeccable exited 2 with the existing oversized Overview heading and two mixed-theme contrast findings. No ignores were added.
- The fresh safety scan found zero matches across 462 research Git blobs. Four archives were refreshed and verified. [Export report](EXPORT_REPORT.md)

## Screenshots

- [Food industry table](docs/screens/companies-1280-food-5h.png)
- [Petroleum refining detail](docs/screens/companies-1280-petroleum-detail-5h.png)

Chromium used the local-only preview. Direct `file://` viewing remains **NOT VERIFIED** under its managed policy. Nothing was pushed or deployed.

## Push readiness

- Research dry run exited 0 and reported `[new branch] work -> work`. No push was made.
- `gh auth status` showed a logged-in account. Origin visibility is **NOT VERIFIED**. The unauthenticated API tunnel was denied, and the unauthenticated GitHub page returned 404.
- Local `origin/main` is `fa6a8d093e05e68c35e576d25f9c7b0e313faf22`. Research `work` is 83 commits ahead and zero behind.
- Research tags are `prereg-A1-2026-11-27` and `prereg-lock-2026-11-27`. The site had 30 commits at the check, with no remote or tags. The two reporting commits bring it to 32.
