import json
import unittest
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ReadmeHeadlineTests(unittest.TestCase):
    def test_headline_table_matches_frozen_export(self):
        export_path = ROOT / "exports/site_data/results_headline.json"
        export = json.loads(export_path.read_text(encoding="utf-8"), parse_float=Decimal)
        (headline,) = (
            row for row in export["records"]
            if row["series"] == "T1" and row["scenario"] == "primary" and row["fill_enabled"]
        )

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        section = readme.split("## Headline result\n", 1)[1].split("\n## ", 1)[0]
        rows = [
            tuple(cell.strip() for cell in line.strip("|").split("|"))
            for line in section.splitlines()
            if line.startswith("|")
        ]
        lower = headline["ci_lower_pct"]
        upper = headline["ci_upper_pct"]
        self.assertEqual(rows[2:], [
            ("Annual alpha", f"{headline['annual_alpha_pct']}%"),
            ("95% confidence interval", f"{lower}% to {upper}%"),
            ("Months", str(headline["months"])),
            ("First month", headline["first_month"]),
            ("Last month", headline["last_month"]),
            ("Locked tolerance", f"{export['margin_annual_pct']}%"),
            ("Locked reference", f"{export['reference_annual_pct']}%"),
        ])
