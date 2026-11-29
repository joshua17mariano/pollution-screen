# Build 5a2 export review

## Card counts

- Cards exported: 382.
- Financial score percentile present: 350.
- `missing_metric`: 32.
- `insufficient_scored_peers`: 0.
- Missing source names: 0. Display names changed: 249.
- `very_small_reported_total`: 8.
- Card-level R6 status remains **NOT VERIFIED** in provenance. The issuer field was removed.

The previous export joined a prefixed financial group key to a bare SIC code. The corrected export uses the stored primary fill-on score group. Display-name rules are documented in the [card schema data dictionary](../../exports/site_data/schemas/cards_2025.schema.json).

## Placebo verification

With seed `20261127`, the guarded local replay matched the committed mean, standard deviation, median, and 2.5th and 97.5th percentiles at their recorded precision for both fill settings. The export contains 1,000 finite draws with fill and 1,000 without fill. The committed placebo summary and other locked outputs were preserved.

## Validation

- Both `make site-data` and `make site-data ARGS=--validate` passed. Two regenerations matched the published bytes. Ordinary regeneration uses the hash-verified draw artifact.
- `make test` reported `Ran 95 tests in 13.058s` and `OK (skipped=16)`.
- `make test-build` with the saved replay fixtures reported `Ran 95 tests in 13.976s` and `OK`.

## File inventory

Total size including schemas is 1,593,631 bytes.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `cards_2025.json` | 573,578 | `0d838a65512e1d3d0e455c8960b6a7786d389a7875c115e18dd7f2601b1296ee` |
| `coverage_by_formation.json` | 17,038 | `e089193bcbd6f6dc0283c37fbc22797e1ac7ae7ea8daf222485c86403676729d` |
| `event_windows.json` | 33,834 | `a3fffaa151f5fb3085a7a14c354936324a5ac6868320154ac4aa289cdfcaa7be` |
| `glossary.json` | 3,131 | `d1fc3daf3544733f299f87eb781f8497d07441e26d2d6c344145cae9fcaebc81` |
| `industries.json` | 2,191 | `281ed40688ca88824775bfdb6e49b556c2afa23c08146477547402dc7f22b6bd` |
| `placebo_draws.json` | 213,275 | `8a607a6b69247eb79018ae8c5f964ec4f099d8285fca0b0a3726528daae1eb8f` |
| `placebo_summary.json` | 2,069 | `d2e2cf1c5adf38c96a31217c9bc2a1c7a945ef06a39ccdb0a22b4c3d8e276dfa` |
| `provenance.json` | 1,721 | `baf3ce0dd4846e2a9d63603f3f08b5b961cd774240bfe3ccb3f07ecf34ef0fbd` |
| `results_headline.json` | 4,609 | `2e29e3d494c5054107c5fad6ed144032b44ae4625e07b02ce83dfe5aef79b63c` |
| `results_robustness.json` | 663,286 | `a9dd3835f84926762975d5cf938b564913cd9a72cb17c944967e069aa3d74258` |
| `results_secondary.json` | 15,239 | `b71367bc61c83a4cffd594955e2d762e41bedd286a1087f572d09239541fac75` |
| `schemas/cards_2025.schema.json` | 8,927 | `5e93dfb7b39557e755c3d259ada420ded38e12badcebbe798772633a9c04b901` |
| `schemas/coverage_by_formation.schema.json` | 4,334 | `a0cbaedeeb64ce5329c4568fc417c371dd262bab389f508ae225444592aa2f68` |
| `schemas/event_windows.schema.json` | 3,239 | `5cf5aff789f0c60932c96e78ed8ee4e0a08b92d367ae5da81fc1d1c476c5efdf` |
| `schemas/glossary.schema.json` | 993 | `ffbf2a9f34714b4c2de86968a1fbf4e336a1c3b60206a0be692e186ada9d2743` |
| `schemas/industries.schema.json` | 1,266 | `048978c4fd026ae0b49e1c5a58200da6f0b1ab9657c46c5bc1209228922003b6` |
| `schemas/placebo_draws.schema.json` | 1,323 | `88678a9f2b093e19eb83febcbcf3da430296559db4ec3c1248d2f4bb9e808b47` |
| `schemas/placebo_summary.schema.json` | 3,396 | `6973adc27cdbaca63854ebbc77b8abf611b5676605d8653c889f19aba6e27fa8` |
| `schemas/provenance.schema.json` | 3,544 | `859ca2eb47ea531dd3ada4f22171e0fe432ac618d670ac9742d5135b6f756049` |
| `schemas/results_headline.schema.json` | 5,093 | `d306393b13b30bcc8ebf6d39d7423e96c87ab57f0872eeeb706da71427bd28da` |
| `schemas/results_robustness.schema.json` | 5,341 | `d7915faec06f5efea53a76668050f92171229569a02e8d17da300f3891711d0e` |
| `schemas/results_secondary.schema.json` | 5,303 | `f7f62960fb8129c7e5e3c41bd52165e5ba1d90528f15bd054ba3ce9c8d934794` |
| `schemas/sources.schema.json` | 1,248 | `0e1df2ac7e663d9d27b937cfce8557010534f6aaf88665332ae09e37f1dac4a5` |
| `schemas/t5_summary.schema.json` | 2,739 | `48acf031930961924b07bd6ca45a884e1af7ccad5cb33b91a667ed0180bccfda` |
| `sources.json` | 3,296 | `dc6d83c8ab3e7dee4e22a64c5d86d60a7e31503bc1f0059268cf0172f0335d94` |
| `t5_summary.json` | 13,618 | `196842e32a9df440f683431bb47385e733115ed0a4b20a7acce4bf13fab239af` |

## Run note

Elapsed through bundle generation was 5 minutes 31 seconds. Credits used are **NOT VERIFIED**. Website implementation and delisting-aware analysis are **NOT STARTED**. The replay used frozen caches. The export made no data-source requests.
