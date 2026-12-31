import unittest
from storefront_parity import check


class StorefrontParityTests(unittest.TestCase):
    def setUp(self):
        stay = dict(home="oak", arrival="2027-05-01", departure="2027-05-03",
                    guests=2, currency="USD", total_minor=45800)
        self.data = dict(expected=stay, page=dict(**stay, signed_out=True,
                         card_nightly_minor=20400, pin_nightly_minor=20400, pin_basis="dated",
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

    def test_dated_pin_must_match_dated_card_even_when_totals_agree(self):
        page = self.data["page"]
        for pin, basis in [(8500, "from"), (8900, "dated"), (20400, "from")]:
            with self.subTest(pin=pin, basis=basis):
                page.update(pin_nightly_minor=pin, pin_basis=basis)
                self.assertEqual(check(self.data), {"page": ["dated map price"], "agent": []})

    def test_explicitly_unpriced_pin_is_distinct_from_missing_evidence(self):
        page = self.data["page"]
        del page["pin_nightly_minor"]
        del page["pin_basis"]
        self.assertEqual(check(self.data)["page"], ["missing dated price evidence"])
        page["pin_unpriced"] = True
        self.assertEqual(check(self.data)["page"], [])
        page["pin_nightly_minor"] = 8500
        self.assertEqual(check(self.data)["page"], ["conflicting map price evidence"])

    def test_missing_receipt_wrong_stay_or_private_result_cannot_pass(self):
        for field, changed in (("home", "elm"), ("total_minor", 45799), ("currency", "CAD"),
                               ("arrival", "2027-05-02"), ("signed_out", False), ("guests", 3)):
            with self.subTest(field=field):
                agent = dict(self.data["agent"], **{field: changed})
                self.assertTrue(check(dict(self.data, agent=agent))["agent"])
        del self.data["agent"]
        self.assertEqual(check(self.data)["agent"], ["missing evidence"])
