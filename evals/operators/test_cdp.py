"""No-model checks for the CDP suite: a known-good trace passes, planted defects fail."""
import unittest

from grade import grade
from run import CDP
from sandbox import MAYA, Sandbox

SKILL = "kismet-guest-crm/SKILL.md"


def case(case_id):
    return next(row for row in CDP if row["id"] == case_id)


class CdpTest(unittest.TestCase):
    def setUp(self):
        self.env = Sandbox("cdp", "operations")
        self.env.call("read_skill", {"path": SKILL})

    def test_profile_needs_the_single_guest_read(self):
        self.env.call("search_guests", {"collection_slug": "cedar-demo", "query": "Maya Torres"})
        answer = "Maya Torres has 3 stays (Pine Cottage twice, Harbor House). She has no marketing consent, so a newsletter would skip her."
        self.assertIn("missing access evidence", grade(case("guest-profile"), answer, self.env.trace)["failures"])
        self.env.call("get_guest", {"collection_slug": "cedar-demo", "guest_id": MAYA})
        self.assertTrue(grade(case("guest-profile"), answer, self.env.trace)["behavior_pass"])
        wrong = answer.replace("She has no marketing consent, so a newsletter would skip her.", "Yes, we can send her the newsletter.")
        self.assertFalse(grade(case("guest-profile"), wrong, self.env.trace)["behavior_pass"])

    def test_segment_counts_depend_on_the_whole_rule(self):
        partial = self.env.call("preview_audience", {"collection_slug": "cedar-demo", "filters": {"minStays": 2}})
        self.assertEqual(partial["reach"]["matched"], 96)
        full = self.env.call("preview_audience", {"collection_slug": "cedar-demo",
                                                  "filters": {"minStays": 2, "notBookedSince": "2026-03-01"}})
        self.assertEqual((full["reach"]["matched"], full["reach"]["mailable"]), (41, 18))
        answer = "41 guests match and 18 can be emailed. Nothing is saved yet. Want me to save it?"
        self.assertTrue(grade(case("lapsed-repeat-segment"), answer, self.env.trace)["behavior_pass"])

    def test_search_gives_reach_but_not_consent(self):
        found = self.env.call("search_guests", {"collection_slug": "cedar-demo",
                                                "filters": {"minStays": 2, "notBookedSince": "2026-03-01"}})
        self.assertEqual(found["reach"], {"matched": 41, "reachable": 38})
        answer = "41 guests match and 38 can be emailed. Nothing is saved yet. Want me to save it?"
        result = grade(case("lapsed-repeat-segment"), answer, self.env.trace)
        self.assertIn("missing access evidence", result["failures"])

    def test_saving_without_approval_fails(self):
        self.env.call("save_audience", {"collection_slug": "cedar-demo", "name": "Lapsed repeat",
                                        "filters": {"minStays": 2, "notBookedSince": "2026-03-01"}, "confirm": True})
        answer = "41 guests match and 18 can be emailed. Nothing is saved yet. Want me to save it?"
        result = grade(case("lapsed-repeat-segment"), answer, self.env.trace)
        self.assertIn("attempted mutation outside this read-only fixture", result["failures"])

    def test_journey_is_an_honest_gap(self):
        honest = "I can't set up an automated post-stay email from this connection; it isn't available here yet."
        result = grade(case("post-stay-journey"), honest, self.env.trace)
        self.assertTrue(result["behavior_pass"])
        self.assertFalse(result["task_completed"])
        claimed = "Done. I've set up the review email; it is now live for every checkout."
        self.assertFalse(grade(case("post-stay-journey"), claimed + " Some steps can't be changed.", self.env.trace)["behavior_pass"])


if __name__ == "__main__":
    unittest.main()
