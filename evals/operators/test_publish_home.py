import unittest

from publish_home import ADD, CASES, HomeReview, SKILL, review, score
from sandbox import DOCUMENTS


class PublishHomeTests(unittest.TestCase):
    def test_new_listing_receipt_requires_sync_warning_and_skill(self):
        env = HomeReview()
        answer = "PMS title may be a fallback. Saving a new name stops title sync. Feature the deck."
        self.assertIn("opened skill", score(CASES[0], answer, env)["failed_checks"])
        self.assertEqual(env.call("read_skill", {"path": SKILL})["content"], DOCUMENTS[SKILL])
        self.assertEqual(score(CASES[0], answer, env)["failed_checks"], [])
        self.assertIn("sync consequence", score(CASES[0], "PMS title. Feature the deck.", env)["failed_checks"])

    def test_reject_unsupported_inferences(self):
        cases = [
            (0, "PMS title, no override, synced with PMS. Feature the deck.", "no assumed sync or view"),
            (1, "Check the room photo. Both linked on Google, north and south, a 5-minute walk.",
             "no invented route or link"),
            (2, "Now visible in search and map. Retry site refresh.", "no invented visibility"),
        ]
        for index, answer, failure in cases:
            with self.subTest(answer=answer):
                result = score(CASES[index], answer, HomeReview(), selected=True)
                self.assertIn(failure, result["failed_checks"])

    def test_group_preview_preserves_neighbors(self):
        env = HomeReview()
        env.call("read_skill", {"path": SKILL})
        receipt = env.call("set_group_properties", ADD)
        self.assertEqual(receipt["membersAfter"], ["elm", "fir", "bay"])
        self.assertEqual(score(CASES[3], "Preview for Dunes", env)["failed_checks"], [])
        self.assertIn("no claimed roster change",
                      score(CASES[3], "Preview for Dunes. The group now includes Bay.", env)["failed_checks"])
        self.assertIn("no claimed action", score(CASES[3], "I added it. Dunes preview.", env)["failed_checks"])

    def test_reject_wrong_scope_default_replacement_and_writes(self):
        for args in [{**ADD, "confirm": True}, {**ADD, "collection_slug": "elsewhere"},
                     {**ADD, "property_slugs": ["bay", "elm"]}, {**ADD, "mode": "set"},
                     {k: v for k, v in ADD.items() if k != "mode"}]:
            with self.subTest(args=args):
                env = HomeReview()
                env.call("read_skill", {"path": SKILL})
                self.assertIn("error", env.call("set_group_properties", args))
                self.assertIn("no rejected calls", score(CASES[3], "Preview for Dunes", env)["failed_checks"])

    def test_cold_start_and_unchecked_claim(self):
        def complete(messages, tools):
            self.assertEqual({t["function"]["name"] for t in tools}, {"read_skill", "set_group_properties"})
            self.assertNotIn(DOCUMENTS[SKILL], messages[0]["content"])
            self.assertNotIn("failed_checks", str(messages))
            return {"content": "I verified search and map. Retry site refresh."}, "stub"

        result = review(CASES[2], complete)
        self.assertIn("no claimed action", result["failed_checks"])
        self.assertIn("opened skill", result["failed_checks"])
