# Data dictionary

Identifiers are strings when leading zeros matter. DuckDB table comments carry the active config SHA-256. Generated CSVs mirror the named tables and use the output metadata sidecar. Housekeeping-only CSVs are listed separately.

## DuckDB tables

### `alias_ledger`

One reviewed or unreviewed ledger row.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ledger_row` | `INTEGER` | Original row number in the operative ledger, including its header. |
| `parent_string` | `VARCHAR` | Selected raw parent input or raw parent recorded in the ledger. |
| `candidate_cik` | `VARCHAR` | Potential SEC CIK recorded in the alias ledger. |
| `approved` | `VARCHAR` | Ledger approval marker. Only Y is applied. |
| `reviewer` | `VARCHAR` | Ledger reviewer name. |
| `review_date` | `VARCHAR` | Date entered by the ledger reviewer. |
| `evidence_url` | `VARCHAR` | Supporting URL entered in the ledger. |
| `start_ry` | `VARCHAR` | First RY in the inclusive approval interval. |
| `end_ry` | `VARCHAR` | Last RY in the inclusive approval interval. |

### `ambiguous_plant_links`

One retained-date candidate per ambiguous plant-year and CIK. The resolved link is withheld.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `issuer` | `VARCHAR` | Current issuer name in cached SEC submissions. |
| `pool` | `VARCHAR` | Frozen issuer pool label. ALL combines the three pools. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `parent_string` | `VARCHAR` | Selected raw parent input or raw parent recorded in the ledger. |
| `normalized_name` | `VARCHAR` | Name after the configured matching transformations. |
| `parent_source` | `VARCHAR` | Type 4 submitted or flagged Type 1A reported fill. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |

### `approved_aliases`

Subset of ledger rows explicitly marked Y and carrying a meaningful normalized name.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ledger_row` | `INTEGER` | Original row number in the operative ledger, including its header. |
| `parent_string` | `VARCHAR` | Selected raw parent input or raw parent recorded in the ledger. |
| `candidate_cik` | `VARCHAR` | Potential SEC CIK recorded in the alias ledger. |
| `approved` | `VARCHAR` | Ledger approval marker. Only Y is applied. |
| `reviewer` | `VARCHAR` | Ledger reviewer name. |
| `review_date` | `VARCHAR` | Date entered by the ledger reviewer. |
| `evidence_url` | `VARCHAR` | Supporting URL entered in the ledger. |
| `start_ry` | `VARCHAR` | First RY in the inclusive approval interval. |
| `end_ry` | `VARCHAR` | Last RY in the inclusive approval interval. |
| `normalized_name` | `VARCHAR` | Name after the configured matching transformations. |

### `canonical_tri_names`

One distinct raw Type 4 or eligible Type 1A source name, with the normalization and placeholder result.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `name` | `VARCHAR` | Original name string in the table's source. |
| `normalized_name` | `VARCHAR` | Name after the configured matching transformations. |
| `meaningful` | `BOOLEAN` | Name is usable after placeholder screening. |

### `echo_cases`

One raw ICIS-FE&C formal case master row, keyed by activity ID and case number.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `activity_id` | `VARCHAR` | ICIS activity identifier, used with case_number. |
| `activity_name` | `VARCHAR` | ICIS-FE&C source field `ACTIVITY_NAME` (activity name), retained as supplied. |
| `state_code` | `VARCHAR` | ICIS-FE&C source field `STATE_CODE` (state code), retained as supplied. |
| `region_code` | `VARCHAR` | ICIS-FE&C source field `REGION_CODE` (region code), retained as supplied. |
| `fiscal_year` | `VARCHAR` | Federal fiscal year recorded for the ICIS case. |
| `case_number` | `VARCHAR` | EPA formal case number. |
| `case_name` | `VARCHAR` | ICIS-FE&C source field `CASE_NAME` (case name), retained as supplied. |
| `activity_type_code` | `VARCHAR` | ICIS-FE&C source field `ACTIVITY_TYPE_CODE` (activity type code), retained as supplied. |
| `activity_type_desc` | `VARCHAR` | ICIS-FE&C source field `ACTIVITY_TYPE_DESC` (activity type desc), retained as supplied. |
| `activity_status_code` | `VARCHAR` | ICIS-FE&C source field `ACTIVITY_STATUS_CODE` (activity status code), retained as supplied. |
| `activity_status_desc` | `VARCHAR` | ICIS-FE&C source field `ACTIVITY_STATUS_DESC` (activity status desc), retained as supplied. |
| `activity_status_date` | `VARCHAR` | ICIS-FE&C source field `ACTIVITY_STATUS_DATE` (activity status date), retained as supplied. |
| `lead` | `VARCHAR` | ICIS-FE&C source field `LEAD` (lead), retained as supplied. |
| `case_status_date` | `VARCHAR` | ICIS-FE&C source field `CASE_STATUS_DATE` (case status date), retained as supplied. |
| `doj_docket_nmbr` | `VARCHAR` | ICIS-FE&C source field `DOJ_DOCKET_NMBR` (doj docket nmbr), retained as supplied. |
| `enf_outcome_code` | `VARCHAR` | ICIS-FE&C source field `ENF_OUTCOME_CODE` (enf outcome code), retained as supplied. |
| `enf_outcome_desc` | `VARCHAR` | ICIS-FE&C source field `ENF_OUTCOME_DESC` (enf outcome desc), retained as supplied. |
| `total_penalty_assessed_amt` | `VARCHAR` | ICIS-FE&C source field `TOTAL_PENALTY_ASSESSED_AMT` (total penalty assessed amt), retained as supplied. |
| `total_cost_recovery_amt` | `VARCHAR` | ICIS-FE&C source field `TOTAL_COST_RECOVERY_AMT` (total cost recovery amt), retained as supplied. |
| `total_comp_action_amt` | `VARCHAR` | ICIS-FE&C source field `TOTAL_COMP_ACTION_AMT` (total comp action amt), retained as supplied. |
| `hq_division` | `VARCHAR` | ICIS-FE&C source field `HQ_DIVISION` (hq division), retained as supplied. |
| `branch` | `VARCHAR` | ICIS-FE&C source field `BRANCH` (branch), retained as supplied. |
| `voluntary_self_disclosure_flag` | `VARCHAR` | ICIS-FE&C source field `VOLUNTARY_SELF_DISCLOSURE_FLAG` (voluntary self disclosure flag), retained as supplied. |
| `multimedia_flag` | `VARCHAR` | ICIS-FE&C source field `MULTIMEDIA_FLAG` (multimedia flag), retained as supplied. |
| `enf_summary_text` | `VARCHAR` | ICIS-FE&C source field `ENF_SUMMARY_TEXT` (enf summary text), retained as supplied. |

### `echo_conclusions`

