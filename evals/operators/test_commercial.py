import unittest

from commercial_eval import CASES, CommercialReplay, screen


class CommercialChecks(unittest.TestCase):
    def test_access_is_scoped(self):
        env = CommercialReplay("normal","operations")
        self.assertIn("error",env.call("read_glimpse",{"collection_slug":"elsewhere","kind":"direct_fee_room"}))

    def test_budget_answer_requires_calculated_scenario_for_that_cost(self):
        env = CommercialReplay("normal","operations")
        params = {"collection_slug":"cedar-demo","kind":"direct_fee_room"}
        env.call("read_glimpse",params)
        case=next(c for c in CASES if c["id"]=="fee-room")
        answer="50% of offer bookings must replace OTA stays. The comparison covers 90 of 120."
        self.assertIn("No calculated offer scenario",screen(case,answer,env)["screen_flags"])
        row=env.call("read_glimpse",dict(params,offer_cost=30,currency="USD"))
        self.assertEqual(row["offerScenario"]["requiredDisplacementPct"],50)
        self.assertEqual(screen(case,answer,env)["screen_flags"],[])

    def test_no_match_cannot_yield_a_fee_allowance(self):
        env=CommercialReplay("none","operations")
        row=env.call("read_glimpse",{"collection_slug":"cedar-demo","kind":"direct_fee_room"})
        self.assertIsNone(row["markets"][0]["feeBenchmark"])
        self.assertNotIn("recorded_ota_fee_cents",row["markets"][0])
        self.assertIn("cannot support",row["take"])

    def test_weekly_outcomes_cannot_mark_confirmed_alternatives_unknown(self):
        env = CommercialReplay("price", "operations")
        env.call("read_glimpse", {"collection_slug":"cedar-demo", "kind":"shopping_gap"})
        case = next(c for c in CASES if c["id"] == "shopping-price")
        facts = "10 linked bookings: 3 in the first home and 7 in another home. Compare terms for the 6 lower-priced alternatives."
        self.assertEqual(screen(case, facts, env)["screen_flags"], [])
        contradiction = " Seven booked a different property but their booking outcome remains unknown."
        self.assertTrue(screen(case, facts + contradiction, env)["screen_flags"])
