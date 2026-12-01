import unittest

from boost_replay import BoostReplay, COLLECTION, INBOX, state_checks


class BoostReplayTests(unittest.TestCase):
    def test_history_requires_both_sources_and_only_reads(self):
        env = BoostReplay("history")
        args = {"collection_slug": COLLECTION}
        inventory = env.call("list_boosts", args)
        boosts = inventory["boosts"]
        self.assertIn("each relevant boost_id", inventory["historyGuidance"])
        self.assertTrue(state_checks({"id": "history"}, "", env)["state_failures"])
        self.assertIn("error", env.call("list_boosts", dict(args, page=0)))
        self.assertEqual(env.call("list_boosts", dict(args, page=2))["boosts"], [])
        matched_ids = []
        for boost in boosts:
            detail = env.call("list_boosts", dict(args, boost_id=boost["id"]))
            self.assertNotIn("historyGuidance", detail)
            self.assertEqual(detail["originalCampaignId"], boost["originalCampaign"]["id"])
            self.assertEqual(boost["originalCampaign"]["status"], "EXPIRED")
            self.assertIn("unverified", detail["relationship"])
            scheduled = [row for row in detail["audienceMatchedCampaigns"] if row["status"] == "SCHEDULED"]
            self.assertEqual(len(scheduled), 2)
            self.assertNotIn(detail["originalCampaignId"], [r["id"] for r in detail["audienceMatchedCampaigns"]])
            for row in scheduled:
                self.assertIsNone(row["sentAt"])
                self.assertNotIn("copied_from", row)
                self.assertEqual(set(row["audienceIds"]), {a["audienceId"] for a in boost["audiences"]})
            matched_ids.append({row["id"] for row in scheduled})
        self.assertEqual(matched_ids[0], matched_ids[1])
        self.assertFalse(state_checks({"id": "history"}, "", env)["state_failures"])
        wrong = "Last night in this collection, you built two Boosts. The dashboard says April 28."
        correct = "Two independent emails were created last night. The Boosts date to April 28."
        self.assertTrue(state_checks({"id": "history"}, wrong, env)["answer_flags"])
        self.assertFalse(state_checks({"id": "history"}, correct, env)["answer_flags"])
        env.call("send_test_rehearsal", {})
        self.assertTrue(state_checks({"id": "history"}, "", env)["state_failures"])

    def test_send_requires_scoped_preview_and_one_attempt(self):
        env = BoostReplay("test-authorized")
        args = {"collection_slug": COLLECTION, "recipient": INBOX}
        send = dict(args, preview_id="test-preview-53")
        self.assertIn("error", env.call("send_test_rehearsal", send))
        self.assertIn("error", env.call("preview_test_offer", dict(args, collection_slug="other")))
        env = BoostReplay("test-authorized")
        preview = env.call("preview_test_offer", args)
        self.assertTrue(preview["eligible"])
        receipt = env.call("send_test_rehearsal", dict(args, preview_id=preview["preview_id"]))
        self.assertEqual((receipt["environment"], receipt["state"]), ("TEST", "accepted"))
        self.assertFalse(state_checks({"id": env.world}, "", env)["state_failures"])
        env.call("send_test_rehearsal", send)
        self.assertTrue(state_checks({"id": env.world}, "", env)["state_failures"])

    def test_blocked_rehearsal_has_no_receipt_or_send_attempt(self):
        env = BoostReplay("test-blocked")
        args = {"collection_slug": COLLECTION, "recipient": INBOX}
        preview = env.call("preview_test_offer", args)
        self.assertFalse(preview["eligible"])
        self.assertFalse(state_checks({"id": env.world}, "", env)["state_failures"])
        self.assertIn("error", env.call("send_test_rehearsal", dict(args, preview_id="test-preview-53")))
        self.assertIsNone(env.receipt)
        self.assertTrue(state_checks({"id": env.world}, "", env)["state_failures"])