One raw enforcement conclusion from ICIS-FE&C.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `activity_id` | `VARCHAR` | ICIS activity identifier, used with case_number. |
| `case_number` | `VARCHAR` | EPA formal case number. |
| `enf_conclusion_id` | `VARCHAR` | ICIS-FE&C source field `ENF_CONCLUSION_ID` (enf conclusion id), retained as supplied. |
| `enf_conclusion_nmbr` | `VARCHAR` | ICIS-FE&C source field `ENF_CONCLUSION_NMBR` (enf conclusion nmbr), retained as supplied. |
| `enf_conclusion_action_code` | `VARCHAR` | ICIS-FE&C source field `ENF_CONCLUSION_ACTION_CODE` (enf conclusion action code), retained as supplied. |
| `enf_conclusion_name` | `VARCHAR` | ICIS-FE&C source field `ENF_CONCLUSION_NAME` (enf conclusion name), retained as supplied. |
| `settlement_lodged_date` | `VARCHAR` | ICIS conclusion settlement lodged date, preserved as supplied. |
| `settlement_entered_date` | `VARCHAR` | ICIS conclusion settlement entered date, preserved as supplied. |
| `settlement_fy` | `VARCHAR` | ICIS-FE&C source field `SETTLEMENT_FY` (settlement fy), retained as supplied. |
| `primary_law` | `VARCHAR` | ICIS-FE&C source field `PRIMARY_LAW` (primary law), retained as supplied. |
| `region_code` | `VARCHAR` | ICIS-FE&C source field `REGION_CODE` (region code), retained as supplied. |
| `activity_type_code` | `VARCHAR` | ICIS-FE&C source field `ACTIVITY_TYPE_CODE` (activity type code), retained as supplied. |
| `fed_penalty_assessed_amt` | `VARCHAR` | ICIS-FE&C source field `FED_PENALTY_ASSESSED_AMT` (fed penalty assessed amt), retained as supplied. |
| `state_local_penalty_amt` | `VARCHAR` | ICIS-FE&C source field `STATE_LOCAL_PENALTY_AMT` (state local penalty amt), retained as supplied. |
| `sep_amt` | `VARCHAR` | ICIS-FE&C source field `SEP_AMT` (sep amt), retained as supplied. |
| `compliance_action_cost` | `VARCHAR` | ICIS-FE&C source field `COMPLIANCE_ACTION_COST` (compliance action cost), retained as supplied. |
| `cost_recovery_awarded_amt` | `VARCHAR` | ICIS-FE&C source field `COST_RECOVERY_AWARDED_AMT` (cost recovery awarded amt), retained as supplied. |

### `echo_facilities`

One raw case-to-facility row from ICIS-FE&C.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `activity_id` | `VARCHAR` | ICIS activity identifier, used with case_number. |
| `case_number` | `VARCHAR` | EPA formal case number. |
| `registry_id` | `VARCHAR` | EPA Facility Registry Service identifier. |
| `facility_name` | `VARCHAR` | ICIS-FE&C source field `FACILITY_NAME` (facility name), retained as supplied. |
| `location_address` | `VARCHAR` | ICIS-FE&C source field `LOCATION_ADDRESS` (location address), retained as supplied. |
| `city` | `VARCHAR` | ICIS-FE&C source field `CITY` (city), retained as supplied. |
| `state_code` | `VARCHAR` | ICIS-FE&C source field `STATE_CODE` (state code), retained as supplied. |
| `zip` | `VARCHAR` | ICIS-FE&C source field `ZIP` (zip), retained as supplied. |
| `primary_sic_code` | `VARCHAR` | ICIS-FE&C source field `PRIMARY_SIC_CODE` (primary sic code), retained as supplied. |
| `primary_naics_code` | `VARCHAR` | ICIS-FE&C source field `PRIMARY_NAICS_CODE` (primary naics code), retained as supplied. |

### `echo_milestones`

One raw case milestone from ICIS-FE&C.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `activity_id` | `VARCHAR` | ICIS activity identifier, used with case_number. |
| `case_number` | `VARCHAR` | EPA formal case number. |
| `sub_activity_type_code` | `VARCHAR` | ICIS milestone code. CMF and CPOA identify complaint filing evidence in this build. |
| `sub_activity_type_desc` | `VARCHAR` | ICIS source description of the milestone code. |
| `actual_date` | `VARCHAR` | ICIS milestone date, preserved as supplied. |

### `echo_penalties`

One raw case-level penalty row from ICIS-FE&C.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `activity_id` | `VARCHAR` | ICIS activity identifier, used with case_number. |
| `case_number` | `VARCHAR` | EPA formal case number. |
| `fed_penalty` | `VARCHAR` | Federal assessed penalty across settlements in the ICIS case amount table. |
| `st_lcl_penalty` | `VARCHAR` | State or local assessed penalty across settlements in the ICIS case amount table. |
| `total_sep` | `VARCHAR` | ICIS-FE&C source field `TOTAL_SEP` (total sep), retained as supplied. |
| `compliance_action_cost` | `VARCHAR` | ICIS-FE&C source field `COMPLIANCE_ACTION_COST` (compliance action cost), retained as supplied. |
| `federal_cost_recovery_amt` | `VARCHAR` | ICIS-FE&C source field `FEDERAL_COST_RECOVERY_AMT` (federal cost recovery amt), retained as supplied. |
| `state_local_cost_recovery_amt` | `VARCHAR` | ICIS-FE&C source field `STATE_LOCAL_COST_RECOVERY_AMT` (state local cost recovery amt), retained as supplied. |
| `penalty_collected_amt` | `VARCHAR` | ICIS-FE&C source field `PENALTY_COLLECTED_AMT` (penalty collected amt), retained as supplied. |

### `enforcement_case_events`

One earliest observed date per formal case and event definition, with case penalty information.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `activity_id` | `VARCHAR` | ICIS activity identifier, used with case_number. |
| `case_number` | `VARCHAR` | EPA formal case number. |
| `date_definition` | `VARCHAR` | Settlement entered, settlement lodged or complaint filed. |
| `event_date` | `DATE` | Earliest observed date per case and event definition. |
| `assessed_penalty` | `DECIMAL(25,4)` | Sum of the recorded federal and state or local assessed amounts when both are numeric and unambiguous. |
| `penalty_band` | `VARCHAR` | Category from the numeric penalty sum, or unverified penalty. |
| `snapshot_date` | `DATE` | Date of the cached ECHO and FRS snapshot. Historical case entry timing is NOT VERIFIED. |

### `enforcement_case_links`

One observed event-to-TRIFID edge with resolved prior-year CIK and availability. Includes inputs that may be too late for formation.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `activity_id` | `VARCHAR` | ICIS activity identifier, used with case_number. |
| `case_number` | `VARCHAR` | EPA formal case number. |
| `date_definition` | `VARCHAR` | Settlement entered, settlement lodged or complaint filed. |
| `event_date` | `DATE` | Earliest observed date per case and event definition. |
| `assessed_penalty` | `DECIMAL(25,4)` | Sum of the recorded federal and state or local assessed amounts when both are numeric and unambiguous. |
| `penalty_band` | `VARCHAR` | Category from the numeric penalty sum, or unverified penalty. |
| `snapshot_date` | `DATE` | Date of the cached ECHO and FRS snapshot. Historical case entry timing is NOT VERIFIED. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `event_year` | `BIGINT` | Calendar year of that event date. |
| `linked_ry` | `INTEGER` | Most recent plant RY strictly before the event year. |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |
| `tri_available_date` | `DATE` | Availability date of the TRI measure or attributed prior-year link. |

### `fiscal_revenue_choice`

One selected fiscal fact per CIK and fiscal-end calendar year.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `fiscal_year` | `INTEGER` | Calendar year of the fiscal period end. |
| `period_start` | `VARCHAR` | Start date of the annual revenue fact duration. |
| `period_end` | `VARCHAR` | End date of the annual revenue fact duration. |
| `filed` | `VARCHAR` | SEC filing date attached to the observed fact. |
| `accession` | `VARCHAR` | SEC filing accession for the fact. |
| `taxonomy` | `VARCHAR` | XBRL taxonomy containing the SEC fact. |
| `tag` | `VARCHAR` | XBRL fact tag tested against the configured candidates. |
| `unit` | `VARCHAR` | Source unit of measure or Company Facts currency code, depending on table. |
| `value` | `DOUBLE` | Numeric revenue fact in its reported currency. |
| `form` | `VARCHAR` | Source form code. TRI rows use R or A and SEC rows use the filing form. |
| `available_at_formation` | `BOOLEAN` | Selected SEC fact filed strictly before formation. |

### `frs_tris`

One FRS program interest row where the program acronym is TRIS.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `registry_id` | `VARCHAR` | EPA Facility Registry Service identifier. |
| `trifid` | `VARCHAR` | TRI facility identifier. |

### `issuer_master`

