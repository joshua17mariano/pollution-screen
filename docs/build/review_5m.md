# Build 5m review

- **License.** Updated `LICENSE` and `docs/build/review_5l.md`. The bracketed author placeholder is absent from all tracked files.
- **Push.** Git verified `origin/work` at `81233d9fc4f33cbb3a62d61cef45fefd724d7a19` before this review was added. Remote `main` and both preregistration tags were unchanged. Repository settings were untouched.

## Fresh clone

| Command or check | Result |
| --- | --- |
| `git clone --no-hardlinks --branch work` | Pass. No local environment, database, private caches, or audit files were present. |
| `python3.12 -m venv .venv` and `.venv/bin/python -m pip install -r requirements.txt` | Pass from an empty package cache. |
| `make test` and `python3.12 scripts/check_readmes.py` | Pass. 90 tests passed, 19 skipped. The checker verified Make targets and 34 repository paths, with documented local inputs and generated paths exempt from fresh-clone existence checks. |
| `git rev-parse`, the three `git merge-base --is-ancestor` commands, and both `git show … \| sha256sum` commands from the README | Pass. Tag IDs, ancestry, and file hashes matched. |
| `npm ci`, `npm run check`, and `npm test` | Pass. npm used an empty cache. All 10 site unit tests passed. |
| `npm run dev` and `ASTRO_TELEMETRY_DISABLED=1 ./node_modules/.bin/astro dev stop` | Pass on rerun. The first HTTP probe timed out during startup. The site README now gives the subpath and shutdown command. |
| `SITE_BASE=/pollution-screen/ npm run build`, `npm run build`, and `npm run preview:build` | Pass. The production prefix was correct. All 24 production files passed the workspace-path and localhost scan. |
| `npm run refresh-data -- ../exports/site_data`, then build, check, and preview | Pass. The copy and manifest were unchanged. |
| `node scripts/check-links.mjs` | Pass. 38 internal links each in the production and offline previews. |
| `node scripts/capture-preview.mjs --5k --loopback` and `node scripts/capture-preview.mjs --5k --production` | Pass. The site README now uses the tested loopback command for the offline preview. |
| `make rebuild` and `make test-build` | **NOT VERIFIED** in the fresh clone. Both require the private regulatory cache. The root README now states which tests skip without private inputs. |

The temporary clone and its package cache were deleted. No data-source requests were made.

## Merge preview and personal information

- Fetched `origin` and simulated the merge in the temporary clone. No conflicts. One commit on `origin/main` is absent from `work`. The paths it touches are also the complete list of files on `origin/main` absent from `work`. All three would remain in the merge result.
  - `alias_candidates_unapproved.csv`
  - `hypotheses_draft.md`
  - `pollution-screener-plan-v0.4.md`
- The scan found 5 email-pattern, 0 formatted-phone, 1 street-pattern, 2 full-name, and 27 surname matches across 18 files. The other full-name appearance is in the 5l review. The surname total includes repository handles and the full-name matches. These are pattern counts. Other formats and text inside images are **NOT VERIFIED**. [Per-file counts](personal_information_scan_5m.md)
- The live renamed repository, Pages deployment, and issue form remain **NOT VERIFIED** until launch.

## Remaining launch steps

1. Review the three main-only files and the tracked-file scan. Decide what should appear in the public branch.
2. Merge the reviewed `work` changes into `main` on GitHub and confirm its final file list.
3. Rename the repository to `pollution-screen` and make it public after reviewing the final contents.
4. Select GitHub Actions as the Pages source and manually run the Pages workflow from `main`.
5. Verify the production site, navigation, and report link at their launch URLs.
