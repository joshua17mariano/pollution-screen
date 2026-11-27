# Loader and link reconciliation

The cached November 2025 EPA extracts produced 1,216,082 Type 1A rows and 33,757 distinct TRIFIDs. All annual Type 1A and Type 4 row counts matched the prior audits. The ICIS case master produced 137,209 rows and the FRS TRIS filter produced 78,990 program-link rows. [Audit and build counts](../../outputs/load_reconciliation.csv) · [Source counts and SHA-256 hashes](../../outputs/load_manifest.csv)

The Type 1A loader preserved three Form R rows with unrecognized unit labels, PBT, TRI and NO. Their numeric conversion is NOT VERIFIED. Raw values remain in `tri_type1a` with `conversion_status = 'unverified unit'` and a null on-site pound value. Form A is excluded from numeric conversion and numeric zeros remain intact. Annual on-site pound totals agreed with Phase 2e to within 0.0001 lb in a manual floating-point comparison.

There are 4,907 issuer histories. The annual revenue scan loaded 111,227 annual observations for the specified tags, periods and filing forms. The DuckDB table `sec_revenue_cache_gaps` records 14 pool CIKs whose prior Company Facts requests returned HTTP 404. Availability is NOT VERIFIED for the other 586 CIKs without cached members. [Company Facts gaps](companyfacts_gaps.md)

Run `make rebuild` from the checkout with the existing .venv or a Python environment installed from `requirements.txt`. The cached extraction paths are relative to `data/raw_samples/`. The DuckDB database is generated at `data/build/pollution.duckdb`. Raw inputs and the generated database are ignored by Git. `make clean` removes the generated database.

## Issuer master and plant-year links

The issuer master uses the frozen Phase 2d pool in `config/issuer_pool.csv` and dates and names reread from cached SEC submissions. The exchange flag uses the Phase 1b roster and the national exchange labels in the configuration. It describes the snapshot.

The database holds one `plant_company_links` row per TRIFID and RY. `plant_link_candidates` retains candidate aliases, dates, match kind, date-window flags and parent provenance. `ambiguous_plant_links` stores the valid competing CIKs. An ambiguous plant-year has a null resolved CIK in `plant_company_links`. Where multiple distinct normalized source strings appear for a plant-year, the build retains the conflict flags and requires one usable name from the selected source.

### Offset zero, fill disabled

| Population | Measure | Phase 2e | Build before R3 holdout | Build after R3 holdout | Difference from Phase 2e |
| --- | --- | ---: | ---: | ---: | ---: |
| All pools | Issuers | 827 | 832 | 816 | -11 |
| All pools | Issuer-years | 8,136 | 8,192 | 8,083 | -53 |
| Current pool | Issuers | 561 | 566 | 561 | 0 |
| Current pool | Issuer-years | 6,392 | 6,448 | 6,398 | +6 |

A diagnostic replay on the loaded tables with COS and INTL token expansion disabled reproduced the Phase 2e totals before R3. The required expansions add 5 issuers and 56 issuer-years before ambiguity is held out. The same net increases appear in the current pool. R3 then removes 16 issuers and 109 issuer-years from the expanded baseline. [Build comparison](../../outputs/link_reconciliation.csv)

| Lower offset | Fill | Issuers | Issuer-years | Linked plant-years | Linked plant-years using fill | Ambiguous plant-years held out |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | Off | 816 | 8,083 | 71,250 | 0 | 469 |
| 0 | On | 816 | 8,211 | 74,071 | 2,821 | 505 |
| 1 | Off | 823 | 8,172 | 71,807 | 0 | 582 |
| 1 | On | 823 | 8,300 | 74,625 | 2,818 | 623 |

`make rebuild` produces the active offset-0, fill-on database and rebuilds the summary for all four configurations. Use `make rebuild ARGS='--lower-offset 1 --no-fill'` to make offset 1 and fill off active. Each DuckDB table comment carries the effective config SHA-256. CSVs have a mapping in `outputs/table_metadata.json`, and each link summary row carries its scenario hash. The load manifest records the ledger file hash. The seed ledger applied zero aliases. [Counts by scenario and pool](../../outputs/link_summary.csv) · [Table metadata](../../outputs/table_metadata.json)

## M4 company-year panel

The analysis comparison counts issuer-years with a qualifying fiscal-year revenue fact in the snapshot and positive on-site pounds. Formation-date eligibility is a separate flag. Revenue selection prefers facts filed before formation, then USD, the latest fiscal period end, and the latest filing for that period. The deterministic filing, taxonomy and tag tie-breaks are in the build.

