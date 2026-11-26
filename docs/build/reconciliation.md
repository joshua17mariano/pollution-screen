# Loader reconciliation

The cached November 2025 EPA extracts produced 1,216,082 Type 1A rows and 33,757 distinct TRIFIDs. All annual Type 1A and Type 4 row counts matched the prior audits. The ICIS case master produced 137,209 rows and the FRS TRIS filter produced 78,990 program-link rows. [Audit and build counts](../../outputs/load_reconciliation.csv) · [Source counts and SHA-256 hashes](../../outputs/load_manifest.csv)

The Type 1A loader preserved three Form R rows with unrecognized unit labels, PBT, TRI and NO. Their numeric conversion is NOT VERIFIED. Raw values remain in `tri_type1a` with `conversion_status = 'unverified unit'` and a null on-site pound value. Form A is excluded from numeric conversion and numeric zeros remain intact.

There are 4,907 issuer histories. The annual revenue scan loaded 111,227 annual observations for the specified tags, periods and filing forms. Company Facts availability is NOT VERIFIED for 600 pool CIKs with no cached JSON member. Their CIKs are listed in the DuckDB table `sec_revenue_cache_gaps`.

Run `make rebuild` from the checkout with the existing .venv or a Python environment installed from `requirements.txt`. The cached extraction paths are relative to `data/raw_samples/`. The DuckDB database is generated at `data/build/pollution.duckdb`. Raw inputs and the generated database are ignored by Git. `make clean` removes the generated database.
