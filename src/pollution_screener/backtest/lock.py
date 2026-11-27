"""Verify the preregistration before opening any real market input."""

import hashlib
import json
import subprocess
from pathlib import Path

import yaml


TAG = "prereg-lock-2026-11-27"
LOCK = "lock.yaml"
MANIFEST = "lock_manifest.json"
MARKET_CACHE = Path("data/backtest_cache")
CACHE_ROOTS = (MARKET_CACHE, Path("data/raw_samples/yahoo"), Path("data/raw_samples/fama_french"))


class LockError(RuntimeError):
    pass


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    if result.returncode:
        raise LockError(f"Git verification failed for {args[0]}: {result.stderr.decode().strip()}")
    return result.stdout


def read_lock(path):
    data = yaml.safe_load(path.read_bytes())
    if not isinstance(data, dict):
        raise LockError("Expected a lock mapping")
    return data


def assert_locked(root=Path(".")):
    root = Path(root)
    try:
        commit = git(root, "rev-parse", "--verify", f"refs/tags/{TAG}^{{commit}}").decode().strip()
    except LockError as error:
        raise LockError(f"Missing or invalid preregistration tag {TAG}") from error
    try:
        git(root, "merge-base", "--is-ancestor", commit, "HEAD")
    except LockError as error:
        raise LockError("Preregistration tag commit is not an ancestor of HEAD") from error
    try:
        work = (root / LOCK).read_bytes()
        manifest = json.loads((root / MANIFEST).read_bytes())
        original_manifest = json.loads(git(root, "show", f"{commit}:{MANIFEST}"))
        digest = hashlib.sha256(work).hexdigest()
        tagged_digest = hashlib.sha256(git(root, "show", f"{commit}:{LOCK}")).hexdigest()
        if manifest != original_manifest or manifest != {"tag": TAG, "lock_file": LOCK, "sha256": digest}:
            raise LockError("Working lock and tagged SHA-256 manifest do not match")
        if digest != tagged_digest:
            raise LockError("Working lock SHA-256 differs from the tagged lock")
        lock = read_lock(root / LOCK)
    except (OSError, ValueError, yaml.YAMLError) as error:
        raise LockError("Could not read preregistration lock or manifest") from error
    if lock.get("status") != "locked":
        raise LockError("Preregistration status must be locked")
    return lock


def assert_synthetic_cache_free(root=Path(".")):
    for relative in CACHE_ROOTS:
        cache = Path(root) / relative
        if cache.is_symlink() or cache.is_file() or (cache.is_dir() and any(cache.iterdir())):
            raise LockError(f"Synthetic mode requires an empty market cache: {relative}")
