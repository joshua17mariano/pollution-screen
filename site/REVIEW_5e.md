# Build 5e review

## Changes

- The research export preserves lowercase possessives. The scan found **0 of 382**
  display names with an apostrophe immediately followed by a capital letter.
  One display name changed. Research commit `91ff2ab` is on `work`. Locked outputs
  and all other export values were unchanged. The site data copy and manifest were refreshed.
- Overview separates the headline accent from the two comparison numbers and labels the
  reference as investigator arithmetic. Interval charts use half-point ticks at wide
  widths and one-point ticks on narrow screens, with the axis title on a separate line.
- Results updates the passing count with both controls, names the comparisons, and leaves
  headroom above the placebo histogram.
- Companies shows 25 rows per page, highlights the selection, and presents grouped details.
  The detail sits beside the table on wide screens and follows the selected row on mobile.
  Same-plant change uses the glossary’s natural-log definition and labels both windows.

## Checks

- Research `make site-data` passed. `make test` completed with 16 build-dependent skips.
  `make test-build` with the replay fixtures ran all **100 tests** and passed.
- Site `npm run build`, `npm run check`, and all **7 unit tests** passed. The checks
  verified 13 copied exports, 435 displayed values, seven figure inputs, wording,
  external URLs, and contrast tokens. The standalone preview was rebuilt and passed its URL scan.
- Chromium verified the fill-off caption and scenario filter, 25-row pagination, sort
  direction, selected-row highlight, unclipped wide table, sticky desktop detail, inline
  mobile detail, and unavailable same-plant state.
- Impeccable returned exit code 2 with the same three findings as 5c. The static scan
  estimates the Overview h1 at 176 px. Companies and Method each retain a mixed-theme
  contrast finding, where the static scan pairs light ink with the dark panel.
  Same-theme ink-on-panel ratios are 16.74:1 and 14.61:1. No ignores were added.

## Screenshots

Headless Chromium captured the standalone preview over permitted localhost with
internet requests blocked.

| File under `docs/screens/` | Bytes |
| --- | ---: |
| `companies-1280-industry-detail.png` | 331,143 |
| `companies-1280-light.png` | 311,642 |
| `companies-1280-same-plant-unavailable.png` | 218,214 |
| `companies-390-light.png` | 412,148 |
| `method-1280-light.png` | 533,169 |
| `method-390-light.png` | 480,282 |
| `overview-1280-dark.png` | 218,077 |
| `overview-1280-light.png` | 188,511 |
| `overview-390-light.png` | 174,222 |
| `results-1280-dark.png` | 322,831 |
| `results-1280-light.png` | 284,879 |
| `results-1280-robustness.png` | 53,697 |
| `results-390-light.png` | 241,137 |

Direct `file://` viewing in managed Chromium remains **NOT VERIFIED**. Its URL
policy blocked file navigation in 5c. No tools were installed. All commits are local,
and nothing was pushed or deployed.