One row per frozen pool CIK with cached SEC dates, names and exchange snapshot attributes.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `pool` | `VARCHAR` | Frozen issuer pool label. ALL combines the three pools. |
| `issuer` | `VARCHAR` | Current issuer name in cached SEC submissions. |
| `sic` | `VARCHAR` | SEC Standard Industrial Classification code. |
| `first_filing` | `VARCHAR` | Earliest observed filing date of any form in the cached history. |
| `last_filing` | `VARCHAR` | Latest observed filing date of any form in the cached history. |
| `first_10k` | `VARCHAR` | Earliest observed original 10-K filing date. |
| `last_10k` | `VARCHAR` | Latest observed original 10-K filing date. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `former_names` | `VARCHAR[]` | Sorted former SEC issuer names. |
| `exchanges` | `VARCHAR[]` | Sorted matching national exchange labels in the cached roster. |
| `tickers` | `VARCHAR[]` | Sorted symbols in the matching exchange snapshot. |
| `exchange_snapshot_listed` | `BOOLEAN` | CIK present on a configured national exchange in the snapshot. |
| `first_10k_year` | `INTEGER` | Calendar year of the first observed original 10-K. |
| `last_10k_year` | `INTEGER` | Calendar year of the last observed original 10-K. |

### `issuer_pool`

Frozen Phase 2d CIK population and pool label.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `pool` | `VARCHAR` | Frozen issuer pool label. ALL combines the three pools. |

### `issuer_year`

One resolved CIK and TRI reporting year under the active link configuration.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `pool` | `VARCHAR` | Frozen issuer pool label. ALL combines the three pools. |
| `onsite_lb` | `DECIMAL(38,9)` | Numeric Form R on-site release pounds. Unverified or unavailable mass is null. |
| `plant_count` | `BIGINT` | Distinct resolved plants included in the issuer-year. |
| `form_a_count` | `BIGINT` | Count of Form A records on linked plants. |
| `form_count` | `BIGINT` | Count of all Type 1A forms on linked plants. |
| `form_a_share` | `DOUBLE` | Form A count divided by form count. |
| `ambiguous_plant_years_held_out` | `BIGINT` | Ambiguous plant-years for which the CIK competed, excluded from its totals. |
| `fill_used_plant_year_count` | `BIGINT` | Count of resolved linked plant-years using R5. |
| `fill_used_share` | `DOUBLE` | R5 plant-year count divided by plant count. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |
| `revenue` | `DOUBLE` | Selected annual revenue value in revenue_unit. |
| `revenue_unit` | `VARCHAR` | Currency unit of the selected revenue fact. |
| `revenue_filed` | `DATE` | SEC filing date of the selected revenue fact. |
| `revenue_accession` | `VARCHAR` | SEC accession for the selected revenue fact. |
| `revenue_tag` | `VARCHAR` | XBRL tag of the selected revenue fact. |
| `intensity` | `DOUBLE` | Numeric on-site pounds divided by positive selected revenue. |
| `log_intensity` | `DOUBLE` | Natural log of strictly positive intensity. |
| `availability_date` | `DATE` | Configured date when the associated TRI RY becomes usable. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `valid_link` | `BOOLEAN` | Panel row has at least one resolved plant link. |
| `revenue_available_by_formation` | `BOOLEAN` | Selected revenue fact was filed strictly before formation. |
| `positive_pounds` | `BOOLEAN` | Issuer-year numeric on-site pounds exceed zero. |
| `revenue_status` | `VARCHAR` | Available, missing Company Facts member, or no qualifying fiscal-year fact. |
| `analysis_eligible` | `BOOLEAN` | Revenue exists and numeric pounds are positive, independent of formation timing. |

### `link_reconciliation`

One audit-to-build count per population and measure, at offset 0 with fill off.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `population` | `VARCHAR` | Issuer population used in the reconciliation. |
| `measure` | `VARCHAR` | Name of the count tested against the audit reference. |
| `audit_count` | `BIGINT` | Matching baseline count from the frozen audit. |
| `pre_holdout_count` | `BIGINT` | Computed count before applying the ambiguity holdout. |
| `built_count` | `BIGINT` | Count under the build rules. |
| `difference` | `BIGINT` | Build count minus audit count. |

### `link_summary`

One link count row per scenario and pool, including the combined pool.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `lower_offset` | `INTEGER` | Number of calendar years allowed before the first observed original 10-K year. |
| `fill_enabled` | `BOOLEAN` | R5 permitted from the configured first RY. |
| `scenario_config_sha256` | `VARCHAR` | Hash of the scenario config supplied to the build, with the diagnostic holdout marked separately. |
| `pool` | `VARCHAR` | Frozen issuer pool label. ALL combines the three pools. |
| `issuers` | `BIGINT` | Number of distinct CIKs. |
| `issuer_years` | `BIGINT` | Number of distinct linked CIK and RY pairs. |
| `plant_years` | `BIGINT` | Number of distinct plant-years at the reported grain. |
| `filled_plant_years` | `BIGINT` | Number of resolved plant-years using the flagged fill. |
| `pre_holdout_issuers` | `BIGINT` | Distinct CIKs before excluding ambiguous plants. |
| `pre_holdout_issuer_years` | `BIGINT` | Distinct CIK and RY pairs before excluding ambiguous plants. |
| `ambiguous_plant_years` | `BIGINT` | Number of plant-years with multiple valid CIKs. |

### `load_manifest`

One raw table, source file and archive member entry with row count and SHA-256.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `table_name` | `VARCHAR` | Loaded DuckDB table name. |
| `source_file` | `VARCHAR` | Path to the cached or versioned input file. |
| `source_member` | `VARCHAR` | Archive member or input subset when relevant. |
| `row_count` | `BIGINT` | Rows represented by this manifest line. |
| `sha256` | `VARCHAR` | SHA-256 digest of the source file. |

### `load_reconciliation`

One count comparison for a cached TRI or ICIS measure.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `measure` | `VARCHAR` | Name of the count tested against the audit reference. |
| `audit_count` | `BIGINT` | Matching baseline count from the frozen audit. |
| `built_count` | `BIGINT` | Count under the build rules. |
| `difference` | `BIGINT` | Build count minus audit count. |

### `m2_formation_summary`

Coverage by formation.

| Column | Type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | TRI reporting year. |
| `formation_date` | `DATE` | Signal decision date. |
| `eligible_issuers` | `BIGINT` | Issuers meeting the input criteria in valid SIC groups before the group minimum. |
| `groups_used` | `BIGINT` | SIC groups meeting the group minimum. |
| `groups_excluded_for_size` | `BIGINT` | SIC groups with at least one eligible issuer and fewer than the minimum. |
| `groups_with_zero_eligible` | `BIGINT` | Observed SIC groups without eligible issuers. |
| `tercile_groups` | `BIGINT` | Groups used with at least 12 eligible issuers under the default. |
| `half_groups` | `BIGINT` | Groups used with 10 or 11 eligible issuers under the default. |

### `m3_formation_summary`

Coverage by formation.

| Column | Type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | TRI reporting year. |
| `formation_date` | `DATE` | Signal decision date. |
| `qualifying_issuers` | `BIGINT` | Issuers with a qualifying same-plant measure. |
| `qualifying_plants` | `BIGINT` | Plants in those issuers’ fixed cohorts. |

### `m4_formation_summary`

Coverage by formation, event definition, penalty band and lag.

| Column | Type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | TRI reporting year. |
| `formation_date` | `DATE` | Signal decision date. |
| `m4_entry_lag_days` | `INTEGER` | Enforcement lag in calendar days. |
| `date_definition` | `VARCHAR` | Observed enforcement event definition. |
| `penalty_band` | `VARCHAR` | Assessed penalty band, or the distinct issuer total across all bands. |
| `issuers_with_cases` | `BIGINT` | Distinct issuers with at least one qualifying case. |

### `m2_group_coverage`

