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

The active build applies `usd_only: true` to M2. It keeps the original matched fact and sets `revenue_non_usd` on the panel. A selected non-USD fact supplies no intensity under the default. Set `usd_only` to false in a copy of the config and pass it with `--config` to use reported currencies without conversion. The default grouping uses two-digit SIC. The division merge and six-year M3 cohort are sensitivity scenarios. M4 reports both 0-day and 90-day lags using the November 25, 2026 snapshot. Historical case entry timing is NOT VERIFIED. [Review bundle](review_bundle_s4.md) · [Review report schemas](data_dictionary.md#review-scenarios)

The review CSVs are aggregates and carry an effective scenario hash in each row. M2, M3 and M4 keep their existing technical tables for downstream build operations. The review bundle reports only aggregate counts, shares and dispersion.

The USD-only change affects M2 eligibility in the 2023 formation. The affected issuer-year was outside the primary used groups. The three active signal CSVs match their F6 versions byte for byte. The pre-review replay recreates the F6 output contract and writes to separate paths. The test suite compares those files with the SHA-256 hashes recorded from the F6 commit.

```sh
make rebuild ARGS='--f6-compat --database /tmp/f6.duckdb --outputs /tmp/f6-outputs'
POLLUTION_REPLAY_OUTPUTS=/tmp/replay-pollution POLLUTION_F6_OUTPUTS=/tmp/f6-outputs make test-build
```
