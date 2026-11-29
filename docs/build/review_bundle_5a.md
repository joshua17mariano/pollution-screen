# Build 5a site data export

The export contains 12 data files and 12 JSON Schema files under `exports/site_data/`. All data files declare schema version `1.0.0`. All schemas use JSON Schema draft 2020-12. Total size including schemas is **1,354,740 bytes**.

Regenerate from the frozen database and committed Build 4c tables with `make site-data`. Validate an existing export against its schemas and the locked aggregate projections with `make site-data ARGS=--validate`.

## File inventory

| File | Bytes | Records | SHA-256 |
| --- | ---: | ---: | --- |
| `cards_2025.json` | 550,580 | 382 | `c07ceb4fd3a288246a47f78dff490146c78845d352cc5c1d0e2a9e18f9c6740b` |
| `coverage_by_formation.json` | 17,038 | 15 | `e089193bcbd6f6dc0283c37fbc22797e1ac7ae7ea8daf222485c86403676729d` |
| `event_windows.json` | 33,834 | 42 | `a3fffaa151f5fb3085a7a14c354936324a5ac6868320154ac4aa289cdfcaa7be` |
| `glossary.json` | 2,722 | 13 | `19fce7d9f92b2a1c35a3120115df31553011be89e62790c1f7475311fa2cbef2` |
| `industries.json` | 2,191 | 12 | `281ed40688ca88824775bfdb6e49b556c2afa23c08146477547402dc7f22b6bd` |
| `placebo_summary.json` | 2,069 | 2 | `d2e2cf1c5adf38c96a31217c9bc2a1c7a945ef06a39ccdb0a22b4c3d8e276dfa` |
| `provenance.json` | 1,619 | 1 | `0a272224350c96da2e131e05795fe3fa3be5704eefaf8bb8f0ac49d8a1105e40` |
| `results_headline.json` | 4,609 | 3 | `2e29e3d494c5054107c5fad6ed144032b44ae4625e07b02ce83dfe5aef79b63c` |
| `results_robustness.json` | 663,286 | 429 | `a9dd3835f84926762975d5cf938b564913cd9a72cb17c944967e069aa3d74258` |
| `results_secondary.json` | 15,239 | 10 | `b71367bc61c83a4cffd594955e2d762e41bedd286a1087f572d09239541fac75` |
| `schemas/cards_2025.schema.json` | 8,143 | n/a | `1ee8f083ab6fd7d28b0051f6dd2d50c152b698161a46e704dbdf6490c1483aa8` |
| `schemas/coverage_by_formation.schema.json` | 4,334 | n/a | `a0cbaedeeb64ce5329c4568fc417c371dd262bab389f508ae225444592aa2f68` |
| `schemas/event_windows.schema.json` | 3,239 | n/a | `5cf5aff789f0c60932c96e78ed8ee4e0a08b92d367ae5da81fc1d1c476c5efdf` |
| `schemas/glossary.schema.json` | 993 | n/a | `ffbf2a9f34714b4c2de86968a1fbf4e336a1c3b60206a0be692e186ada9d2743` |
| `schemas/industries.schema.json` | 1,266 | n/a | `048978c4fd026ae0b49e1c5a58200da6f0b1ab9657c46c5bc1209228922003b6` |
| `schemas/placebo_summary.schema.json` | 3,396 | n/a | `6973adc27cdbaca63854ebbc77b8abf611b5676605d8653c889f19aba6e27fa8` |
| `schemas/provenance.schema.json` | 3,544 | n/a | `859ca2eb47ea531dd3ada4f22171e0fe432ac618d670ac9742d5135b6f756049` |
| `schemas/results_headline.schema.json` | 5,093 | n/a | `d306393b13b30bcc8ebf6d39d7423e96c87ab57f0872eeeb706da71427bd28da` |
| `schemas/results_robustness.schema.json` | 5,341 | n/a | `d7915faec06f5efea53a76668050f92171229569a02e8d17da300f3891711d0e` |
| `schemas/results_secondary.schema.json` | 5,303 | n/a | `f7f62960fb8129c7e5e3c41bd52165e5ba1d90528f15bd054ba3ce9c8d934794` |
| `schemas/sources.schema.json` | 1,248 | n/a | `0e1df2ac7e663d9d27b937cfce8557010534f6aaf88665332ae09e37f1dac4a5` |
| `schemas/t5_summary.schema.json` | 2,739 | n/a | `48acf031930961924b07bd6ca45a884e1af7ccad5cb33b91a667ed0180bccfda` |
| `sources.json` | 3,296 | 7 | `dc6d83c8ab3e7dee4e22a64c5d86d60a7e31503bc1f0059268cf0172f0335d94` |
| `t5_summary.json` | 13,618 | 22 | `196842e32a9df440f683431bb47385e733115ed0a4b20a7acce4bf13fab239af` |

