import unittest

from draft_readback import readback_failures


class TestDraftReadback(unittest.TestCase):
    row = {"collection": "cedar-demo", "id": "draft-42", "status": "DRAFT", "scheduledAt": None}
    url = "https://fixture.invalid/account/collections/cedar-demo/storefront/direct?view=emails&draft=draft-42&preview=standalone"

    def test_only_the_matching_scoped_read_supports_the_handoff(self):
        record = {**self.row, "previewUrl": self.url}
        lookup = {"tool": "get_campaign_stats", "result": {"campaign": record}}
        answer = f"Unscheduled draft draft-42. [Review]({self.url})"
        self.assertFalse(readback_failures([lookup], answer, self.row, self.url))
        for change in ({"id": "other"}, {"previewUrl": ""}, {"status": "SENT"},
                       {"collection": "elsewhere"}, {"scheduledAt": "tomorrow"}):
            wrong = {"tool": "get_campaign_stats", "result": {"campaign": {**record, **change}}}
            self.assertTrue(readback_failures([wrong], answer, self.row, self.url))
        for trace in ([], [{"tool": "list_audiences", "result": {"campaign": record}}],
                      [lookup, {"tool": "create_email_campaign"}]):
            self.assertTrue(readback_failures(trace, answer, self.row, self.url))
        for handoff in (self.url, "Saved draft-42", answer + " or https://fixture.invalid/other"):
            self.assertTrue(readback_failures([lookup], handoff, self.row, self.url))
