# Build 5j export report

## S4. Fresh research safety scan

Read-only scan of branches, tags, remote refs, reflogs, and the index. It walked 93 commits and checked 473 local Git blobs across 201 current tracked paths.
The largest blob was 1,951,357 bytes. Counts are distinct objects per category. The scan used paths, file signatures, and credential patterns. Unrecognized or obfuscated secrets remain **NOT VERIFIED**.

| Category | History and index | Current HEAD |
| --- | ---: | ---: |
| DuckDB | 0 | 0 |
| Parquet | 0 | 0 |
| Raw TRI | 0 | 0 |
| Raw ECHO | 0 | 0 |
| Raw FRS | 0 | 0 |
| Yahoo cache | 0 | 0 |
| Fama-French cache | 0 | 0 |
| Environment/credential files | 0 | 0 |
| Token signatures | 0 | 0 |
| API key signatures | 0 | 0 |
| Other secret signatures | 0 | 0 |
| Blob over 5 MB | 0 | 0 |
| Unclassified archives | 0 | 0 |

## Verified archives

Site snapshot `6b2cafd` includes the 5j site and screenshot. Research snapshot `31a1230` includes the SEC fallback. Both ZIPs passed CRC checks. The private SEC cache is excluded. The site snapshot predates the final report commit.

| File under `export/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `site-source.zip` | 6,099,212 | `0f4c00171aad0a6ef2e6a218c198ac86289a2fe2f23a02fc09e82f8f209bffc2` |
| `pollution-screen-site.bundle` | 10,485,758 | `9a68e8292f22621245109eaff8ac7421f6ac6cfda70cb6819c760174444fc5ff` |
| `energy-screener-source.zip` | 1,352,789 | `96cf9988eb2aa658c758f9457055de3ede14a54412f213848e60461f98ecff9c` |
| `energy-screener.bundle` | 1,538,328 | `8884f595ba3384b98711fc272a672f23bbe985c00b5fad9547aa3969593cd74f` |

`git bundle list-heads` confirmed no site tags and the research tags shown below.
```
/workspace/pollution-screen-site/export/pollution-screen-site.bundle is okay
The bundle contains these 2 refs:
6b2cafdef2020284ed51fdc21d1e362adfe58cc3 refs/heads/main
6b2cafdef2020284ed51fdc21d1e362adfe58cc3 HEAD
The bundle records a complete history.
The bundle uses this hash algorithm: sha1
/workspace/pollution-screen-site/export/energy-screener.bundle is okay
The bundle contains these 6 refs:
31a1230bb47980b164cc4cf93da95b3badf2460e refs/heads/work
fa6a8d093e05e68c35e576d25f9c7b0e313faf22 refs/remotes/origin/main
4cfed346f4c1994c2581529108e6301b96648128 refs/tags/prereg-A1-2026-11-27
bb2069c649179f6e3030970bbaaff0271aff4413 refs/tags/prereg-lock-2026-11-27
31a1230bb47980b164cc4cf93da95b3badf2460e HEAD
af87ff20eb052c9332bdc43b6c113bb62b98aaab worktrees/energy-p4a-synthetic/HEAD
The bundle records a complete history.
The bundle uses this hash algorithm: sha1
```

## M3. Environment

| Repository working directory | Branch | `git remote -v` |
| --- | --- | --- |
| `/workspace/energy-screener` | `work` | `origin https://github.com/joshua17mariano/energy-screener.git (fetch)`<br>`origin https://github.com/joshua17mariano/energy-screener.git (push)` |
| `/workspace/pollution-screen-site` | `main` | No output |

Managed container. `systemd-detect-virt --container` returned `container-other`, and the hostname matched a container-style hexadecimal ID. Neither Docker nor Podman marker was present. `gh` is installed at `/usr/bin/gh`.
