# Build the pollution data layer

Use Python 3.12 and install the pinned dependency with `python -m pip install -r requirements.txt`. Run the commands below from the repository root. The Makefile uses `.venv/bin/python` when present. Set `PYTHON` to select a different interpreter.

```sh
make test
make rebuild
make test-build
```

The rebuild reads the existing cache at `data/raw_samples/`. That cache includes the TRI Basic Plus archives, FRS, ECHO ICIS-FE&C, SEC submissions and Company Facts, and the exchange snapshot. The [load manifest](../../outputs/load_manifest.csv) lists all source paths and SHA-256 checksums. The build writes `data/build/pollution.duckdb` and small tables under `outputs/`. Raw files and the database are Git-ignored. `make clean` removes the generated database. The housekeeping CSVs are report snapshots. The loader uses the tracked Company Facts request log for prior HTTP 404 evidence. [Request log](../../outputs/companyfacts_requests.csv)

The default active link config uses lower offset 0 and the R5 fill from RY2021. For an alternative, run `make rebuild ARGS='--lower-offset 1 --no-fill'`. The build produces the link and panel scenario comparisons for every offset and fill combination. The production panel and signals use the active configuration. [Configuration](../../config/pollution.yaml) · [Link scenarios](../../outputs/link_summary.csv) · [Panel scenarios](../../outputs/panel_scenarios.csv)

- `issuer_master` provides SEC identity, filing history and exchange snapshot metadata.
- `plant_company_links` has one plant-year per row, with a resolved CIK only when one candidate passes the date window. `ambiguous_plant_links` stores competing candidates. `plant_link_candidates` records the name, dates and provenance used to evaluate each candidate.
- `issuer_year` contains Form R on-site pounds, facility and fill coverage, and a selected fiscal-year revenue fact. Analysis eligibility means a matching fiscal revenue fact and positive pounds. The selected filing date and TRI availability must both precede formation for M2.
- `signal_m2`, `signal_m3` and `signal_m4` contain dated SIC-group intensity positions, same-plant change and dated enforcement counts, respectively. Each row records the January 1 through December 31 holding period following formation. TRI becomes usable December 1 preceding the December 31 formation. [Reconciliation](reconciliation.md) · [Data dictionary](data_dictionary.md)

`make test-build` checks the default cached build. To compare file hashes with a second complete rebuild, supply its output directory as shown below.

```sh
make rebuild ARGS='--database /tmp/replay-pollution.duckdb --outputs /tmp/replay-pollution'
POLLUTION_REPLAY_OUTPUTS=/tmp/replay-pollution make test-build
```

DuckDB tables store the active config SHA-256 in table comments. Rebuild CSVs carry the hash through [table metadata](../../outputs/table_metadata.json), and scenario rows also record their scenario hash. Housekeeping CSVs include their own config hash column.

## Review scenarios

