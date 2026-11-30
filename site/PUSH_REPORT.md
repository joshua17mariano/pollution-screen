# Build 5i push report

## Research repository

The GitHub connector confirmed [energy-screener](https://github.com/joshua17mariano/energy-screener) is private. The shell `gh repo view` request was blocked. The tracked tree was clean as authorized.

| Pushed ref | Commit verified with `git ls-remote origin` |
| --- | --- |
| `refs/heads/work` | `31a1230bb47980b164cc4cf93da95b3badf2460e` |
| `refs/tags/prereg-lock-2026-11-27` | `bb2069c649179f6e3030970bbaaff0271aff4413` |
| `refs/tags/prereg-A1-2026-11-27` | `4cfed346f4c1994c2581529108e6301b96648128` |

Remote `main` remained at `37a39a45869e6826ed7ab0eb0e14b2f0e0edb545`. Only the three listed refs were pushed. No force push, history rewrite, or settings changes were made.

### Untracked audit data

`docs/audit/` contains 447 files totaling 971,832,377 bytes. Scoped `git status --short` showed one `??` directory entry. With expanded untracked status it showed 447 `??` entries and no tracked changes. The folder was left untouched and excluded from all pushes, ZIPs, and bundles.

## Site repository

The tree was clean at `6e1b428c969acb009bb505b67fe4518500bb3b38` before the report. It had 98 tracked files. The largest was `preview/companies.html` at 718,276 bytes. `export/`, `node_modules/`, and `dist/` were untracked.

The requested PRIVATE repository creation command failed at the GitHub GraphQL endpoint.

```
Post "https://api.github.com/graphql": Forbidden
```

The cloud network policy does not grant `api.github.com`. No site `origin` was added and no site refs were pushed. The site repository URL, visibility, and remote `main` are **NOT VERIFIED**. This report is local. GitHub Pages was not enabled.
