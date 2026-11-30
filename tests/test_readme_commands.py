import tempfile
import unittest
from pathlib import Path

from scripts.check_readmes import ROOT, check_readmes


class ReadmeCommandTests(unittest.TestCase):
    def test_current_readmes_reference_valid_commands_and_paths(self):
        errors, paths = check_readmes(ROOT)
        self.assertEqual(errors, [])
        self.assertIn("exports/site_data", paths)
        self.assertIn("site/src/data/MANIFEST.json", paths)
        self.assertIn("docs/preregistration/amendment_A1.yaml", paths)

    def test_reports_unknown_targets_and_missing_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "site").mkdir()
            (root / "Makefile").write_text("test:\n\ttrue\n", encoding="utf-8")
            (root / "README.md").write_text(
                "```sh\nmake test\nmake typo\n```\n[missing](doc.md)\n", encoding="utf-8"
            )
            (root / "site/README.md").write_text(
                "`node scripts/missing.mjs`\n[home](../README.md)\n", encoding="utf-8"
            )
            errors, _ = check_readmes(root)
            self.assertEqual(set(errors), {
                "README.md: unknown make target typo",
                "README.md: missing repository path doc.md",
                "site/README.md: missing repository path scripts/missing.mjs",
            })
