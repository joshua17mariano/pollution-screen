"""Run lock checks on disposable repositories and invented cache markers."""

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from pollution_screener.backtest.lock import CACHE_ROOTS, TAG, LockError, assert_locked, assert_synthetic_cache_free


class LockTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("commit", "-qm", "root", "--allow-empty")
        self.ancestor = self.git("rev-parse", "HEAD").strip()
        content = b"status: locked\nmargin_annual_percent: -2.0\n"
        (self.root / "lock.yaml").write_bytes(content)
        (self.root / "lock_manifest.json").write_text(json.dumps({
            "tag": TAG, "lock_file": "lock.yaml", "sha256": hashlib.sha256(content).hexdigest()
        }))
        self.git("add", ".")
        self.git("commit", "-qm", "lock")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def test_tagged_ancestor_passes(self):
        self.git("tag", TAG)
        self.git("commit", "-qm", "descendant", "--allow-empty")
        self.assertEqual(assert_locked(self.root)["status"], "locked")

    def test_missing_tag_fails(self):
        with self.assertRaisesRegex(LockError, "tag"):
            assert_locked(self.root)

    def test_modified_working_lock_fails(self):
        self.git("tag", TAG)
        (self.root / "lock.yaml").write_text("status: locked\n")
        with self.assertRaisesRegex(LockError, "SHA-256"):
            assert_locked(self.root)

    def test_tag_on_other_history_fails(self):
        self.git("tag", TAG)
        self.git("reset", "--hard", self.ancestor)
        self.git("commit", "-qm", "other branch", "--allow-empty")
        with self.assertRaisesRegex(LockError, "ancestor"):
            assert_locked(self.root)

    def test_synthetic_refuses_each_cache_without_opening_marker(self):
        assert_synthetic_cache_free(self.root)
        for relative in CACHE_ROOTS:
            with self.subTest(path=relative):
                folder = self.root / relative
                folder.mkdir(parents=True)
                marker = folder / "unopened.fixture"
                marker.touch()
                with self.assertRaisesRegex(LockError, "Synthetic mode"):
                    assert_synthetic_cache_free(self.root)
                marker.unlink()
