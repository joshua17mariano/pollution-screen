# Pollution Screen

Would avoiding the companies with the highest reported on-site releases per
dollar of revenue in each industry have cost investors performance? This student
project compares a historical screened portfolio with an unscreened one. Both
start with the same eligible companies and are equally weighted at formation.
The screen removes the highest-intensity third in each eligible industry, or the
highest-intensity half in the smallest eligible groups.

[Open the website after launch](https://joshua17mariano.github.io/pollution-screen/)

## Headline result

This is the preregistered T1 comparison of the screened portfolio minus the
unscreened baseline. Alpha is the estimated difference after adjusting for the
five Fama-French factors, expressed as an annual percentage. The interval uses
Newey-West standard errors with six lags.

| Measure | Value |
| --- | ---: |
| Annual alpha | 0.3487751802801817% |
| 95% confidence interval | -0.31963336203111276% to 1.0171837225914762% |
| Months | 177 |
| First month | 2012-01-01 |
| Last month | 2026-09-01 |
| Locked tolerance | -2.0% |
| Locked reference | -0.9% |

The lower end of the interval is above the locked tolerance, so the screen met
that criterion in this sample. The interval excludes the locked reference, an
investigator calculation based on prior research. It includes zero, so this
study does not establish outperformance. The estimate comes from a historical
simulation and does not establish causation or predict future returns.
[Headline export](exports/site_data/results_headline.json)

## Repository map

| Path | What it contains |
| --- | --- |
| [src/](src/) | Python code for loading cached records, matching facilities and filers, and running the analysis. |
| [tests/](tests/) | Unit tests and checks for builds, data contracts, and the documented headline. |
| [config/](config/) | Build settings and the frozen issuer pool. |
| [outputs/](outputs/) | Build summaries, coverage diagnostics, and reconciliation tables. |
| [exports/](exports/) | Frozen JSON and schemas used by the website. |
| [docs/](docs/) | Build notes, review records, and preregistration documents. |
| [site/](site/) | Static website, local previews, and instructions. |
| [ledger/](ledger/) | Records used to review candidate aliases for name matching. |
| [lock.yaml](lock.yaml) and [lock_manifest.json](lock_manifest.json) | Original analysis specification and its checksum record. |

## Rebuild the database and run tests

From the repository root, use Python 3.12 and the pinned requirements.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make test
```

With the regulatory cache in `data/raw_samples/`, run the following commands.
The rebuild writes `data/build/pollution.duckdb` and summary tables under
`outputs/`. A fresh clone can run the regular tests and build the site from
frozen exports. Tests that need the private database or caches skip under
`make test` when inputs are unavailable. Run the database rebuild and integration
checks only with the regulatory cache. Rebuilding the historical results also
requires the private market inputs. [Build guide](docs/build/README_build.md) ·
[Reconciliation](docs/build/reconciliation.md) · [Site guide](site/README.md)

```sh
make rebuild
make test-build
```

## Preregistration

| Record | Tag | Commit |
| --- | --- | --- |
| [Original lock](lock.yaml) | `prereg-lock-2026-11-27` | `bb2069c649179f6e3030970bbaaff0271aff4413` |
| [Amendment A1](docs/preregistration/amendment_A1.yaml) | `prereg-A1-2026-11-27` | `4cfed346f4c1994c2581529108e6301b96648128` |

The original lock fixed T1, the tolerance, and the reference. A1 narrowed the
date window used to check price identity and kept the original headline and
thresholds. In Git, the original lock is an ancestor of the first committed
price loader and the guarded market-capture commit. A1 is later than those
commits and precedes the locked analysis checkpoints. Git records commit order.
The first local execution time of the return-loading code is **NOT VERIFIED**
by Git history.

Run these commands with the two tags present. Each ancestry check should exit
successfully. The checksum commands check the tagged file contents against the
recorded hashes. [Provenance export](exports/site_data/provenance.json)

```sh
git rev-parse prereg-lock-2026-11-27^{commit} prereg-A1-2026-11-27^{commit}
git merge-base --is-ancestor prereg-lock-2026-11-27 dbb7352cfc788d387283360742f5805d2005ca3b
git merge-base --is-ancestor prereg-lock-2026-11-27 9510951546bf728f6afd4c7db7cee91bf0343962
git merge-base --is-ancestor prereg-A1-2026-11-27 7066f5278171e7551276f22cdb562e9572ded954
git show prereg-lock-2026-11-27:lock.yaml | sha256sum
git show prereg-A1-2026-11-27:docs/preregistration/amendment_A1.yaml | sha256sum
```

Expected SHA-256 values in that order:

- `b8b4e7a7cb39861ff0a17b60f725132b8f21cb21c73c3eff5148107c258672a3`
- `ccca12b68aef8b60e897b51202946ddcf75d621359e565f3e8cc703cfb35e148`

## Data and limitations

EPA TRI supplies reported releases. ECHO supplies enforcement records and FRS
connects facility identifiers. SEC EDGAR supplies filings, company identifiers,
financial facts, and ticker data. Yahoo Finance adjusted prices and Kenneth
French Data Library factors were used in the historical analysis. See the
[Data notice](DATA_NOTICE.md) for the recorded terms.

- Raw EPA and SEC downloads remain in the local cache. They are bulky source snapshots with dataset-specific redistribution or reuse rights unverified.
- Yahoo price files are for personal use. French factor files lack a verified redistribution license. Both caches are excluded.
- The DuckDB database is generated locally from the regulatory cache. The untracked, ignored `docs/audit/` folder contains local audit material and source artifacts. The repository includes only its file inventory and checksums.

The prices are survivors-only and may miss delisted companies. The study covers
eligible domestic SEC annual filers. Reported pounds are not weighted for
toxicity. Matching plant reports to filers by name can make errors. The many
secondary and sensitivity estimates should be read alongside the prespecified
headline and their uncertainty.

## License and credits

The code is licensed under the [MIT License](LICENSE). See the [Data notice](DATA_NOTICE.md)
for third-party data terms. This project is educational and is not investment advice.

The author directed and reviewed the work. AI coding agents wrote code under
written specifications, audits, and tests.
