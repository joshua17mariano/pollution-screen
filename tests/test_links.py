import tempfile
import unittest
from pathlib import Path

import duckdb

from pollution_screener.links import assert_link_integrity, link_scenario, prepare_links, read_ledger
from pollution_screener.rules import load_config


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"


class LinkRuleTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config(ROOT / "config/pollution.yaml")
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.db = duckdb.connect()
        self.addCleanup(self.db.close)
        self.db.execute((FIXTURES / "links.sql").read_text())
        prepare_links(self.db, self.config, FIXTURES / "alias_ledger.csv")

    def link(self, site):
        return self.db.execute(
            "SELECT cik, fill_used, ambiguous, status FROM plant_company_links WHERE trifid=?", [site]
        ).fetchall()[0]

    def test_fuzzy_archive_cannot_be_used_as_ledger(self):
        with self.assertRaisesRegex(ValueError, "archived fuzzy candidates"):
            read_ledger(Path(self.scratch.name) / "fuzzy_candidates_unapproved.csv", "Y", set())

    def test_ledger_rejects_trailing_non_csv_text(self):
        malformed = Path(self.scratch.name) / "alias_ledger.csv"
        malformed.write_text((FIXTURES / "alias_ledger.csv").read_text() + "Unrelated text\n")
        with self.assertRaisesRegex(ValueError, "Malformed alias ledger"):
            read_ledger(malformed, "Y", {"0000000001", "0000000002"})

    def test_formal_rule_gates(self):
        link_scenario(self.db, self.config)
        self.assertEqual(self.link("pre-fill"), (None, False, False, "no_usable_parent"))
        self.assertEqual(self.link("fill"), ("0000000001", True, False, "linked"))
        self.assertEqual(self.link("missing-type4"), ("0000000001", True, False, "linked"))
        self.assertEqual(self.link("real-parent"), ("0000000002", False, False, "linked"))
        self.assertEqual(self.link("ambiguous"), (None, False, True, "ambiguous"))
        self.assertEqual(self.link("early"), (None, False, False, "outside_date_window"))
        self.assertEqual(self.link("late"), (None, False, False, "outside_date_window"))
        self.assertEqual(self.link("approved"), ("0000000001", False, False, "linked"))
        self.assertEqual(self.link("before-alias"), (None, False, False, "no_exact_or_approved_match"))
        self.assertEqual(self.link("start-alias"), ("0000000001", False, False, "linked"))
        self.assertEqual(self.link("outside-alias"), (None, False, False, "no_exact_or_approved_match"))
        self.assertEqual(self.link("unapproved"), (None, False, False, "no_exact_or_approved_match"))
        self.assertEqual(self.db.sql("SELECT count(*) FROM ambiguous_plant_links").fetchall()[0][0], 2)

    def test_optional_fill_and_offset(self):
        self.config["link"].update(fill_enabled=False, lower_offset=1)
        link_scenario(self.db, self.config)
        self.assertEqual(self.link("fill"), (None, False, False, "no_usable_parent"))
        self.assertEqual(self.link("early"), ("0000000001", False, False, "linked"))
        self.assertEqual(self.link("late"), (None, False, False, "outside_date_window"))

    def test_guard_rejects_type1a_with_submitted_parent(self):
        link_scenario(self.db, self.config)
        self.db.execute("""
            UPDATE plant_company_links SET parent_source='type1a_reported_fill',
            parent_string='Acme Corp', normalized_name='ACME', fill_used=true
            WHERE trifid='real-parent'
        """)
        with self.assertRaisesRegex(ValueError, "Type 1A guard"):
            assert_link_integrity(self.db, self.config)
