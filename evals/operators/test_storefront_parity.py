import unittest
from storefront_parity import check


class StorefrontParityTests(unittest.TestCase):
    def setUp(self):
        stay = dict(home="oak", arrival="2027-05-01", departure="2027-05-03",
                    guests=2, currency="USD", total_minor=45800)
        self.data = dict(expected=stay, page=dict(**stay, signed_out=True,
                         checks=dict(detail=True, search=True, map=True)),
                         agent=dict(**stay, signed_out=True, checks=dict(search=True, detail=True, quote=True)))

    def test_both_and_each_independent_failure(self):
        self.assertEqual(check(self.data), {"page": [], "agent": []})
        self.data["agent"]["error"] = "HTTP 400"
        self.assertTrue(check(self.data)["agent"])
        self.assertFalse(check(self.data)["page"])
        del self.data["agent"]["error"]
        self.data["page"]["checks"]["map"] = False
        self.assertEqual(check(self.data), {"page": ["map"], "agent": []})

    def test_missing_receipt_wrong_stay_or_private_result_cannot_pass(self):
        for field, changed in (("home", "elm"), ("total_minor", 45799), ("currency", "CAD"),
                               ("arrival", "2027-05-02"), ("signed_out", False), ("guests", 3)):
            with self.subTest(field=field):
                agent = dict(self.data["agent"], **{field: changed})
                self.assertTrue(check(dict(self.data, agent=agent))["agent"])
        del self.data["agent"]
        self.assertEqual(check(self.data)["agent"], ["missing evidence"])
