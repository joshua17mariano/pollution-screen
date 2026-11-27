# Build the pollution data layer

Use Python 3.12 and install the pinned dependency with `python -m pip install -r requirements.txt`. Run the commands below from the repository root. The Makefile uses `.venv/bin/python` when present. Set `PYTHON` to select a different interpreter.

```sh
make test
make rebuild
make test-build
```

The rebuild reads the existing cache at `data/raw_samples/`. That cache includes the TRI Basic Plus archives, FRS, ECHO ICIS-FE&C, SEC submissions and Company Facts, and the exchange snapshot. The [load manifest](../../outputs/load_manifest.csv) lists all source paths and SHA-256 checksums. The build writes `data/build/pollution.duckdb` and small tables under `outputs/`. Raw files and the database are Git-ignored. `make clean` removes the generated database. The housekeeping CSVs are report snapshots.

The default active link config uses lower offset 0 and the R5 fill from RY2021. For an alternative, run `make rebuild ARGS='--lower-offset 1 --no-fill'`. The build produces the link and panel scenario comparisons for every offset and fill combination. The production panel and signals use the active configuration. [Configuration](../../config/pollution.yaml) · [Link scenarios](../../outputs/link_summary.csv) · [Panel scenarios](../../outputs/panel_scenarios.csv)

- `issuer_master` provides SEC identity, filing history and exchange snapshot metadata.
- `plant_company_links` has one plant-year per row, with a resolved CIK only when one candidate passes the date window. `ambiguous_plant_links` stores competing candidates. `plant_link_candidates` records the name, dates and provenance used to evaluate each candidate.
- `issuer_year` contains Form R on-site pounds, facility and fill coverage, and a selected fiscal-year revenue fact. Analysis eligibility means a matching fiscal revenue fact and positive pounds. The filing-date and TRI availability fields support separate timing checks.
- `signal_m2`, `signal_m3` and `signal_m4` contain dated SIC-group intensity positions, same-plant change and dated enforcement counts, respectively. With the default calendar and available snapshots, each has a header and zero signal rows. The formation counts and group exclusions record the timing result. [Reconciliation](reconciliation.md) · [Data dictionary](data_dictionary.md)

`make test-build` checks the default cached build. To compare file hashes with a second complete rebuild, supply its output directory as shown below.

```sh
make rebuild ARGS='--database /tmp/replay-pollution.duckdb --outputs /tmp/replay-pollution'
POLLUTION_REPLAY_OUTPUTS=/tmp/replay-pollution make test-build
```

DuckDB tables store the active config SHA-256 in table comments. Rebuild CSVs carry the hash through [table metadata](../../outputs/table_metadata.json), and scenario rows also record their scenario hash. Housekeeping CSVs include their own config hash column.
