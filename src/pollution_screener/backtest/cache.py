"""Private cache transactions with pinned raw-content checksums."""

import hashlib
import json
import tempfile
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


def cached_blob(path, fetch):
    path = Path(path)
    manifest = path.with_suffix(path.suffix + ".json")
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
