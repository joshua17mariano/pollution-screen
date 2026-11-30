# Build 5j review

## SEC refresh

The one authorized replacement request returned HTTP 200. The raw bytes were saved
in the private ignored cache, renamed, hashed, and recorded with the response and
retrieval metadata before parsing. The response Last-Modified was
`Mon, 23 Nov 2026 15:08:10 GMT`. Retrieval was `2026-11-30T08:25:38+00:00`.
The published provenance records both and the SHA-256. The raw file was not committed.

| Fallback outcome | Cards |
| --- | ---: |
| Gained a national-exchange symbol | 0 |
| Still have no symbol | 18 |
| Listed only on a non-national exchange | 2 |
| Absent from the refreshed file | 16 |

Only ticker fields changed in the cards compared with 5h. Each symbol has an aligned
source entry. The displayed symbols comprise 403 from the snapshot, two from cached
SEC submissions, and zero from the refresh. The fallback leaves matched cards
untouched and excludes symbols claimed by multiple issuers. Research commit `31a1230`.

## Verification

- `make site-data` and `make test` passed. With cached replay fixtures, all 106 research tests passed.
- Site build, checks, 10 unit tests and the preview rebuild passed. Chromium verified the new Method source row and captured the first detail in the selected industry. [Screenshot](docs/screens/companies-1280-petroleum-detail-5j.png)
- The fresh safety scan found zero matches in 473 research Git blobs. Both bundles and both ZIPs were refreshed and verified. [Export report](EXPORT_REPORT.md)

The SEC file’s reuse terms and live listing status outside the cached evidence are
**NOT VERIFIED**. Direct `file://` viewing in managed Chromium remains **NOT VERIFIED**.
No other external requests were made after the authorized replacement. Nothing was
pushed or deployed.
