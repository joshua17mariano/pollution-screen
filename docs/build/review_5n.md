# Build 5n review

- Replaced both author tables with counts only and recorded the investigator's acceptance of the commit metadata. Every other section of the readiness report is unchanged. Removed the extra full-name mention from the 5l review.
- The three test hits are reserved-domain placeholders. The street hit is a false positive in an SQL expression. The tests and analysis code required no edits. [Line-by-line classification](personal_information_scan_5n.md#classification)
- The rescan covered 319 tracked files. It found three placeholder email matches, zero formatted-phone matches, one street false positive, one full name in the license, zero longer-name matches, and zero author email-domain matches. The other 21 surname matches are handles in repository or Pages URLs. [Per-file counts](personal_information_scan_5n.md)
- `make test` ran 109 tests with 93 passes and 16 skips. `npm run check`, all 10 site unit tests, and the production and offline link checks passed.
- Git verified `origin/work` at `052b7fa58b6be2065279a281aa390d25dee62360` before this review commit. Remote `main`, both preregistration tags, and repository settings were unchanged.

**NOT VERIFIED** Address formats outside the scan patterns and text embedded in images. Earlier commits still contain the original report text and author metadata. The redactions apply to the current tracked files.