## Fields

Each data file has `schema_version`, `source_file`, `source_sha256`, and `build_timestamp`. Tabular exports include `records`. Brackets below identify fields in each record or nested object.

- `cards_2025.json` has `fill_enabled`, `formation_date`, `industry_label_source`, `reporting_year`, `sec_two_digit_sic_labels`. records [`ambiguous_plant_years_held_out`, `cases_prior_3y`, `cik`, `epa_tri_program_url`, `fill_used_plant_years`, `financial`, `flags`, `form_a_share`, `group_key`, `group_size`, `held_out_identity_r6`, `industry_label`, `intensity_percentile_in_group`, `lb_per_million_usd`, `name`, `onsite_lb`, `plants`, `position_band`, `reporting_year`, `revenue_usd`, `same_plant_change`, `sec_filings_url`, `sic2`, `ticker`].
- `coverage_by_formation.json` has records [`S_formation_price_drops`, `S_gap_exits`, `S_included`, `S_priced_at_formation`, `S_series_end_exits`, `U_formation_price_drops`, `U_gap_exits`, `U_included`, `U_priced_at_formation`, `U_series_end_exits`, `comparison_set`, `data_mode`, `enforcement_lag_days`, `ff5_last_modified`, `fill_enabled`, `first_formation_year`, `first_month`, `formation`, `grouping`, `held_out_by_r6`, `last_month`, `last_return_year`, `link_rule`, `m3_rule`, `maximum_form_a`, `minimum_plants`, `momentum_last_modified`, `months`, `quintiles`, `r6_flagged_candidate_issuers`, `release`, `scenario`, `ticker_holders`, `unpriced_no_ticker_or_history`].
- `event_windows.json` has `measurement_note`. records [`assessed_threshold`, `data_mode`, `enforcement_lag_days`, `event_month_offset`, `event_observations`, `events_in_stratum`, `ff5_last_modified`, `fill_enabled`, `first_formation_year`, `first_month`, `grouping`, `last_month`, `last_return_year`, `link_rule`, `m3_rule`, `maximum_form_a`, `mean_event_excess_pct`, `minimum_plants`, `momentum_last_modified`, `months`, `quintiles`, `release`, `scenario`].
- `glossary.json` has records [`definition`, `term`].
- `industries.json` has `industry_label_source`. records [`code`, `formation_date`, `group_size`, `name`].
- `placebo_summary.json` has records [`data_mode`, `draws`, `enforcement_lag_days`, `estimated_draws`, `ff5_last_modified`, `fill_enabled`, `first_formation_year`, `first_month`, `grouping`, `last_month`, `last_return_year`, `link_rule`, `m3_rule`, `maximum_form_a`, `mean_alpha_pct`, `median_alpha_pct`, `minimum_plants`, `momentum_last_modified`, `months`, `percentile_2_5_pct`, `percentile_97_5_pct`, `quintiles`, `release`, `scenario`, `sd_alpha_pct`, `seed`].
- `provenance.json` has `amendment_commit`, `amendment_sha256`, `amendment_tag`, `card_identity_r6`, `config_file_sha256`, `config_sha256`, `data_vintages`, `lock_commit`, `lock_sha256`, `lock_tag`, `pipeline_commit`, `placebo_draws`, `sec_two_digit_sic_labels`.
- `results_headline.json` has `margin_annual_pct`, `reference_annual_pct`. records [`alpha_p_value`, `annual_alpha_pct`, `beta_CMA`, `beta_HML`, `beta_Mkt-RF`, `beta_Mom`, `beta_RMW`, `beta_SMB`, `ci_lower_pct`, `ci_upper_pct`, `data_mode`, `enforcement_lag_days`, `excludes_locked_reference`, `ff5_last_modified`, `fill_enabled`, `first_formation_year`, `first_month`, `grouping`, `holm_p_value`, `last_month`, `last_return_year`, `link_rule`, `m3_rule`, `margin_annual_pct`, `max_drawdown_difference_pct_points`, `maximum_form_a`, `minimum_detectable_annual_pct`, `minimum_plants`, `model`, `momentum_last_modified`, `months`, `nw_lags`, `passes_locked_margin`, `quintiles`, `reference_annual_pct`, `release`, `scenario`, `series`, `status`, `tracking_error_annual_pct`].
- `results_robustness.json` has records [`alpha_p_value`, `annual_alpha_pct`, `beta_CMA`, `beta_HML`, `beta_Mkt-RF`, `beta_Mom`, `beta_RMW`, `beta_SMB`, `ci_lower_pct`, `ci_upper_pct`, `data_mode`, `enforcement_lag_days`, `excludes_locked_reference`, `ff5_last_modified`, `fill_enabled`, `first_formation_year`, `first_month`, `grouping`, `holm_p_value`, `identity_policy`, `last_month`, `last_return_year`, `link_rule`, `m3_rule`, `margin_annual_pct`, `max_drawdown_difference_pct_points`, `maximum_form_a`, `minimum_detectable_annual_pct`, `minimum_plants`, `model`, `momentum_last_modified`, `months`, `nw_lags`, `passes_locked_margin`, `quintiles`, `reference_annual_pct`, `release`, `scenario`, `scenario_family`, `series`, `status`, `tracking_error_annual_pct`].
- `results_secondary.json` has records [`alpha_p_value`, `annual_alpha_pct`, `beta_CMA`, `beta_HML`, `beta_Mkt-RF`, `beta_Mom`, `beta_RMW`, `beta_SMB`, `ci_lower_pct`, `ci_upper_pct`, `data_mode`, `eligible_M3_formations`, `enforcement_lag_days`, `excludes_locked_reference`, `ff5_last_modified`, `fill_enabled`, `first_formation_year`, `first_month`, `grouping`, `holm_p_value`, `last_month`, `last_return_year`, `link_rule`, `m3_rule`, `margin_annual_pct`, `max_drawdown_difference_pct_points`, `maximum_form_a`, `minimum_detectable_annual_pct`, `minimum_plants`, `model`, `momentum_last_modified`, `months`, `nw_lags`, `passes_locked_margin`, `quintiles`, `reference_annual_pct`, `release`, `scenario`, `series`, `status`, `tracking_error_annual_pct`].
- `sources.json` has records [`name`, `supplies`, `terms_note`, `terms_url`, `url`].
- `t5_summary.json` has records [`altman_covered`, `config_sha256`, `coverage_detail`, `coverage_reason`, `data_mode`, `ff5_last_modified`, `filing_table`, `fill_enabled`, `first_month`, `issuers`, `item_1_03_issuers`, `last_month`, `momentum_last_modified`, `months`, `score_fifth`, `status`].
- Beneath each card, `same_plant_change` has [`direction`, `log_ratio`, `qualifying_plants`]. `cases_prior_3y` has [`10000 to under 100000`, `100000 to 1000000`, `over 1000000`, `under 10000`, `zero`]. `financial` has [`altman_covered`, `operating_income_derived`, `score_percentile_in_group`, `score_percentile_reason`, `shares_fallback`, `staleness_months`].
- In provenance, `data_vintages` has [`echo_snapshot_date`, `ff5_last_modified`, `frs_snapshot_date`, `historical_case_entry_timing`, `momentum_last_modified`, `tri_file_vintage`]. `tri_file_vintage` has [`basic_plus_update_date`, `forms_processed_through`, `reporting_year`]. Each availability note contains `status` and either `detail` or `source_used`.

