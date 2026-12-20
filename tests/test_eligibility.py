"""Separate eligibility from weighting before attributing changes to a rule."""
import unittest
from contextlib import closing
from itertools import product

from review import allocate, history, matched, replay_cases, warehouse


class EligibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with closing(warehouse()) as db:
            cls.months = history(db)

    def test_eligibility_alone_explains_current_gain(self):
        latest = self.months[-1]
        screened = allocate(latest, policy="screened")
        long = allocate(latest)
        self.assertEqual(matched(screened, latest), 400)
        self.assertEqual(sum(max(long[k] - screened[k], 0) for k in latest), 73)
        self.assertEqual(screened["S08000031"], 154)
        self.assertEqual(long["S08000031"], 225)

    def test_saturation_for_both_eligible_plans(self):
        for boards, budget, cap in product(self.months, [200, 400, 600], [2, 5, 8]):
            maximum = sum(min(b.over_13w, b.median_tests * cap // 100)
                          for b in boards.values())
            for rule in ("long", "screened"):
                plan = allocate(boards, budget, cap, rule)
                self.assertEqual(matched(plan, boards, cap), min(budget, maximum))
                self.assertEqual(sum(plan.values()), min(budget, maximum))

    def test_historical_check_can_favour_either_weight(self):
        rows = list(replay_cases(self.months))
        self.assertEqual(sum(r[3] for r in rows), 3002)
        self.assertEqual(sum(r[4] > r[3] for r in rows), 7)
        self.assertEqual(rows[3][3:5], (393, 384))

    def test_no_fractional_slots_or_percentage_points(self):
        for budget, cap in ((100.5, 5), (400, 5.1), (-1, 5)):
            with self.assertRaises(ValueError):
                allocate(self.months[-1], budget, cap)
