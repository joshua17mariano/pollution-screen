# Design system: Pollution Screen

## Overview
Evidence first. An editorial front door (Overview, Method) and notebook-style evidence pages (Results, Companies). The tone is calm, precise, and honest about uncertainty. The headline result is a statistical range, not a verdict, so every number sits beside its range and its limits. References for the feel: The Pudding and Reuters Graphics for restraint (a narrow reading column, charts annotated directly), Our World in Data for evidence density (sources and methods visible). No marketing language, no decorative effects.

## Colors
Light theme, with a dark counterpart. Define as CSS custom properties on :root and redefine under prefers-color-scheme: dark. Declare the matching color scheme in each theme.
- --paper: #FFFFFF (dark #101216)
- --ink: #141414 (dark #ECECEC)
- --ink-2: #4A4A4A (dark #B4B8BF) secondary text
- --rule: #C8C8C8 (dark #3A3D44) hairlines
- --panel: #F3F4F6 (dark #181B20) quiet fill for tables only, never nested
- --accent: #B8391A (dark #E2573A) the estimate marker, the reference line, key numbers
- --focus: #0F4C81 (dark #7FB0E6) focus rings
Contrast: ink on paper about 17 to 1, ink-2 on paper about 8.9 to 1, accent on paper about 5.8 to 1 (accent text only at 18px or larger, or bold). Never gray text on a colored fill. Meaning is never carried by color alone: the tolerance is a dashed line with a label, the reference is a solid accent line with a label, the estimate is a marker with a value label.

## Typography
Self-host all fonts (fontsource packages), no external font requests.
- Headings: Newsreader 500. h1 clamp(2rem, 4vw, 2.75rem) with line height 1.12, h2 1.75rem, h3 1.25rem. No italic accents in headings.
- Body and interface: Public Sans 400 and 600, 17px on desktop and 16px on mobile, line height 1.55, measure up to 68 characters.
- Numbers and tables: IBM Plex Mono 400 and 500 with tabular figures, numerals right-aligned.
- Sentence case everywhere.

## Layout and spacing
Reading column 680px, figure width up to 1040px, 12-column grid for notebook pages with 24px gutters. Spacing scale 4, 8, 12, 16, 24, 32, 48, 72px; 72px between sections. Hairline 1px rules. Radius 0 for tables and figures, 2px for inputs. No cards inside cards, no pill shapes, no shadows, no gradients, no icon tiles above headings.

## Components
- Header: a text wordmark on the left, four text links on the right, the current page underlined 2px in ink. On narrow screens the links stack as a plain list (no menu icon).
- Figure: caption above ("Fig. 1" in mono plus a title), the chart, then a source and notes line in ink-2 at 13px. Every chart has a "View data" disclosure holding an accessible table. Charts are labeled directly; a legend appears only for more than one series.
- Stat: a large serif number in the accent color with a one-line label, and the range in mono beneath.
- Table: mono numerals right-aligned, hairline row rules, a sticky header when it scrolls, no zebra stripes.
- Interval chart: an ink bar for the 95% range, an accent marker for the estimate, a dashed ink line for the tolerance, a solid accent line for the reference, a 1px ink line at zero.
- Position band: a three-segment bar (lowest third, middle third, highest third) with a marker, labeled in words. No good or bad coloring.
- Flag: a square-cornered outline tag in ink-2 at 12px, with a legend on the page.
- Company detail: a two-column definition list in notebook style, with links to the SEC filings and the EPA program page, and a "Report a data problem" link.
- Callout: left-aligned text under a top rule (not a side stripe), titled "What this does not show".
- Buttons and toggles: rectangular, 44px high, 1px ink border, selected state is ink fill with paper text, visible keyboard focus ring.

## Motion
None by default. Hover and focus transitions of 120ms or less with ease-out, and none under prefers-reduced-motion. No scroll effects, no autoplay.

## Voice
Plain, specific, with ranges next to estimates. Describe, do not judge. About named companies say "reported releases per dollar of revenue" and "position in the industry"; never polluter, offender, dirty, clean, good, bad, best, or worst. Every page keeps "Not investment advice" in the footer.

## Do and don't
Do: show uncertainty, label charts directly, keep one accent color, keep tables dense and readable, give every chart a data table.
Don't: purple or blue-purple gradients, side-tab borders, cards inside cards, rounded pill buttons, icon tiles above headings, gray text on colored backgrounds, italic serif accents, bounce or elastic easing, glow or glass effects, stock photos, emoji, scroll-jacking, or overused default fonts such as Inter.

## Accessibility
WCAG AA contrast, touch targets of at least 44px, visible focus, a skip link, a single h1 per page with ordered headings, html lang set, alt text or aria labels on charts, keyboard-operable filters, and tables for chart data.