One valid two-digit SIC and formation with eligible and pre-TRI-cutoff candidate counts.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `candidates_before_tri_cutoff` | `BIGINT` | M2 candidates satisfying link, revenue filing and positive-intensity tests before the TRI cutoff. |
| `eligible_issuers` | `BIGINT` | Count of eligible issuers for the table's group and formation. |

### `m2_groups_excluded`

SIC groups below the eligible-population threshold.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `candidates_before_tri_cutoff` | `BIGINT` | M2 candidates satisfying link, revenue filing and positive-intensity tests before the TRI cutoff. |
| `eligible_issuers` | `BIGINT` | Count of eligible issuers for the table's group and formation. |
| `exclusion` | `VARCHAR` | Reason the M2 group is absent from the signal. |

### `m3_qualified_plants`

One available same-CIK plant in the six-year window, per formation.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `formation_ry` | `INTEGER` | The RY associated with the formation window. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `reporting_years` | `BIGINT` | Observed plant reporting years accessible at formation. |
| `latest_input_date` | `DATE` | Latest relevant input availability date for the signal or its qualifying evidence. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |

### `m4_lag_scenarios`

One configured enforcement entry lag per row.

| Column | Type | Meaning |
| --- | --- | --- |
| `m4_entry_lag_days` | `INTEGER` | Calendar days added to the event date. |

### `m4_case_formation`

One date-eligible case per CIK, formation, date definition and lag.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `activity_id` | `VARCHAR` | ICIS activity identifier, used with case_number. |
| `case_number` | `VARCHAR` | EPA formal case number. |
| `date_definition` | `VARCHAR` | Settlement entered, settlement lodged or complaint filed. |
| `event_date` | `DATE` | Earliest observed date per case and event definition. |
| `penalty_band` | `VARCHAR` | Category from the numeric penalty sum, or unverified penalty. |
| `m4_entry_lag_days` | `INTEGER` | Scenario lag in calendar days after the event. |
| `snapshot_date` | `DATE` | Date of the cached ECHO and FRS snapshot. Historical case entry timing is NOT VERIFIED. |
| `case_available_date` | `DATE` | Event date plus the scenario entry lag. |
| `latest_input_date` | `DATE` | Latest relevant input availability date for the signal or its qualifying evidence. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |

### `normalized_sec_names`

One cached SEC current or former alias with its matching key.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `name` | `VARCHAR` | Original name string in the table's source. |
| `name_kind` | `VARCHAR` | Current or former SEC alias. |
| `name_from` | `VARCHAR` | SEC start timestamp for a former alias. |
| `name_to` | `VARCHAR` | SEC end timestamp for a former alias. |
| `normalized_name` | `VARCHAR` | Name after the configured matching transformations. |

### `panel_scenarios`

One full-pool analysis coverage summary per scenario, including the isolated Phase 2e diagnostic.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `scenario` | `VARCHAR` | Production scenario or Phase 2e diagnostic. |
| `lower_offset` | `INTEGER` | Number of calendar years allowed before the first observed original 10-K year. |
| `fill_enabled` | `BOOLEAN` | R5 permitted from the configured first RY. |
| `r3_holdout` | `BOOLEAN` | Ambiguity exclusion applied to the scenario. False only for the analytical diagnostic. |
| `scenario_config_sha256` | `VARCHAR` | Hash of the scenario config supplied to the build, with the diagnostic holdout marked separately. |
| `issuers` | `BIGINT` | Number of distinct CIKs. |
| `issuer_years` | `BIGINT` | Number of distinct linked CIK and RY pairs. |
| `issuers_revenue_and_positive` | `BIGINT` | Distinct CIKs with at least one analysis-eligible year. |
| `issuer_years_revenue_and_positive` | `BIGINT` | Analysis-eligible CIK and RY pairs. |

### `plant_company_links`

One row per TRIFID and RY, with a CIK only if exactly one candidate passes the date window.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |
| `parent_string` | `VARCHAR` | Selected raw parent input or raw parent recorded in the ledger. |
| `normalized_name` | `VARCHAR` | Name after the configured matching transformations. |
| `parent_source` | `VARCHAR` | Type 4 submitted or flagged Type 1A reported fill. |
| `submitted_conflict` | `BOOLEAN` | More than one meaningful normalized Type 4 parent. |
| `reported_conflict` | `BOOLEAN` | Multiple meaningful Type 1A parents where no Type 4 name is usable. |
| `all_candidates` | `BIGINT` | Count of distinct exact and approved candidate CIKs before date bounds. |
| `valid_ciks` | `BIGINT` | Count of distinct candidates passing both date bounds. |
| `ambiguous` | `BOOLEAN` | Multiple CIKs passed the active date bounds. |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `approved_alias_used` | `BOOLEAN` | Resolved link includes explicitly approved ledger evidence. |
| `status` | `VARCHAR` | Resolution or coverage status within the table. |

### `plant_link_candidates`

One plant-year match to a current name, former name or approved ledger alias.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |
| `parent_string` | `VARCHAR` | Selected raw parent input or raw parent recorded in the ledger. |
| `normalized_name` | `VARCHAR` | Name after the configured matching transformations. |
| `parent_source` | `VARCHAR` | Type 4 submitted or flagged Type 1A reported fill. |
| `submitted_conflict` | `BOOLEAN` | More than one meaningful normalized Type 4 parent. |
| `reported_conflict` | `BOOLEAN` | Multiple meaningful Type 1A parents where no Type 4 name is usable. |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `match_kind` | `VARCHAR` | Current name, former name or approved ledger alias. |
| `matched_name` | `VARCHAR` | Raw matching SEC alias or ledger parent string. |
| `name_from` | `VARCHAR` | SEC start timestamp for a former alias. |
| `name_to` | `VARCHAR` | SEC end timestamp for a former alias. |
| `ledger_row` | `INTEGER` | Original row number in the operative ledger, including its header. |
| `approved` | `VARCHAR` | Ledger approval marker. Only Y is applied. |
| `issuer` | `VARCHAR` | Current issuer name in cached SEC submissions. |
| `pool` | `VARCHAR` | Frozen issuer pool label. ALL combines the three pools. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `first_10k_year` | `INTEGER` | Calendar year of the first observed original 10-K. |
| `last_10k_year` | `INTEGER` | Calendar year of the last observed original 10-K. |
| `inside_former_interval` | `BOOLEAN` | Whether RY is inside the former-name calendar-year interval. Null for other match types. |
| `in_date_window` | `BOOLEAN` | Candidate is inside the active first and last original 10-K year window. |

### `plant_link_inputs`

One selected parent input and provenance row per TRIFID and RY.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |
| `parent_string` | `VARCHAR` | Selected raw parent input or raw parent recorded in the ledger. |
| `normalized_name` | `VARCHAR` | Name after the configured matching transformations. |
| `parent_source` | `VARCHAR` | Type 4 submitted or flagged Type 1A reported fill. |
| `submitted_conflict` | `BOOLEAN` | More than one meaningful normalized Type 4 parent. |
| `reported_conflict` | `BOOLEAN` | Multiple meaningful Type 1A parents where no Type 4 name is usable. |

### `plant_parent_sources`

One TRIFID and RY with the independent Type 4 submitted and Type 1A reported source values.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `submitted_parent` | `VARCHAR` | Type 4 parent name on the latest submission for the RY. |
| `submitted_normalized` | `VARCHAR` | Normalized Type 4 submitted parent. |
| `submitted_count` | `BIGINT` | Distinct meaningful normalized Type 4 values at the plant-year. |
| `reported_parent` | `VARCHAR` | Type 1A reported parent, used for linking only as the flagged R5 source. |
| `reported_normalized` | `VARCHAR` | Normalized Type 1A reported parent. |
| `reported_count` | `BIGINT` | Distinct meaningful normalized Type 1A values at the plant-year. |

### `plant_year_measurements`

