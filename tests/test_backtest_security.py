"""Security-master date heuristic on invented endpoints."""

import unittest
from datetime import date

from pollution_screener.backtest.security import series_identity_flag


class SecurityTests(unittest.TestCase):
    def test_monthly_history_bounds_flag_reuse_review(self):
        self.assertEqual(series_identity_flag(date(2019, 1, 1), date(2022, 12, 1), 2020, 2021),
                         "within filing-year bounds")
        self.assertEqual(series_identity_flag(date(2010, 1, 1), date(2021, 12, 1), 2020, 2021),
                         "possible ticker reuse")
        self.assertEqual(series_identity_flag(date(2020, 1, 1), date(2025, 12, 1), 2020, 2021),
                         "possible ticker reuse")
        self.assertEqual(series_identity_flag(date(2020, 1, 1), date(2021, 12, 1), None, 2021),
                         "NOT VERIFIED")