| Scenario | All issuers | All issuer-years | Issuers with revenue and positive pounds | Issuer-years with revenue and positive pounds |
| --- | ---: | ---: | ---: | ---: |
| Phase 2e audit | 827 | 8,136 | 730 | 6,716 |
| Diagnostic with COS and INTL expansions and R3 holdout disabled | 827 | 8,136 | 730 | 6,716 |
| Offset 0, fill off | 816 | 8,083 | 726 | 6,687 |
| Offset 0, fill on | 816 | 8,211 | 726 | 6,807 |
| Offset 1, fill off | 823 | 8,172 | 728 | 6,762 |
| Offset 1, fill on | 823 | 8,300 | 728 | 6,882 |

The diagnostic reproduces both Phase 2e analysis counts exactly. Offset 0 with fill disabled differs by -4 issuers and -29 issuer-years after applying the build normalization and R3. The temporary diagnostic is used only to calculate counts. The panel CSV contains the active production scenario with R3 enforced. Each panel row includes eligible links, held-out ambiguity counts, Form A share and the R5 fill flags. [Scenario counts](../../outputs/panel_scenarios.csv) · [Active issuer-year panel](../../outputs/issuer_year.csv)

## M5 formation-time outputs

TRI measures for reporting year t become usable on December 1 of year t+1. Formation is December 31 of year t+1. The pollution signals require inputs to be available strictly before formation. Every signal row includes the holding period from January 1 through December 31 of year t+2. [Rows by formation](../../outputs/signal_formation_counts.csv) · [Eligible issuers by SIC](../../outputs/signal_group_coverage.csv) · [M2 group exclusions](../../outputs/m2_groups_excluded.csv)

M2 assigns ordinal intensity positions within the eligible SIC group and uses CIK to break exact ties. M3 fixes the same plant cohort over six years, uses only reporting history available by formation, and averages observed numeric annual totals in each window. M4 selects the earliest date per case and definition, resolves the latest plant RY strictly before the event year, and counts each case once per CIK and definition. Penalty bands use the two numeric assessed components when a single distinct component pair exists. M4 assumes a case is available on its event date plus the configured entry lag. The build reports lag 0 and a 90-day sensitivity case separately and requires the attributed TRI link to be available strictly before formation. The ECHO and FRS snapshot is dated November 25, 2026. The build warns when a formation predates that snapshot. Historical entry timing, case attributes, Registry ID links and assessed penalties at formation are NOT VERIFIED.

The annual coverage reports include all 15 December 31 formations from 2011 through 2025. M2 counts eligible issuers in valid two-digit SIC groups before the group minimum. Groups with 1 to 9 eligible issuers are counted as excluded for size, and groups with zero eligible issuers are reported separately. M3 counts issuers with a qualifying measure and the plants in those issuers' cohorts. Relaxed M3 first emits rows at the 2016 formation, when six reporting years are available. The strict scenario first emits rows in 2020, when ten reporting years are available. M4 counts distinct issuers within each date definition, penalty band and lag, including zero-count combinations. The all-bands rows deduplicate issuers across bands. [M2 coverage](../../outputs/m2_formation_summary.csv) · [M3 coverage](../../outputs/m3_formation_summary.csv) · [M4 coverage](../../outputs/m4_formation_summary.csv)

## Phase 3b

The unchanged link and panel rules produce both fill variants at the active offset. The opposite fill setting has its own resolved links, panel, signals and review tables in the `alternate_fill` schema. The link and grouping config hashes retain their prior scope. The metadata sidecar additionally records the active M3 choice and the alternate fill digest. [Counts by fill and formation](../../outputs/b1_fill_counts.csv)

Financial ratios use the latest qualifying observations filed on or before formation, within the selected fiscal period end in the calendar year. Prior revenue and shares use the immediately preceding fiscal-end calendar year. Restated facts become available on their own filing dates. Financial scores use complete cases in groups formed by M2, and a group needs two complete cases for its percentile denominator. [Financial metric coverage](../../outputs/b3_metrics_coverage.csv) · [Phase 3b review](review_bundle_3b.md)

## Phase 3c

The A10 default now prefers a consecutive diluted-share pair. The cover-page fallback uses that basis for both periods. A6 retains reported income as the first choice and uses same-filing component pairs for each fallback. The sensitivity counts hold the other financial metric definition fixed. The active financial score, input lineage and downstream financial-coverage and survivorship tables reflect the new rules. Altman retains its reported operating-income input.

The release scenarios run at the active fill setting in separate schemas and report movements against the active comparison set. The active M2, M3 and M4 CSVs must match their Phase 3b hashes. The ticker coverage counts current symbols from the cached Phase 1b sources. A cached symbol collision says two CIKs claim the same symbol in scope. Historical reuse and vendor history are NOT VERIFIED. [Phase 3c review](review_bundle_3c.md)