## Cards and coverage

- **382 cards** cover the December 31, 2025 fill-on comparison set for reporting year 2024. The ticker field uses a unique symbol from the cached SEC submissions snapshot, or null when a single symbol is unavailable. One name is null because its official spelling contains a word barred by the export rule.
- The export uses standard major-group titles attributed to the OSHA SIC Manual. Exact SEC two-digit title wording is **NOT VERIFIED**. A site design brief was absent from the checkout.
- Intensity percentiles use group midranks and the position bands come from the stored M2 buckets. Financial score percentiles use scored peers and the existing midrank convention. A null score percentile includes a reason code.
- The card enforcement counts use the stored settlement-entered, zero-day-lag cases. The ECHO and FRS snapshots are dated November 25, 2026. Historical case entry timing is **NOT VERIFIED**.
- Card-level R6 flags are **NOT VERIFIED**. Build 4c preserved aggregate counts only. The draw-level placebo export is omitted because the private checkpoint contains no draw-level alphas. Its provenance status is **NOT VERIFIED**.

## Validation and tests

- Generation and standalone validation passed for all 12 JSON exports. Identifier-injection, market-series, term, position band and percentile checks passed. The regeneration test wrote the 12 exports twice from the same inputs and both writes matched the committed bytes.
- All numerical headline fields matched the source CSV as decimal values. The locked margin and reference matched the T1 row. All 429 robustness rows are present.
- `make test` reported `Ran 87 tests in 13.001s` and `OK (skipped=16)`. That target skips database-dependent checks.
- `make test-build` with the existing replay and F6 fixtures reported `Ran 87 tests in 12.069s` and `OK`. All 80 existing tests and seven new tests ran.

## Run note

Elapsed from the export build timestamp through review bundle generation was 5 minutes 57 seconds. Credits used are **NOT VERIFIED**. Website implementation is **NOT STARTED**. Delisting-aware analysis remains **NOT STARTED**. The export used local inputs and made no data-source requests.
