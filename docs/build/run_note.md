# M1 to M3 run note

Build date November 26, 2026, Pacific time. Approximately 14 minutes elapsed, including the loader and full rebuild. Credits used are NOT VERIFIED because no meter was exposed. The run made zero SEC requests.

M1, M2 and M3 are complete. M4, M5 and M6 are NOT STARTED. Python 3.12.14 and DuckDB 2.0.1 were used. The synthetic test suite and a full rebuild passed. The final database and CSV metadata were checked, including every link scenario, config hashes, alias approvals and held-out plants.

The commits are local. The cached EPA and SEC inputs and generated database are Git-ignored. Existing audit files were preserved. [Reconciliation](reconciliation.md) · [Load manifest](../../outputs/load_manifest.csv) · [Scenario summary](../../outputs/link_summary.csv)

# H1 to H4 and M4 to M6 run note

Build date November 26, 2026, Pacific time. Approximately 18 minutes elapsed. Credits used are NOT VERIFIED because no credit meter was exposed. The run made 14 new SEC requests for active cache gaps. Each returned HTTP 404 and no revenue facts were added.

H1 through H4 and M4 through M6 are complete. No step in this session is marked NOT STARTED. Two independent complete builds produced identical SHA-256 hashes for all 12 generated CSVs and the metadata sidecar. All 19 synthetic and cached-build tests passed, including the deliberately broken timing fixture. The default formations have zero rows in each signal table under the specified availability checks.

The three prior build commits and seven follow-up commits are local. Raw data and the generated DuckDB remain Git-ignored. Existing audit files were preserved. [Build instructions](README_build.md) · [Reconciliation](reconciliation.md) · [SEC request log](../../outputs/companyfacts_requests.csv)
