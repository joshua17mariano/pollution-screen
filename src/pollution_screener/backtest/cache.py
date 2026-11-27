"""Private cache transactions with pinned raw-content checksums."""

import hashlib
import json
import tempfile
import subprocess
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def atomic_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        staged = Path(stream.name)
        try:
            stream.write(data)
            stream.close()
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)


def guard_private_cache(root, path):
    from .lock import MARKET_CACHE

    root = Path(root).resolve()
    path = Path(path).absolute()
    if path != path.resolve() or (root / MARKET_CACHE) not in path.parents:
        raise ValueError("Market cache path must be inside the private cache without symlinks")
    relative = str(path.relative_to(root))
    tracked = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", relative],
                             capture_output=True, check=True)
    ignored = subprocess.run(["git", "-C", str(root), "check-ignore", "--quiet", "--", relative],
                             capture_output=True)
    if tracked.stdout or ignored.returncode != 0:
        raise ValueError("Market cache path must be ignored and untracked")


def cached_blob(path, fetch, *, root):
    path = Path(path)
    manifest = path.with_suffix(path.suffix + ".json")
    guard_private_cache(root, path)
    guard_private_cache(root, manifest)
    if path.exists() or manifest.exists():
        raw = path.read_bytes()
        meta = json.loads(manifest.read_bytes())
        if meta["sha256"] != digest(raw):
            raise ValueError(f"Cache checksum mismatch: {path.name}")
        return raw, meta
    raw, provenance = fetch()
    meta = {**provenance, "sha256": digest(raw)}
    atomic_write(path, raw)
    atomic_write(manifest, (json.dumps(meta, sort_keys=True, indent=2) + "\n").encode())
    return raw, meta
