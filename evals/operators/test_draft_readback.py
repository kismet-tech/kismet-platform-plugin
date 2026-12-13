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
        compact = {**lookup, "tool": "execute", "arguments": {"operation": "get_campaign_stats"}}
        self.assertFalse(readback_failures([compact], answer, self.row, self.url))
        for action in ("search", "read_skill"):
            self.assertTrue(readback_failures([{**compact, "tool": action}], answer, self.row, self.url))
        write = {"tool": "execute", "arguments": {"operation": "save_email_drafts"}}
        self.assertTrue(readback_failures([compact, write], answer, self.row, self.url))
        for change in ({"id": "other"}, {"previewUrl": ""}, {"status": "SENT"},
                       {"collection": "elsewhere"}, {"scheduledAt": "tomorrow"}):
            wrong = {"tool": "get_campaign_stats", "result": {"campaign": {**record, **change}}}
            self.assertTrue(readback_failures([wrong], answer, self.row, self.url))
        for trace in ([], [{"tool": "list_audiences", "result": {"campaign": record}}],
                      [lookup, {"tool": "create_email_campaign"}]):
            self.assertTrue(readback_failures(trace, answer, self.row, self.url))
        for handoff in (self.url, "Saved draft-42", answer + " or https://fixture.invalid/other"):
            self.assertTrue(readback_failures([lookup], handoff, self.row, self.url))

    def test_editor_receipt_takes_precedence_over_standalone_preview(self):
        editor = self.url.split("&preview=")[0]
        lookup = {"tool": "get_campaign_stats", "result": {"campaign": {
            **self.row, "reviewUrl": editor, "previewUrl": self.url,
        }}}
        self.assertFalse(readback_failures([lookup], f"draft-42 {editor}", self.row, editor))
        self.assertFalse(readback_failures([lookup], f"draft-42 {editor} Preview {self.url}", self.row, editor))
        self.assertTrue(readback_failures([lookup], f"draft-42 {self.url}", self.row, editor))
        self.assertTrue(readback_failures([lookup], f"draft-42 {self.url}", self.row, self.url))