The active build applies `usd_only: true` to M2. It keeps the original matched fact and sets `revenue_non_usd` on the panel. A selected non-USD fact supplies no intensity under the default. Set `usd_only` to false in a copy of the config and pass it with `--config` to use reported currencies without conversion. The default grouping uses two-digit SIC. The division merge is a sensitivity scenario. M3 now defaults to the six-year relaxed cohort. The strict ten-year history rule remains a sensitivity scenario. M4 reports both 0-day and 90-day lags using the November 25, 2026 snapshot. Historical case entry timing is NOT VERIFIED. [Review bundle](review_bundle_s4.md) · [Review report schemas](data_dictionary.md#review-scenarios)

The review CSVs are aggregates and carry an effective scenario hash in each row. M2, M3 and M4 keep their existing technical tables for downstream build operations. The review bundle reports only aggregate counts, shares and dispersion.

The USD-only change affects M2 eligibility in the 2023 formation. The affected issuer-year was outside the primary used groups. The active M2 and M4 signal CSVs match their F6 versions byte for byte. The strict M3 sensitivity reproduces the F6 M3 export. The pre-review replay recreates the F6 output contract and writes to separate paths. The test suite compares those files with the SHA-256 hashes recorded from the F6 commit.

```sh
make rebuild ARGS='--f6-compat --database /tmp/f6.duckdb --outputs /tmp/f6-outputs'
POLLUTION_REPLAY_OUTPUTS=/tmp/replay-pollution POLLUTION_F6_OUTPUTS=/tmp/f6-outputs make test-build
```

## Phase 3b financial build

The default comparison set is eligible issuers in used two-digit SIC groups with at least ten eligible issuers, using USD revenue and the approved blank-parent fill. The division merge and alternate fill calculations use the same financial rules. The default database stores the no-fill replay in `alternate_fill`, with its own effective config hash in the metadata sidecar. The existing flag can make no fill active and retain the fill-on replay in that schema.

```sh
make rebuild ARGS='--no-fill --database /tmp/no-fill.duckdb --outputs /tmp/no-fill'
```

The build reads cached Company Facts and annual filing metadata from cached SEC submissions. The financial cutoff includes filings dated on the formation day. The technical score, benchmark and exited-registrant tables stay in DuckDB. The review exports contain aggregate counts. The five permitted diagnostic observations appear in B5 of the review bundle. [Phase 3b review](review_bundle_3b.md) · [Financial schema](data_dictionary.md#phase-3b-financial-and-survivorship-tables)

## Phase 3c measurement refinements

The active financial score uses year-over-year growth from a complete pair of annual diluted share observations. It uses a complete pair of cover-page share observations as the flagged fallback. A6 uses reported operating income when available and otherwise tests two same-filing derivations. The prior A10 and strict A6 sensitivities are scored separately so each has its own complete-case peer group.

The active M2 and M3 definitions and CSVs are unchanged from Phase 3b. The release-unit and one-pound sensitivities live in separate DuckDB schemas named `exclude_gram_records` and `min_pounds_floor`. Both regenerate their panel, group tables and financial scores at the active fill setting. Their effective config hashes are in the metadata sidecar.

Ticker feasibility uses the frozen November 24, 2026 submissions and exchange cache. It measures whether a current symbol could plausibly be passed to a vendor. Availability of vendor history and historical ticker reuse are NOT VERIFIED. [Phase 3c review](review_bundle_3c.md) · [Measurement schemas](data_dictionary.md#phase-3c-measurement-refinements)

## Phase 4a preregistration and offline validation

The local `prereg-lock-2026-11-27` tag anchors `lock.yaml` and `lock_manifest.json`. The real entry point and both loaders check the tag, its ancestry, the lock SHA-256 and locked status before opening market inputs. The security master uses the cached issuer and exchange tables. It can be rebuilt independently of market data.

```sh
PYTHONPATH=src python -m pollution_screener.backtest.security
```

Run synthetic validation in a cache-free checkout with the pinned Python environment.

```sh
PYTHONPATH=src python -m pollution_screener.backtest --synthetic --output /tmp/pollution-synthetic
```

Synthetic mode checks `data/backtest_cache` and the legacy audit market-cache directories before generating inputs. It labels every output `synthetic`. Local real-mode caches and aggregate run directories are Git-ignored. Yahoo caching is for personal use. The Phase 4a verification used invented market fixtures throughout. Live vendor behavior, ticker ownership over time and real coverage are NOT VERIFIED. [Phase 4a review](review_bundle_4a.md)

## Phase 4b market data gate

The market data gate checks the existing preregistration tag and lock before opening caches or making any request. It uses the private security database for the union of current ticker candidates under both groupings and fill settings. It writes aggregate coverage and data-quality counts.

Run from a personal-use checkout that contains the preregistration tag and has the non-market build cache available. Install the pinned environment, build the offline security database, and run the gate.

```sh
python -m pip install -r requirements.txt
PYTHONPATH=src python -m pollution_screener.backtest.security
python scripts/load_real_market_data.py
python scripts/load_real_market_data.py --cache-only
```

The last command verifies and reads existing files without making requests. Yahoo uses batches of up to 20 symbols with at least one second between symbol attempts, a five-second pause between batches and a ten-second pause before the single permitted retry. A proxy denial stops new requests to that provider. The other provider can be processed independently. Price pulls, factor ZIPs and their SHA-256 manifests stay under `data/backtest_cache/`. The gate writes aggregate tables under `outputs/market_data_gate/`. These local folders are Git-ignored. Personal-use Yahoo files stay private. Synthetic mode requires a separate cache-free checkout. [Phase 4b review](review_bundle_4b.md)

## Phase 4b2 filing-year calibration

Run the dates-only diagnostic after the Phase 4b cache-only report exists.

```sh
python scripts/diagnose_market_identity.py
```

The diagnostic verifies the lock, projects the Yahoo Date column, checks SEC filing-cache provenance and writes aggregate tables under the ignored `outputs/market_identity_dates/` path. The original rule and cached histories stay in place. A date present in the raw cache can differ from a previously usable quote date because this diagnostic does not inspect numerical fields. The optional `--retry-missing` flag contacts Yahoo through the pinned client for absent histories only. It records outcome counts and retains no new series. Original Phase 4b per-symbol exception types are NOT VERIFIED because the old capture saved only aggregate error counts. [Phase 4b2 review](review_bundle_4b2.md)
