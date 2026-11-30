# Build 5b review

## Delivery

All five checkpoints completed on the local `main` branch of the standalone site. The research repository and its exports were read only. There is no Git remote. The Pages workflow is manual and has never run.

## Checks

| Check | Result |
| --- | --- |
| `npm run dev` | HTTP 200 for all four routes on the local Astro server. |
| `npm run build` | Passed. All four static pages generated. |
| `npm run check` | Passed. Astro and TypeScript reported zero errors, warnings or hints. |
| Base path | Full check passed with `SITE_BASE=/pollution-screen-site/`. |
| Export validation | All 13 exports passed Ajv schema validation. All 26 data and schema hashes matched the manifest. |
| Number consistency | 435 traced values and seven figure payloads matched frozen data. The company payload matched all 382 source records. The prior-study and amendment figures use separate, attributed reference metadata. |
| Wording and accessibility structure | Built text, single page headings, heading order, skip links, labels on native controls, and required footer passed. Names remain scoped to Companies. |
| External URL scan | Passed across built HTML, CSS, and JS. Static exceptions are approved outbound anchors and standard XML namespaces in the chart library. Copied company source URLs are validated as anchor targets. |
| Result data isolation | Only compact headline variants and chart fields were embedded. The Companies page alone embeds card records. |
| Screenshots and browser keyboard testing | **NOT VERIFIED**. The managed preview relay timed out twice. The installed Chromium failed both the setuid sandbox and user-namespace sandbox checks. No browser tooling was installed, and no screenshot files were created. |

### Impeccable

Ran `npx impeccable detect src dist` after fixing two cramped-padding findings. The final scan returned exit code 2 and these three findings. No ignores were added.

| Page | Finding | Waiver |
| --- | --- | --- |
| Overview | Oversized h1 | The specified research question and heading scale are both required by the brief. |
| Companies | Low contrast | The static detector paired light-theme ink with the dark-theme panel. Same-theme ink/panel ratios are 16.74:1 and 14.61:1. |
| Method and data | Low contrast | Same mixed-theme static detector finding. |

### Page weight

Byte counts are gzip sizes for linked JS, CSS and modern WOFF2 font assets. Font bytes count every available linked face, so they are an upper bound for individual visits. Embedded data is measured uncompressed and is included in the HTML column.

| Page | JS | CSS | Fonts | Code total | Embedded data | HTML |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Overview | 93,381 | 2,593 | 82,516 | 178,490 | 166 | 9,384 |
| Results | 93,381 | 2,515 | 82,516 | 178,412 | 26,732 | 97,906 |
| Companies | 2,686 | 2,916 | 82,516 | 88,118 | 422,804 | 431,178 |
| Method and data | 0 | 2,961 | 82,516 | 85,477 | 0 | 16,197 |

Every page is under the 350 KB code target. Results is under 150 KB even when counting its complete HTML with all embedded figure data and tables.

### Contrast ratios

| CSS token pair | Light | Dark |
| --- | ---: | ---: |
| Ink on paper | 18.42:1 | 15.87:1 |
| Secondary ink on paper | 8.86:1 | 9.42:1 |
| Accent on paper | 5.77:1 | 5.05:1 |
| Focus on paper | 8.86:1 | 8.26:1 |
| Ink on panel | 16.74:1 | 14.61:1 |
| Paper on ink | 18.42:1 | 15.87:1 |
| Rule on paper | 1.67:1 | 1.72:1 |

Rules are decorative separators. Text, focus, and selected-control pairs meet their respective contrast thresholds. Native selects, checkbox, disclosure controls, and detail buttons have explicit labels. Keyboard interaction remains **NOT VERIFIED** in a browser.

## Files

- `DESIGN.md`, `PROGRESS.md`, `README.md`, and this review
- `astro.config.mjs`, `tsconfig.json`, `package.json`, and `package-lock.json`
- `src/pages/` for Overview, Results, Companies, and Method and data
- `src/layouts/Site.astro`, `src/components/`, and `src/styles/site.css`
- `src/lib/` for number formatting, compact chart payloads, Observable Plot, and directory controls
- `src/data/` for the copied exports and schemas, with their full inventory in `MANIFEST.json`
- `src/context/research.json` for prior-work and amendment references
- `src/site-config.json` for publication-facing site settings
- `scripts/` for copying, verification, output scanning, and contrast
- `.github/workflows/pages.yml` for a manual GitHub Pages build
- Local static output in `dist/`, ignored by Git

## Placeholders and run note

`siteName`, `contactOrReportUrl`, and `repositoryUrl` are unset and each produces a build warning. The wordmark uses its design default. Unset outbound links are omitted. The report link directs visitors to the page's reporting guidance.

Elapsed work was approximately 14 minutes. Credit usage is **NOT VERIFIED**. Cloud deployment and repository publication are **NOT STARTED**.