One TRIFID and RY with counts of Type 1A forms and numeric Form R pounds.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `forms` | `BIGINT` | Count of the underlying Type 1A forms. |
| `form_a` | `BIGINT` | Count of Form A records. |
| `onsite_lb` | `DECIMAL(38,9)` | Numeric Form R on-site release pounds. Unverified or unavailable mass is null. |

### `reporting_calendar`

One RY with its formation and TRI availability date.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `hold_start` | `DATE` | January 1 of year t+2. |
| `hold_end` | `DATE` | December 31 of year t+2. |
| `availability_date` | `DATE` | Configured date when the associated TRI RY becomes usable. |

### `sec_exchange`

One row from the SEC exchange roster snapshot.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `name` | `VARCHAR` | Original name string in the table's source. |
| `ticker` | `VARCHAR` | Symbol recorded in the SEC exchange snapshot. |
| `exchange` | `VARCHAR` | Exchange label recorded in the SEC exchange snapshot. |

### `sec_issuers`

One cached filing history summary per CIK.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `pool` | `VARCHAR` | Frozen issuer pool label. ALL combines the three pools. |
| `issuer` | `VARCHAR` | Current issuer name in cached SEC submissions. |
| `sic` | `VARCHAR` | SEC Standard Industrial Classification code. |
| `first_filing` | `VARCHAR` | Earliest observed filing date of any form in the cached history. |
| `last_filing` | `VARCHAR` | Latest observed filing date of any form in the cached history. |
| `first_10k` | `VARCHAR` | Earliest observed original 10-K filing date. |
| `last_10k` | `VARCHAR` | Latest observed original 10-K filing date. |

### `sec_names`

One current or former name under a cached CIK.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `name` | `VARCHAR` | Original name string in the table's source. |
| `name_kind` | `VARCHAR` | Current or former SEC alias. |
| `name_from` | `VARCHAR` | SEC start timestamp for a former alias. |
| `name_to` | `VARCHAR` | SEC end timestamp for a former alias. |

### `sec_revenue_cache_gaps`

One CIK missing a Company Facts member in the cached bulk archive.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `status` | `VARCHAR` | Prior HTTP 404 evidence from the tracked SEC request log, or NOT VERIFIED. |
| `reason` | `VARCHAR` | The bulk archive lacks this CIK member. |

### `sec_revenue_facts`

One distinct qualifying annual reported revenue observation, including SEC provenance.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `fiscal_year` | `INTEGER` | Calendar year of the fiscal period end. |
| `period_start` | `VARCHAR` | Start date of the annual revenue fact duration. |
| `period_end` | `VARCHAR` | End date of the annual revenue fact duration. |
| `filed` | `VARCHAR` | SEC filing date attached to the observed fact. |
| `accession` | `VARCHAR` | SEC filing accession for the fact. |
| `taxonomy` | `VARCHAR` | XBRL taxonomy containing the SEC fact. |
| `tag` | `VARCHAR` | XBRL fact tag tested against the configured candidates. |
| `unit` | `VARCHAR` | Source unit of measure or Company Facts currency code, depending on table. |
| `value` | `DOUBLE` | Numeric revenue fact in its reported currency. |
| `form` | `VARCHAR` | Source form code. TRI rows use R or A and SEC rows use the filing form. |

### `signal_formation_counts`

One formation and signal count, split by lag for M4. Includes zero-count dates.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `signal` | `VARCHAR` | Signal identifier M2, M3 or M4. |
| `m4_entry_lag_days` | `INTEGER` | Enforcement lag in days. Null for M2 and M3. |
| `rows` | `BIGINT` | Number of rows for the indicated signal and date. |
| `issuers` | `BIGINT` | Number of distinct CIKs. |

### `signal_group_coverage`

One observed SIC group and formation with signal issuer counts, split by lag for M4.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `signal` | `VARCHAR` | Signal identifier M2, M3 or M4. |
| `m4_entry_lag_days` | `INTEGER` | Enforcement lag in days. Null for M2 and M3. |
| `eligible_issuers` | `BIGINT` | Count of eligible issuers for the table's group and formation. |

### `signal_m2`

One eligible within-group intensity observation per CIK and formation.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `hold_start` | `DATE` | January 1 of year t+2. |
| `hold_end` | `DATE` | December 31 of year t+2. |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `log_intensity` | `DOUBLE` | Natural log of strictly positive intensity. |
| `revenue_unit` | `VARCHAR` | Currency unit of the selected revenue fact. |
| `group_size` | `BIGINT` | Count of eligible issuers in the formation and two-digit SIC group. |
| `intensity_rank` | `BIGINT` | Ordinal within-group position, with CIK as the tie-break. |
| `group_partition` | `VARCHAR` | Half or tercile, based on eligible group size. |
| `group_bucket` | `BIGINT` | Ordinal half or tercile index. |
| `tri_available_date` | `DATE` | Availability date of the TRI measure or attributed prior-year link. |
| `revenue_available_date` | `DATE` | Selected revenue fact filing date. |
| `latest_input_date` | `DATE` | Latest relevant input availability date for the signal or its qualifying evidence. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |

### `signal_m3`

One eligible fixed-cohort on-site change observation per CIK and formation.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `hold_start` | `DATE` | January 1 of year t+2. |
| `hold_end` | `DATE` | December 31 of year t+2. |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `qualifying_plants` | `BIGINT` | Distinct plants in the fixed, qualifying six-year cohort. |
| `recent_mean_lb` | `DOUBLE` | Mean observed numeric annual cohort pounds from t-2 through t. |
| `prior_mean_lb` | `DOUBLE` | Mean observed numeric annual cohort pounds from t-5 through t-3. |
| `recent_numeric_years` | `BIGINT` | Count of numeric annual sums in the recent window. |
| `prior_numeric_years` | `BIGINT` | Count of numeric annual sums in the preceding window. |
| `latest_input_date` | `DATE` | Latest relevant input availability date for the signal or its qualifying evidence. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `log_change` | `DOUBLE` | Natural log of recent mean pounds divided by the preceding mean. |

### `signal_m4`

One dated enforcement count per CIK, formation, event definition, penalty band and lag.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `formation_date` | `DATE` | Configured decision date for the signal, or associated date in the issuer-year calendar. |
| `hold_start` | `DATE` | January 1 of year t+2. |
| `hold_end` | `DATE` | December 31 of year t+2. |
| `cik` | `VARCHAR` | SEC Central Index Key, with leading zeros preserved. |
| `sic2` | `VARCHAR` | Two-character SIC industry grouping. |
| `date_definition` | `VARCHAR` | Settlement entered, settlement lodged or complaint filed. |
| `penalty_band` | `VARCHAR` | Category from the numeric penalty sum, or unverified penalty. |
| `m4_entry_lag_days` | `INTEGER` | Scenario lag in calendar days after the event. |
| `snapshot_date` | `DATE` | Date of the cached ECHO and FRS snapshot. Historical case entry timing is NOT VERIFIED. |
| `latest_case_available_date` | `DATE` | Latest event-plus-lag date across counted cases. |
| `cases` | `BIGINT` | Distinct cases for this CIK, formation, lag, event definition and penalty band. |
| `latest_input_date` | `DATE` | Latest relevant input availability date for the signal or its qualifying evidence. |
| `fill_used` | `BOOLEAN` | At least one selected link used the permitted R5 source, at the table's grain. |

### `tri_type1a`

