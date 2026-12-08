"""[08/12] 5a: the most complete business plan wins, not the first file with revenue."""

import unittest

from src.utils.report.appendix_context import pick_plan


def plan(**data):
    return {"pass": "plan", "data": {"has_plan": True, **data}}


class PickPlan0812Test(unittest.TestCase):
    def test_full_plan_beats_earlier_partial_one(self):
        partial = plan(plan_revenue=711158, plan_cogs=640042)                        # giấy đề nghị vay vốn
        full = plan(plan_revenue=711158, plan_cogs=640042, plan_profit_after_tax=50273,
                    plan_year=2025, basis="Dựa trên doanh thu 2024")                   # PAKD
        self.assertEqual(pick_plan([partial, full])["plan_profit_after_tax"], 50273)

    def test_revenue_still_first(self):
        no_revenue = plan(plan_profit_after_tax=1, plan_year=2025, plan_cogs=1, basis="x")
        with_revenue = plan(plan_revenue=10)
        self.assertEqual(pick_plan([no_revenue, with_revenue])["plan_revenue"], 10)

    def test_tie_keeps_document_order_and_none(self):
        a, b = plan(plan_revenue=1, plan_year=2025), plan(plan_revenue=2, plan_year=2025)
        self.assertEqual(pick_plan([a, b])["plan_revenue"], 1)
        self.assertIsNone(pick_plan([{"pass": "plan", "data": {"has_plan": False}}]))


if __name__ == "__main__":
    unittest.main()
