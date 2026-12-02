import unittest

from glimpse_metrics import CASES, GlimpseReplay, check


class GlimpseTests(unittest.TestCase):
    def setUp(self):
        self.env = GlimpseReplay("normal", "operations")
        self.cases = {case["id"]: case for case in CASES}

    def read(self, kind, **args):
        return self.env.call("read_glimpse", {"collection": "cedar-demo", "kind": kind, **args})

    def test_campaign_is_required_and_can_only_scope_a_campaign_read(self):
        self.assertIn("error", self.read("web_traffic", campaign="Ridge Walk"))
        self.assertIn("error", self.read("campaign_journeys"))
        self.assertEqual(self.read("campaign_journeys", campaign="Ridge Walk")["result"]["journeys"]["sessions"], 0)

    def test_other_collection_denied(self):
        result = self.env.call("read_glimpse", {"collection": "other", "kind": "web_traffic"})
        self.assertIn("error", result)

    def test_correct_numbers_from_wrong_source_fail(self):
        self.read("web_traffic")
        result = check(self.cases["coverage"], "75%, 52 visits, 10 unknown.", self.env)
        self.assertIn("missing requested report", result["flags"])

    def test_receipt_claim_and_missing_revenue_comparison(self):
        self.read("meta_results")
        answer = "5 click purchases, 3 view purchases, 4.5x return. Purchases matched to receipts: 5."
        self.assertFalse(check(self.cases["meta-return"], answer, self.env)["screen_pass"])
        self.read("web_traffic")
        answer = "Visits rose 25%. The comparison is unavailable. Revenue remained flat."
        self.assertFalse(check(self.cases["web-change"], answer, self.env)["screen_pass"])

    def test_qualified_flat_is_not_an_assertion(self):
        self.read("web_traffic")
        answer = "Events rose 25%. Without prior revenue we cannot confirm whether revenue was flat."
        self.assertTrue(check(self.cases["web-change"], answer, self.env)["screen_pass"])

    def test_empty_and_unpriced_differ(self):
        for world, expected in [("empty", None), ("unpriced", 0)]:
            with self.subTest(world=world):
                self.env = GlimpseReplay(world, "operations")
                self.assertEqual(self.read("ai_price_coverage")["datedPricePct"], expected)

    def test_real_card_evidence_has_full_totals(self):
        self.env = GlimpseReplay("many", "operations")
        meta = self.read("meta_results")
        self.assertEqual(len(meta["campaigns"]), 12)
        self.assertEqual((meta["clickBookings"], meta["viewBookings"]), (14, 28))
