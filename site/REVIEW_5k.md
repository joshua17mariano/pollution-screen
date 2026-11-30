# Build 5k review

- The site uses the planned repository and Pages URLs. Reporting links appear in the Companies section, company details, and footer. The ticker table and details explain missing symbols.
- Method shows source vintages from the frozen provenance export, plus the date of the site build. All five pages have unique metadata, Open Graph text, and a local favicon. The static build includes a 404 page and permissive robots.txt.
- The Pages workflow now lives at the repository root and runs only on manual dispatch. All four action versions match the prior workflow. Pages and the workflow were left inactive for this build.
- Git accepts site sources without a forced add and ignores the four local build paths. The audit fingerprint matched before and after across 447 files and 971,832,377 bytes. Frozen research and site data were unchanged.

## Checks

- Production build and `npm run check` passed with no placeholder warnings. The wording lint, external URL scan, schema and hash checks, and contrast checks passed. An alternate `SITE_BASE` build also passed.
- Site unit tests passed (10). Research `make test` ran 106 tests with 90 passing and 16 skipped.
- Production output contained 38 valid internal links and 28 asset references across five pages. Standalone previews contained 38 valid internal links and 55 embedded asset references across five pages.
- Chromium exercised the production subpath and the standalone previews over loopback with external requests blocked. The checks covered charts, the robustness toggle, the industry filter, company detail and report links, the vintages table, and the 404 return link.
- Impeccable reported four flat-type-hierarchy findings in `dist` because it could not resolve the production-prefixed stylesheets. A supplemental scan of the inlined previews reported two mixed-theme contrast findings and a 176 px Overview heading finding. The theme-specific contrast checks passed and Chromium measured the Overview heading at 44 px at desktop width. No detector ignores were added.

## Screenshots

- [Companies, Petroleum refining with a symbol missing](docs/screens/companies-1280-petroleum-no-symbol-5k.png) (1280 px, 179,177 bytes)
- [Method, data vintages](docs/screens/method-1280-data-vintages-5k.png) (1280 px, 98,690 bytes)
- [404 page](docs/screens/404-390-5k.png) (390 px, 40,152 bytes)

## Push and limitations

- `origin/work` was verified at the launch build commit `de20df4294ebdd67dabba71287a4f0fccc07439e`. Remote `main` and both preregistration tags matched their pre-push IDs.
- **NOT VERIFIED** Direct `file://` rendering in this Chromium environment. Navigation returned `net::ERR_BLOCKED_BY_ADMINISTRATOR`. The byte-identical previews passed over loopback.
- **NOT VERIFIED** The renamed public repository, issue URL, live Pages deployment, and domain-root robots policy. The workflow was not dispatched and repository settings were untouched.
