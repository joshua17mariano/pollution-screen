"""Check the formation cutoff, one-year horizon and midyear renormalization."""

import unittest
from datetime import date

from pollution_screener.backtest.portfolio import Member, Scenario, assignments, holding_returns


class PortfolioTests(unittest.TestCase):
    def test_twelfths_and_halves_are_fixed_before_price_filtering(self):
        members = [Member(f"{g}{i:02}",g,i,-i,i%2==0,4,0)
                   for g,n in (("A",12),("B",10)) for i in range(n)]
        groups = assignments(members, Scenario())
        self.assertEqual((len(groups["U"]),len(groups["S"]),len(groups["dirty"])), (22,13,4))
        self.assertTrue(groups["dirty"].isdisjoint(groups["S"]))
        self.assertEqual(len(groups["enforcement"]), 11)

    def test_missing_formation_quote_and_exit_with_no_reentry(self):
        d = lambda y,m: date(y,m,1)
        formation = date(2020,12,31)
        price = {
            "A": {d(2020,12): 10, d(2021,1):20, d(2021,2):20, d(2021,3):40, d(2022,1):50},
            "B": {d(2020,12): 10, d(2021,1):10, d(2021,2):20, d(2021,3):20},
            "C": {d(2020,12): 10, d(2021,1):10, d(2021,3):100},
            "D": {d(2021,1):10, d(2021,2):20},
        }
        months, missing, started, exits = holding_returns(set(price), formation, price, d(2021,3))
        self.assertEqual((missing,started,exits), (1,3,1))
        self.assertAlmostEqual(months[d(2021,1)][0], 1/3)
        self.assertAlmostEqual(months[d(2021,2)][0], 1/3)
        self.assertEqual(months[d(2021,3)], (.5,2))
        self.assertTrue(all(m.year==2021 for m in months))