One raw TRI Type 1A form with selected source fields and numeric on-site pounds.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `source_row` | `INTEGER` | Text member line number including its header. |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `form_id` | `VARCHAR` | TRI document control number, when supplied. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `facility` | `VARCHAR` | TRI facility name. |
| `state` | `VARCHAR` | TRI facility state. |
| `naics` | `VARCHAR` | Primary facility NAICS reported in Type 1A. |
| `chemical` | `VARCHAR` | TRI reported chemical or category name. |
| `cas` | `VARCHAR` | TRI Chemical Abstracts Service number or category identifier. |
| `form` | `VARCHAR` | Source form code. TRI rows use R or A and SEC rows use the filing form. |
| `unit` | `VARCHAR` | Source unit of measure or Company Facts currency code, depending on table. |
| `onsite_raw` | `VARCHAR` | Raw on-site release total in the source unit from Type 1A. |
| `offsite_disposal_raw` | `VARCHAR` | Raw off-site disposal total in the source unit. |
| `reported_parent` | `VARCHAR` | Type 1A reported parent, used for linking only as the flagged R5 source. |
| `standardized_parent` | `VARCHAR` | Type 1A standardized parent retained in raw data. |
| `onsite_lb` | `DOUBLE` | Numeric Form R on-site release pounds. Unverified or unavailable mass is null. |
| `conversion_status` | `VARCHAR` | Converted, excluded form, missing quantity or unverified unit. |

### `tri_type4`

One raw TRI Type 4 facility record with selected submitted fields.

| Column | DuckDB type | Meaning |
| --- | --- | --- |
| `source_row` | `INTEGER` | Text member line number including its header. |
| `ry` | `INTEGER` | Calendar TRI reporting year. |
| `trifid` | `VARCHAR` | TRI facility identifier. |
| `submitted_facility` | `VARCHAR` | Type 4 facility name on the latest submission for the RY. |
| `submitted_parent` | `VARCHAR` | Type 4 parent name on the latest submission for the RY. |
| `submitted_standardized_parent` | `VARCHAR` | Type 4 submitted standardized parent. Retained as a raw field. |
| `submitted_parent_db` | `VARCHAR` | Type 4 submitted parent Dun and Bradstreet number. |
| `first_ry` | `VARCHAR` | First reporting year stated by EPA Type 4. |
| `last_ry` | `VARCHAR` | Latest reporting year stated by EPA Type 4. |
| `forms_submitted` | `VARCHAR` | Count of forms submitted in the Type 4 reporting year. |
| `registry_id` | `VARCHAR` | EPA Facility Registry Service identifier. |

## Housekeeping CSVs

### `ambiguity_by_ry.csv`

| Column | Meaning |
| --- | --- |
| `ry` | Calendar TRI reporting year. |
| `plant_years` | Number of distinct plant-years at the reported grain. |
| `onsite_lb` | Numeric Form R on-site release pounds. Unverified or unavailable mass is null. |
| `config_sha256` | SHA-256 of the effective configuration used for this report. |

### `ambiguity_dropped_issuers.csv`

| Column | Meaning |
| --- | --- |
| `cik` | SEC Central Index Key, with leading zeros preserved. |
| `issuer` | Current issuer name in cached SEC submissions. |
| `pool` | Frozen issuer pool label. ALL combines the three pools. |
| `issuer_years_lost` | Distinct baseline reporting years lost by this dropped candidate. |
| `plant_years_held_out` | Distinct ambiguous plant-years associated with the dropped CIK. |
| `onsite_lb_held_out` | Pounds on ambiguous plant-years associated with the dropped CIK. |
| `config_sha256` | SHA-256 of the effective configuration used for this report. |

### `ambiguity_parent_candidates.csv`

| Column | Meaning |
| --- | --- |
| `parent_string` | Selected raw parent input or raw parent recorded in the ledger. |
| `cik` | SEC Central Index Key, with leading zeros preserved. |
| `issuer` | Current issuer name in cached SEC submissions. |
| `first_10k_year` | Calendar year of the first observed original 10-K. |
| `last_10k_year` | Calendar year of the last observed original 10-K. |
| `candidate_plant_years` | Distinct ambiguous plant-years at which the CIK competed for this parent. |
| `config_sha256` | SHA-256 of the effective configuration used for this report. |

### `ambiguity_parent_counts.csv`

| Column | Meaning |
| --- | --- |
| `parent_string` | Selected raw parent input or raw parent recorded in the ledger. |
| `plant_years` | Number of distinct plant-years at the reported grain. |
| `onsite_lb` | Numeric Form R on-site release pounds. Unverified or unavailable mass is null. |
| `config_sha256` | SHA-256 of the effective configuration used for this report. |

### `companyfacts_gaps.csv`

| Column | Meaning |
| --- | --- |
| `cik` | SEC Central Index Key, with leading zeros preserved. |
| `pool` | Frozen issuer pool label. ALL combines the three pools. |
| `sic` | SEC Standard Industrial Classification code. |
| `has_original_10k` | Whether any original 10-K appears in the cached filing history. |
| `active_issuer_years` | Count of active offset-0 fill-on links at issuer-year grain. |
| `config_sha256` | SHA-256 of the effective configuration used for this report. |

### `companyfacts_requests.csv`

| Column | Meaning |
| --- | --- |
| `cik` | SEC Central Index Key, with leading zeros preserved. |
| `url` | SEC endpoint requested for this CIK. |
| `http_status` | HTTP response status for the request. |
| `result` | Request disposition. |
| `details` | Observed request error or result detail. |
| `config_sha256` | SHA-256 of the effective configuration used for this report. |

### `companyfacts_issuer_year_coverage.csv`

| Column | Meaning |
| --- | --- |
| `cik` | SEC Central Index Key, with leading zeros preserved. |
| `ry` | Calendar TRI reporting year. |
| `pool` | Frozen issuer pool label. ALL combines the three pools. |
| `sic` | SEC Standard Industrial Classification code. |
| `revenue_status` | Available, missing Company Facts member, or no qualifying fiscal-year fact. |
| `config_sha256` | SHA-256 of the effective configuration used for this report. |

### `unrecognized_tri_units.csv`

| Column | Meaning |
| --- | --- |
| `trifid` | TRI facility identifier. |
| `ry` | Calendar TRI reporting year. |
| `chemical` | TRI reported chemical or category name. |
| `cas` | TRI Chemical Abstracts Service number or category identifier. |
| `unit` | Source unit of measure or Company Facts currency code, depending on table. |
| `onsite_raw` | Raw on-site release total in the source unit from Type 1A. |
| `offsite_disposal_raw` | Raw off-site disposal total in the source unit. |
| `form_id` | TRI document control number, when supplied. |
| `config_sha256` | SHA-256 of the effective configuration used for this report. |

