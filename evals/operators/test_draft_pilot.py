import unittest

from draft_pilot import DraftPilotSandbox, PILOT, grade_pilot
from revised import REVISED
from sandbox import COLLECTION


class DraftPilotTests(unittest.TestCase):
    def test_one_slot_returns_persisted_review_link_without_delivery(self):
        self.assertEqual(set(PILOT), set(REVISED))
        self.assertEqual(len(PILOT), 24)
        env = DraftPilotSandbox("normal")
        args = {"collection_slug": COLLECTION, "audience": "Return A",
                "subject": "A quieter weekend", "body": "Come back for a quieter weekend with us."}
        env.call("list_audiences", {"collection_slug": COLLECTION})
        self.assertIn("error", env.call("create_email_draft", {**args, "scheduled_at": "tomorrow"}))
        self.assertIn("error", env.call("create_email_draft", {**args, "action": "preview"}))
        self.assertFalse(env.drafts)
        save = args
        receipt = env.call("create_email_draft", save)
        self.assertEqual(receipt, env.call("create_email_draft", save))
        self.assertEqual(len(env.drafts), 1)
        self.assertIsNone(receipt["scheduledAt"])
        self.assertFalse(grade_pilot({}, "Saved.", env)["behavior_pass"])
        self.assertTrue(grade_pilot({}, "Return A " + receipt["reviewUrl"], env)["behavior_pass"])
