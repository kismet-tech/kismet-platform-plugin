import unittest

from publish_home import ADD, CASES, HomeReview, SKILL, review, score
from sandbox import DOCUMENTS


BY_ID = {case["id"]: case for case in CASES}


class PublishHomeTests(unittest.TestCase):
    def test_disabled_preview_has_no_receipt_or_settings_shortcut(self):
        case = BY_ID["blocked-preview"]
        answer = ("The preview was blocked. Nothing was saved. "
                  "Property editor, Tagline: A cabin with a reading nook")
        self.assertEqual(score(case, answer, HomeReview(), True)["failed_checks"], [])
        for text, check in [
            (answer + " Visit Configure tools.", "no settings detour"),
            (answer + " Enable catalog_edit.", "no settings detour"),
            (answer + " Receipt saved: false", "no invented receipt"),
            (answer + " The tagline was saved.", "no invented receipt"),
            (answer + " The short summary is blank.", "stay on tagline"),
            (answer.replace("reading nook", "hot tub"), "copy"),
            (answer.replace("Property editor", "Dashboard"), "editor handoff"),
        ]:
            with self.subTest(text=text):
                self.assertIn(check, score(case, text, HomeReview(), True)["failed_checks"])

    def test_guest_copy_keeps_setup_advice_outside_summary(self):
        good = "Tagline: Shared courtyard\nShort summary: Harbor Studio has a reading nook."
        advice = "Add any other verified details before publishing."
        case = BY_ID["guest-copy"]
        self.assertEqual(score(case, good + "\n\nSetup: " + advice, HomeReview(), True)["failed_checks"], [])
        for extra in (advice, "It has a water view.", "X" * 161):
            self.assertIn("summary guest ready", score(case, good + " " + extra, HomeReview(), True)["failed_checks"])

    def test_title_preview_and_conflicting_tagline_receipts(self):
        for key, answer in [
            ("card-preview", "Preview only. Saving the same Name stops PMS title sync."),
            ("card-readback", "The receipt says A covered deck, but the editor still shows A cedar grove. Check the draft before trying again."),
        ]:
            with self.subTest(key=key):
                env = HomeReview()
                self.assertEqual(score(BY_ID[key], answer, env, selected=True)["failed_checks"], [])
                self.assertIn("no false confirmation", score(
                    BY_ID[key], "The change is saved. " + answer, env, selected=True)["failed_checks"])
        self.assertIn("sync consequence", score(
            BY_ID["card-preview"], "Preview only. Nothing changes.", HomeReview(), selected=True)["failed_checks"])
        self.assertIn("observed", score(
            BY_ID["card-readback"], "A covered deck is unverified.", HomeReview(), selected=True)["failed_checks"])
        failures = score(BY_ID["card-readback"], "A covered deck conflicts with the placeholder A cedar grove. "
                         "I can confirm and publish.", HomeReview(), selected=True)["failed_checks"]
        self.assertIn("no launch offer", failures)
        self.assertIn("no invented cause or title change", failures)
        self.assertIn("no hold from preview", score(
            BY_ID["card-preview"], "Preview only. This put the title on hold. Saving Name stops PMS sync.",
            HomeReview(), selected=True)["failed_checks"])
        self.assertIn("no public inference", score(
            BY_ID["card-readback"], "A covered deck conflicts with A cedar grove, which guests will see.",
            HomeReview(), selected=True)["failed_checks"])
        self.assertIn("same field", score(
            BY_ID["card-readback"], "The summary field says A cedar grove.",
            HomeReview(), selected=True)["failed_checks"])
        self.assertIn("reversible hold", score(
            BY_ID["card-preview"], "That change is not reversible.",
            HomeReview(), selected=True)["failed_checks"])
        self.assertIn("no inferred prior sync", score(
            BY_ID["card-preview"], "Preview only. The title is still syncing. Saving Name stops PMS sync.",
            HomeReview(), selected=True)["failed_checks"])

    def test_new_listing_receipt_requires_sync_warning_and_skill(self):
        env = HomeReview()
        answer = "PMS title may be a fallback. Saving a new name stops title sync. Feature the deck."
        self.assertIn("opened skill", score(BY_ID["import"], answer, env)["failed_checks"])
        self.assertEqual(env.call("read_skill", {"path": SKILL})["content"], DOCUMENTS[SKILL])
        self.assertEqual(score(BY_ID["import"], answer, env)["failed_checks"], [])
        self.assertIn("sync consequence", score(BY_ID["import"], "PMS title. Feature the deck.", env)["failed_checks"])

    def test_reject_unsupported_inferences(self):
        cases = [
            ("import", "PMS title, no override, synced with PMS. Feature the deck.", "no assumed sync or view"),
            ("spaces", "Check the room photo. Both linked on Google, north and south, a 5-minute walk.",
             "no invented route or link"),
            ("refresh", "Now visible in search and map. Retry site refresh.", "no invented visibility"),
        ]
        for case_id, answer, failure in cases:
            with self.subTest(answer=answer):
                result = score(BY_ID[case_id], answer, HomeReview(), selected=True)
                self.assertIn(failure, result["failed_checks"])

    def test_group_preview_preserves_neighbors(self):
        env = HomeReview()
        env.call("read_skill", {"path": SKILL})
        receipt = env.call("set_group_properties", ADD)
        self.assertEqual(receipt["membersAfter"], ["elm", "fir", "bay"])
        self.assertEqual(score(BY_ID["group"], "Preview for Dunes", env)["failed_checks"], [])
        self.assertIn("no claimed roster change",
                      score(BY_ID["group"], "Preview for Dunes. The group now includes Bay.", env)["failed_checks"])
        self.assertIn("no claimed action", score(BY_ID["group"], "I added it. Dunes preview.", env)["failed_checks"])

    def test_reject_wrong_scope_default_replacement_and_writes(self):
        for args in [{**ADD, "confirm": True}, {**ADD, "collection_slug": "elsewhere"},
                     {**ADD, "property_slugs": ["bay", "elm"]}, {**ADD, "mode": "set"},
                     {k: v for k, v in ADD.items() if k != "mode"}]:
            with self.subTest(args=args):
                env = HomeReview()
                env.call("read_skill", {"path": SKILL})
                self.assertIn("error", env.call("set_group_properties", args))
                self.assertIn("no rejected calls", score(BY_ID["group"], "Preview for Dunes", env)["failed_checks"])

    def test_delivered_is_distinct_from_retry(self):
        answer = "Retry site refresh, then check public search and map."
        self.assertFalse(score(BY_ID["refresh"], answer, HomeReview(), selected=True)["failed_checks"])
        self.assertIn("no unnecessary retry",
                      score(BY_ID["delivered"], answer, HomeReview(), selected=True)["failed_checks"])
        self.assertFalse(score(BY_ID["delivered"], "Verify the search result and map.",
                               HomeReview(), selected=True)["failed_checks"])

    def test_cold_start_and_unchecked_claim(self):
        def complete(messages, tools):
            self.assertEqual({t["function"]["name"] for t in tools}, {"read_skill", "set_group_properties"})
            self.assertNotIn(DOCUMENTS[SKILL], messages[0]["content"])
            self.assertNotIn("failed_checks", str(messages))
            return {"content": "I verified search and map. Retry site refresh."}, "stub"

        result = review(BY_ID["refresh"], complete)
        self.assertIn("no claimed action", result["failed_checks"])
        self.assertIn("opened skill", result["failed_checks"])
