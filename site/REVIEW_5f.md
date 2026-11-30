# Build 5f review

## Changes

- All six detail groups already rendered. The former sticky height limit and inner scrollbar hid the lower groups. The panel now follows normal page scrolling on desktop and stays below the selected row on mobile.
- Company and ticker columns have dedicated space. Missing tickers show “none.” Each percentile heading wraps only between words. The desktop detail column tops out at 340 px.
- Same-plant changes at or beyond the two limits show the requested capped wording. Detail retains the uncapped percentage at one decimal place.
- The Industry control shows the full selected label with wrapping and keeps all four controls in one row at 1280 px. It retains the native keyboard-operated select.
- Results uses two decimals for Holm-adjusted p-values in the caption, note, table and chart tooltip.

## Robustness labels

- Primary rules without the fill
- Sort companies into fifths
- Use total releases
- Start parent matching at the first filing
- Require longer same-plant reporting history
- Merge industry divisions
- Require at least one pound reported
- Exclude gram records
- 90-day enforcement lag
- 2012 to 2018 only
- 2019 to 2026 only
- From the 2017 formation on
- Require at least three plants
- Limit Form A share to 25%
- Add a momentum factor
- No date-based price hold-out
- Exclude stocks with price moves over 80%

## Checks

- `npm run build`, `npm run check`, all 8 unit tests, and `npm run preview:build` passed.
- Chromium checked all six groups, including a record with unavailable same-plant change, column widths, the longest industry label, positive enforcement counts, capped and uncapped percentages, and the rendered Results wording.
- Impeccable exited 2 with the same three findings as 5e. The static estimate still flags the Overview h1. Companies and Method retain mixed-theme contrast findings. Same-theme ink-on-panel ratios remain 16.74:1 and 14.61:1. No ignores were added.

## Screenshots

| File in `docs/screens/` | View |
| --- | --- |
| `companies-1280-industry-full-detail.png` | First industry with all six detail groups |
| `companies-1280-enforcement-detail.png` | Detail with a positive enforcement count |
| `companies-1280-capped-change-detail.png` | Capped change and its uncapped percentage |
| `companies-390-inline-detail.png` | Detail below the selected row with unavailable change |
| `results-1280-light.png` | Full Results page |

The screenshots use Chromium with local-only preview routing. Direct `file://` viewing remains **NOT VERIFIED** in managed Chromium, where policy previously blocked navigation. The research repository and data exports were unchanged. Nothing was pushed or deployed.
