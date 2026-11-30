# Build 5c review

## Standalone preview

Open `preview/index.html` with a browser that permits local HTML files. The four
pages link to one another and include their styles, scripts, fonts, and data.

| File | Bytes |
| --- | ---: |
| `preview/companies.html` | 684,359 |
| `preview/index.html` | 531,968 |
| `preview/method.html` | 259,550 |
| `preview/results.html` | 620,314 |
| **Total** | **2,096,191** |

The preview is in Git because its size is below the 8 MB threshold.

## Screenshots

Chromium captured the final preview files in headless mode with `--no-sandbox`.
All internet requests were blocked. The browser used the permitted localhost address
to load the exact standalone files. Static pages are full length. The robustness
screenshot shows the selected section in the viewport.

| File | Bytes |
| --- | ---: |
| `docs/screens/companies-1280-industry-detail.png` | 283,896 |
| `docs/screens/companies-1280-light.png` | 213,821 |
| `docs/screens/companies-390-light.png` | 162,485 |
| `docs/screens/method-1280-light.png` | 533,169 |
| `docs/screens/method-390-light.png` | 480,463 |
| `docs/screens/overview-1280-dark.png` | 208,456 |
| `docs/screens/overview-1280-light.png` | 180,639 |
| `docs/screens/overview-390-light.png` | 167,725 |
| `docs/screens/results-1280-dark.png` | 303,294 |
| `docs/screens/results-1280-light.png` | 268,370 |
| `docs/screens/results-1280-robustness.png` | 54,297 |
| `docs/screens/results-390-light.png` | 222,988 |

Chromium rendered the charts and embedded fonts. Keyboard input changed the industry
filter, opened a company detail, toggled the blank-parent fill, and narrowed the
robustness view by scenario family.

Direct `file://` rendering is **NOT VERIFIED** in managed Chromium. Navigation
returned `net::ERR_BLOCKED_BY_ADMINISTRATOR` under its URL policy. The policy was
left in place. No tools were installed.

## Heading and detector

The Overview h1 uses Newsreader at `clamp(2rem, 4vw, 2.75rem)` with line height
`1.12`. Chromium measured 32 px at 390 px and 44 px at 1280 px. Each theme now
declares its own `color-scheme`.

`npx impeccable detect src dist` still returned exit code 2 with three findings.

- Overview still reports `oversized-h1` with the same 176 px estimate as before.
  The requested scale is present in the built CSS and the rendered heading was measured.
- Companies and Method and data still report mixed-theme contrast findings. The
  static detector paired light ink with the dark panel despite the separate theme
  declarations. Actual ink-on-panel token ratios are 16.74:1 in light and 14.61:1
  in dark. No ignores were added.

## Checks

- `npm run build` and `npm run check` passed. All 13 copied exports validated.
  The build checked 435 displayed values and seven figure inputs.
- `npm run preview:build` reproduced the committed HTML and left every file in
  `dist/` unchanged, verified by SHA-256.
- The preview URL scan found HTTP(S) strings only in outbound anchors and standard
  XML namespaces. Company source link targets are decoded only for links.
- There are four local checkpoints. No research files changed, and nothing was pushed
  or deployed.