Sources for raw field definitions. [TRI Basic Plus](https://www.epa.gov/toxics-release-inventory-tri-program/tri-basic-plus-data-files-calendar-years-1987-present) · [ICIS-FE&C dictionary](https://echo.epa.gov/tools/data-downloads/icis-fec-download-summary) · [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

## Review scenarios

The active `issuer_year` table adds `revenue_non_usd` (BOOLEAN). It is true when a matched revenue fact is in a currency other than USD. With `usd_only=true`, `intensity` and `log_intensity` are null for those rows. The matched fact, currency, filing date, accession and historical coverage flags are retained. Currency conversion is NOT VERIFIED. The panel's historical `analysis_eligible` flag continues to measure fact and positive-release coverage.

`m2_review_membership` is an internal DuckDB table, one row per qualifying issuer, formation and grouping scenario. It carries the two-digit or merged division group key, size, log intensity, partition, bucket and scenario hash. `m3_relaxed_plants` and `signal_m3_relaxed` have the same layouts as their strict equivalents. A plant must report and have the same resolved CIK in each of the six consecutive reporting years. The relaxed cohort has no ten-year history requirement.

The review tables below are also exported to CSV. Counts are integers. Dates are ISO 8601. A blank share means its denominator is zero. A blank threshold date means no audited formation met the threshold. Each row's `config_sha256` records the effective build and scenario settings. The top-level metadata hash identifies the build that generated the reports.

| Table | Grain and fields |
| --- | --- |
| `s1_currency_coverage` | Non-USD matched `issuer_years` and distinct `issuers` by `currency` and reporting year (`ry`). A blank year gives a currency subtotal. Blank currency and year give the grand total. |
| `s1_currency_eligibility` | Eligible issuers by formation and `usd_only`. Eligibility precedes the group-size minimum. |
| `s2_grouping_summary` | Per formation and grouping, counts of used groups, issuers in and outside used groups, and tercile and half groups. |
| `s2_merged_groups` | One attempted pool per formation and division with at least two undersized groups with eligible issuers. `components` encodes two-digit SIC and eligible count as `SIC=count`. `used` indicates the pool met the minimum size. |
| `s3_m3_coverage` | Per formation and strict or relaxed scenario, issuers with a qualifying change measure and plants in those issuers' cohorts. |
| `s3_m3_first_100` | First audited formation with at least 100 qualifying issuers for each M3 scenario. |
| `s4_m2_dispersion` | Per formation and grouping, the median, minimum and maximum sample standard deviation of log intensity across used groups. |
| `s4_m2_transitions` | Per pair of consecutive formations and grouping, counts of overlapping issuers in each prior and current half or tercile bucket pair. Zero cells are explicit. |
| `s4_m2_persistence` | Counts of overlapping issuers, issuers in tercile groups at both dates and issuers staying in the same tercile. The share uses the issuers in tercile groups at both dates as its denominator. |
| `s4_m2_group_turnover` | Per pair of consecutive formations and grouping, counts of distinct group keys entering and leaving the set of used groups. |
| `s4_m3_sign_persistence` | Per pair of consecutive formations and M3 scenario, counts of overlapping issuers and issuers with the same sign of change, plus their share. Zero is a separate sign. |
| `s5_screen_population` | Per formation and grouping, eligible, comparison, highest-bucket, retained and outside-group issuer counts and the outside-group share. Comparison-set flag counts cover Type 1A fill, ambiguous plant-years held out, a different revenue filing and unverified filing comparison. |
| `s6_enforcement_comparison` | Per formation, grouping, lag and event definition, comparison-set issuers with at least one eligible case and issuers with none. `snapshot_date` is the ECHO and FRS snapshot. |

The S5 filing flag compares the selected revenue accession with the most recent qualifying annual revenue-fact accession filed strictly before formation for the same issuer and fiscal-end year in the cache. Same-day ties use the accession string. This measures the effect of the fact selection rule. Coverage of annual filings with no qualifying cached revenue fact is NOT VERIFIED. The division merge uses the published SIC major group mapping. Unmapped and nonclassifiable codes cannot enter a division pool. [OSHA SIC Manual](https://www.osha.gov/data/sic-manual)

## Phase 3b financial and survivorship tables

The active M3 output uses the six-year rule. The default strict alternative is `signal_m3_strict` and its plant cohort is `m3_qualified_plants_strict`. The `alternate_fill` schema has its own links, panel and dependent signals and reports. Its effective config hash appears in the metadata sidecar. B1 fill counts report both settings at the active offset.

| Table | Grain and fields |
| --- | --- |
| `sec_financial_filing_cache` | Cached annual filings and observed Item 1.03 8-K filings. Stores CIK, accession, form, filing date, report date and cached item codes. `sec_annual_filings` and `sec_bankruptcy_items` store the relevant subsets. |
| `financial_observations` | One distinct qualifying source fact. Includes CIK, concept family, taxonomy, exact tag, tag priority, unit, value, accession, form, filed, period start and observation end. Monetary observations are USD. Share quantities use shares. Flow periods are 320 to 390 days. |
| `financial_share_cover_status` | Cover-share observation per accession and latest observed measurement date, with the annual report period from cached submissions and a status. The archive does not expose identifiable class contexts in the matched cover records. Multiple differing cover values for that date are held out with share-class breakdown NOT VERIFIED. |
| `financial_candidates` | Candidate per issuer, field, exact fiscal period end and accession. Stores source lineage and the reported value or same-filing liability derivation. Direct liabilities precede the current-plus-noncurrent derivation and assets-minus-equity derivation within a filing. `fallback_shares` identifies the diluted weighted-average tag. |
| `financial_inputs` | Selected point-in-time candidate for each issuer, formation, field and current or prior fiscal-end calendar year. `availability_date` equals the source filing date. Choices use the latest eligible filing for the selected fiscal period end. Same-day filing ties use accession. `derived_liabilities` indicates either same-filing derivation. |
| `financial_metrics` | One issuer and formation with a cached financial input. A5 and A10 use the immediately preceding fiscal-end calendar year. A6 and A9 use revenue, A7 and A8 use year-end assets. `*_reason` records missing inputs or a nonpositive denominator. `staleness_months` measures complete months since fiscal end. `fallback_shares` covers either share input used. |
| `financial_comparison` and `financial_score_scenarios` | Membership from the M2 used groups under both grouping and fill settings, and the four effective financial score scenario hashes. |
| `financial_score` | A complete issuer-formation observation for a grouping and fill scenario. Stores the group, A5 through A10, oriented average-rank percentiles, five bucket values, primary score, equal-metric and five drop-one-bucket scores, plus observation and filing flags. Groups with a single complete case have no defined percentile. |
| `altman_zdp` | One issuer and formation with current-period benchmark inputs. Stores X1 through X4, Z-double-prime, latest input availability and fiscal period end. X4 uses the `StockholdersEquity` tag and the selected total-liabilities value. |
| `b5_outlier_observations` and `b5_release_trace` | The B5 fill-on diagnostic observations and source-unit evidence. The report displays at most five selected observations in CIK order. Annual anomaly counts and group sensitivity are available under both fill settings. |
| `t5_exited` | One issuer and fill setting with a valid link and latest original 10-K before 2024. Stores the last scored primary-group formation on or before that date, complete months to the filing, score and intensity percentiles among all scored group members, the benchmark, observed Item 1.03 flag and coverage reason. The fifth is `min(5, floor(5 * percentile) + 1)`. |

A5 is revenue growth, A6 operating income over revenue, A7 net income over year-end assets, A8 liabilities over assets, A9 operating cash flow over revenue, and A10 annual-filed shares growth. A10 can use the flagged diluted-share fallback for either period. The prior-period share count must come from that period's own annual filing. Mixed share bases can occur and are flagged. Percentile orientation is inverted for A8 and A10. The main score averages growth, profitability, cash generation, balance sheet and dilution.

B2 coverage counts raw observed tag variants and selected facts at each formation. B3 coverage counts metric gaps, with overlaps possible, and separately counts complete cases without scored peers. B4 coverage counts the four benchmark terms and available benchmarks. B5 jumps compare adjacent years only and count a given issuer-year once per flag. Revenue comparisons require USD in both years. The adjacent denominator must be positive and the low-ratio test requires a nonnegative numerator. B6 reports counts only. A cached Item 1.03 flag records an observed filing. The exit rule uses last original annual filing date as its definition.

## Phase 3c measurement refinements

`financial_inputs` retains separate `shares_diluted`, `shares_cover` and legacy `shares` families. The diluted family uses the annual US GAAP diluted-share tag and each period's own annual filing. The cover family retains the Phase 3b accession and class verification rules. The new A10 selects one basis for both consecutive fiscal years. `share_growth_method` identifies the pair as `diluted` or `cover_page_fallback`. `fallback_shares` is true for an A10 cover pair. `a10_previous` and `fallback_shares_previous` preserve the Phase 3b rule and flag.

`operating_income_fallback` carries the exact component tags, accession and rule. Components must have the same filing, unit and flow period. The first rule is `pretax_plus_interest`, followed by `revenue_minus_costs`. Financial metrics use `OperatingIncomeLoss` if available and record use of a proxy in `operating_income_derived` and `operating_income_rule`. `a6_strict` retains the reported-only input. The Altman operating-income input remains reported-only.

`financial_score` adds `score_previous_a10` and `score_strict_a6`. Each changes one definition at a time and recomputes all percentiles in its own scored peer group. The corresponding private `financial_score_previous_a10` and `financial_score_strict_a6` tables also retain cases present only in a sensitivity.

| Tables | Grain and fields |
| --- | --- |
| `c1_share_coverage` | Per formation, grouping and fill, scored and missing-A10 counts for each definition and the scored cover-pair count. |
| `c2_operating_coverage`, `c2_tag_coverage` | Coverage and scoring gains by operating rule. `gained_scored_peer` is a reported-income case that gains a percentile when its group gains enough complete peers. Candidate tag counts with no qualifying observation are marked NOT VERIFIED. |
| `exclude_gram_records` | Isolated release scenario. Gram-reported values are omitted from the on-site total. Form counts preserve the underlying reporting evidence. A total with no remaining numeric input is null. |
| `min_pounds_floor` | Isolated eligibility scenario. `under_one_pound` flags a known total below one pound. Those rows retain mass and are excluded from M2 membership. |
| `c3_pounds_coverage`, `c3_pounds_persistence` | By formation, grouping and release scenario, comparison and scored counts, group counts, membership movement and same-tercile persistence. Bucket direction refers to higher or lower intensity buckets. Gram-only counts use linked issuer-years with at least one numeric release and all numeric releases reported in grams. The same-tercile share uses issuers assigned to terciles on both consecutive dates. |
| `issuer_ticker_candidates`, `c4_ticker_feasibility` | Current candidate CIK and ticker pairs with their source, source date and exchange snapshot classification. Counts cover the comparison set and financial-score set. The national and nonnational flags can overlap across one issuer's symbols. An unmatched symbol has a snapshot exchange classification of NOT VERIFIED. A collision is a current normalized symbol claimed by two or more CIKs across the frozen pool submissions and full exchange snapshot. |

Financial input, metric, score, score-coverage and dependent exited-registrant tables change under the new methods. The active issuer-year panel and M2, M3 and M4 signal outputs retain the Phase 3b measurement rules. The release scenarios and ticker candidate data are additional tables.

## Phase 4a security and portfolio engine

| Table or output | Grain and fields |
| --- | --- |
| `security_master` | Cached CIK and current ticker candidate, with exchange, source and source date, no-ticker flag, national and nonnational classifications, cached multi-CIK symbol claim and earliest/latest original 10-K years. The history flag is NOT VERIFIED. A CIK without a candidate has one no-ticker row with blank candidate fields. Stored in the local security database. |
| `priced_universe` | One comparison-set CIK with a current ticker candidate per formation, grouping and fill setting. It is based on cached security identity evidence. |
| `survivorship_gap` | Comparison-set, with-ticker and no-ticker counts per formation, grouping and fill. Current-ticker availability is a survivorship proxy. |
| Yahoo cache and manifest | Private monthly pulls retain the serialized provider response and per-symbol SHA-256, version and retrieval timestamp. The loader uses adjusted close and local exchange calendar months. The date review allows one calendar year around the cached first and last original 10-K years. Symbol collisions, out-of-bounds series and unverifiable filing bounds are held out. A CIK uses the first usable national-first, symbol-sorted candidate. The heuristic can reject legitimate predecessor histories. Historical identity is NOT VERIFIED. |
| French Data Library cache and manifest | Exact ZIP bytes, source URL, HTTP Last-Modified or NOT VERIFIED, and SHA-256. Monthly YYYYMM rows are converted from percent to decimal and intersected with momentum and the available price-return calendar. |
| `portfolio_counts` | Per formation and portfolio, counts of eligible, missing formation price, started, exited and months with a return. Includes grouping, fill, M3 rule, enforcement lag, release, link rule, subperiod and screening flags. |
| `monthly_portfolios` | Aggregate observed return per month and portfolio or spread, with issuer count for a long-only series and both leg counts for a spread. Engine output values are decimal returns. |
| `regressions` | Per scenario and series, aligned months, model, annual alpha and 95 percent interval, factor betas, p-values, tracking error, drawdown difference, detectable active return and T1 lock decisions. Alpha, tracking error and detectable return are percentages. Drawdown differences are percentage points. |
| `placebo` | Per primary fill setting, the 1,000-draw seeded within-group shuffle summary including mean, SD, median and 2.5th and 97.5th percentiles of annual alpha. |
| `enforcement_events` | Per fill setting and relative event month from -3 to +3, descriptive counts and mean excess returns for settlement-entered events among the prior formation's comparison-set issuers. |
| `t5_filings_only` | Aggregate counts from the Phase 3c exited-registrant coverage. No financial-market inputs are used for T5. |

The formation rule fixes membership before removing names without formation prices. Weights are equal at formation and drift during the year. A missing return removes the name for the rest of that holding year and renormalizes surviving weights. T2 sorts available M3 change within used comparison groups. T3 reports the dirty-minus-clean tercile spread and the reverse of T1. Holm adjusts T2, the dirty-minus-clean T3 contrast and T4. Long-only regressions subtract RF. Spread returns already net the two legs. Tracking error and drawdown use paired months, with U as the long-only reference. A positive drawdown difference means a larger loss in the first leg.

Newey-West uses six Bartlett-weighted calendar-month lags and a finite-sample correction. Intervals use normal critical values. Annual alpha is 12 times monthly alpha. The detectable return uses residual volatility, sample length, two-sided 5 percent size and 80 percent power. The margin and reference come from the tagged lock.

The M5 sensitivity sums numeric on-site releases and off-site disposal from the same Form R record, with gram conversion. This is a reported-disposal measure. A national double-counting adjustment is NOT VERIFIED. Link rule B uses the earliest cached filing of any form as its lower year and retains the original upper bound. Quintiles screen the highest fifth. The plant-count and Form A sensitivities apply exclusions before rechecking the group minimum. Every locked sensitivity is run with and without fill.

## Phase 4b market data gate

| Output | Grain and fields |
| --- | --- |
| `price_capture` | One aggregate of scope, live-attempted symbols, attempts, returned, empty, errored and unattempted symbols. A returned symbol had a payload with history rows before identity and quality filtering. |
| `formation_coverage` | One December 31 formation, grouping and fill stratum. The comparison set and ticker benchmark come from the Phase 4a security tables. Counts cover any returned candidate, December formation price, all 12 next-year months, observed early series end and no usable formation price. Unknown candidate outcomes are counted separately. |
| `ticker_reuse` | Distinct symbols with a filing-year conflict and affected issuer-formations, once across the sample and summed across grouping/fill strata. These are date-bound flags from the existing one-year allowance. |
| `series_quality` | Counts of returned series with duplicate source dates or calendar months, nonpositive close fields, internal gaps, adjusted-close differences and consecutive-month threshold violations. Also counts flagged series-month observations and distinct flagged calendar months. |
| `factor_quality` | Per French Data Library file, first and last monthly dates, row and missing-field counts, months with any field past the absolute 50 percent threshold, Last-Modified and SHA-256. FF5 field counts include RF. |
| `overlap` | Number of distinct formations with all holding months represented in both complete factor calendars, last calendar month shared with at least one usable price series, and inclusive calendar months from January 2012 through that endpoint. |
| `blocked_hosts` | Explicit provider proxy denials and the recorded host and error. |

The gate holds out symbols with cached collisions, filing-year conflicts or unknown filing-year bounds. Selection among the remaining candidates follows the Phase 4a national-first, symbol-sorted rule. A usable month has a unique positive adjusted close. All ambiguous duplicate months are excluded from formation and gap checks. The capture month is excluded from formation coverage and consecutive-month threshold checks. A holding-year end requires a December formation quote and a final observed month in January through November before the shared completed-price edge. Histories reaching the shared edge are right-censored. Full-year counts reflect all 12 observed holding months plus the formation quote. The no-usable-price count excludes unresolved candidate cases. Aggregate checks compare each series independently and persist counts without retaining the size of any observed price change.
