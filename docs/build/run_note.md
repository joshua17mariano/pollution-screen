# M1 to M3 run note

Build date November 26, 2026, Pacific time. Approximately 14 minutes elapsed, including the loader and full rebuild. Credits used are NOT VERIFIED because no meter was exposed. The run made zero SEC requests.

M1, M2 and M3 are complete. M4, M5 and M6 are NOT STARTED. Python 3.12.14 and DuckDB 2.0.1 were used. The synthetic test suite and a full rebuild passed. The final database and CSV metadata were checked, including every link scenario, config hashes, alias approvals and held-out plants.

The commits are local. The cached EPA and SEC inputs and generated database are Git-ignored. Existing audit files were preserved. [Reconciliation](reconciliation.md) · [Load manifest](../../outputs/load_manifest.csv) · [Scenario summary](../../outputs/link_summary.csv)

# H1 to H4 and M4 to M6 run note

Build date November 26, 2026, Pacific time. Approximately 18 minutes elapsed. Credits used are NOT VERIFIED because no credit meter was exposed. The run made 14 new SEC requests for active cache gaps. Each returned HTTP 404 and no revenue facts were added.

H1 through H4 and M4 through M6 are complete. No step in this session is marked NOT STARTED. Two independent complete builds produced identical SHA-256 hashes for all 12 generated CSVs and the metadata sidecar. All 19 synthetic and cached-build tests passed, including the deliberately broken timing fixture. That run produced zero rows in each signal table under the original timing rules.

The three prior build commits and seven follow-up commits are local. Raw data and the generated DuckDB remain Git-ignored. Existing audit files were preserved. [Build instructions](README_build.md) · [Reconciliation](reconciliation.md) · [SEC request log](../../outputs/companyfacts_requests.csv)

# F1 to F6 run note

Completed F1 through F6 on November 26, 2026, Pacific time. The run took approximately 10 minutes. The two complete rebuilds ran in parallel and each took about 5 minutes 16 seconds. Credits used are NOT VERIFIED because the workspace exposes no credit meter. This run made zero SEC requests.

All 24 tests passed with the cached build and independent replay enabled. The two rebuilds produced identical SHA-256 hashes for the 15 generated CSVs and the metadata sidecar. Ordered-content SHA-256 hashes, schemas and table comments also matched for all 48 DuckDB tables. The DuckDB files had different byte-level hashes.

The annual coverage reports span all 15 December 31 formations from 2011 through 2025. M2 size exclusions count groups with 1 to 9 eligible issuers and show zero-eligible groups separately. M3's plant total covers the cohorts of qualifying issuers. M4 reports distinct issuers by event definition, penalty band and entry lag. The historical timing limitation applies to both M4 scenarios. [M2 coverage](../../outputs/m2_formation_summary.csv) · [M3 coverage](../../outputs/m3_formation_summary.csv) · [M4 coverage](../../outputs/m4_formation_summary.csv)
