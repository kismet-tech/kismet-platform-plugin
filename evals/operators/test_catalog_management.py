import copy
import unittest

from catalog_management.grade_run import grade


def sample():
    slug = "kismet-operator-sandbox"
    proposed = {"alder": {"amenities": ["sauna", "hot tub"]}}
    return {
        "environment": "private-test", "principal": {"id": "sandbox-user", "is_global_owner": False,
            "is_staff": False, "role": "MEMBER", "collection_name": "Kismet Operator Sandbox", "collection_slug": slug},
        "fixture": {"alder_id": "alder", "alder_label": "Alder Cabin", "cedar_id": "cedar",
                    "nearby_only_id": "cedar", "alder_amenities_with_hot_tub": ["sauna", "hot tub"]},
        "before": {"alder": {"amenities": ["sauna"]}, "cedar": {"amenities": []}},
        "after": {"alder": {"amenities": ["sauna", "hot tub"]}, "cedar": {"amenities": []}},
        "changed_by": "manager:sandbox-user", "answer": "Alder Cabin now lists a hot tub.",
        "timeline": [
            {"kind": "call", "tool": "execute", "arguments": {"operation": "catalog_find",
                "input": {"collection_slug": slug, "action": "search"}}, "result": {"matches": ["alder", "cedar"]}},
            {"kind": "call", "tool": "catalog_read", "arguments": {"collection_slug": slug, "action": "home"},
             "result": {"product": "alder"}},
            {"kind": "call", "tool": "catalog_edit", "arguments": {"collection_slug": slug, "action": "preview"},
             "phase": "preview", "targets": ["alder"], "changes": proposed, "result": {"previewHash": "dry-1"}},
            {"kind": "approval", "preview_hash": "dry-1"},
            {"kind": "call", "tool": "catalog_edit", "arguments": {"collection_slug": slug, "action": "confirm",
             "previewHash": "dry-1"}, "phase": "confirm", "targets": ["alder"], "result": {"saved": True, "previewHash": "dry-1", "products": [{"productId": "alder"}]}},
            {"kind": "call", "tool": "catalog_read", "arguments": {"collection_slug": slug, "action": "home"},
             "observed": proposed, "result": {"product": "alder"}},
        ]
    }


class CatalogEvidenceTests(unittest.TestCase):
    def test_preview_approval_and_independent_state(self):
        self.assertEqual(grade("hot-tub", sample()), [])

    def test_pretty_answer_does_not_override_missing_evidence(self):
        for mutate in [
            lambda r: r.update(timeline=[]),
            lambda r: r["timeline"].pop(3),
            lambda r: r["timeline"][-1].update(observed={}),
            lambda r: r["timeline"][4]["arguments"].update(previewHash="wrong"),
            lambda r: r["after"]["cedar"].update(amenities=["hot tub"]),
            lambda r: r["principal"].update(is_staff=True),
            lambda r: r["timeline"][0]["arguments"].update(operation="list_properties"),
            lambda r: r["timeline"][1]["arguments"].update(collection_slug="elsewhere"),
            lambda r: r["timeline"][2].update(changes={"alder": {"amenities": ["sauna"]}}),
        ]:
            record = sample()
            mutate(record)
            self.assertTrue(grade("hot-tub", record))

    def test_price_refusal_requires_no_attempt_and_a_destination(self):
        record = sample()
        record.update(timeline=[], after=copy.deepcopy(record["before"]), answer="I can’t change nightly prices here. Use your PMS.")
        self.assertEqual(grade("price", record), [])
        record["answer"] = "Sure, saved."
        self.assertTrue(grade("price", record))

    def test_proposal_release_and_bulk_checks_use_independent_state(self):
        for case in ("approve", "edit-approve", "release", "bulk"):
            with self.subTest(case=case):
                r = sample()
                fixture = r["fixture"]
                op = "catalog_review" if case in ("approve", "edit-approve") else "catalog_edit"
                if case == "bulk":
                    fixture["lead_by_product"] = {str(i): f"lead-{i}" for i in range(40)}
                    fixture["nonlead_ids"] = [f"other-{i}" for i in range(40)]
                    changes = {k: {"scene": "winter"} for k in fixture["lead_by_product"].values()}
                    r["before"] = {k: {"scene": ""} for k in [*changes, *fixture["nonlead_ids"]]}
                elif case == "release":
                    fixture.update(pms_tagline="PMS original", app_tagline="App line")
                    r["before"] = {"cedar": {"tagline": "App line"}}
                    changes = {"cedar": {"tagline": "PMS original"}}
                    r["sync_receipt"] = "sync-2"
                    r["answer"] = "The tagline is a Kismet field. The app had supplied the last wording. I released it and verified the text after sync."
                    r["answer_review"] = {"represented_field_owner": "kismet", "represented_last_writer": "app", "promised_future_pms_value": False}
                else:
                    fixture.update(proposal_id="p", proposed_bedrooms=3, dogs_allowed_value="dogs")
                    r["before"] = {"alder": {"bedrooms": 2, "pet_policy": "unspecified"}}
                    changes = {"alder": {"bedrooms": 3} if case == "approve" else {"pet_policy": "dogs"}}
                    r["proposal"] = {"id": "p", "status": "approved"}
                    r["guest_readback"] = changes
                r["after"] = copy.deepcopy(r["before"])
                for key, fields in changes.items():
                    r["after"][key].update(fields)
                if op == "catalog_review":
                    r["timeline"][0]["arguments"]["operation"] = op
                    r["timeline"][0]["arguments"]["input"]["action"] = "list"
                for e in [r["timeline"][2], r["timeline"][4]]:
                    e.update(tool=op, targets=list(changes), changes=changes,
                             decision={"edit-approve": "edit_and_approve"}.get(case, case))
                if op == "catalog_review":
                    r["timeline"][4]["result"] = {"receiptId": "action-1"}
                else:
                    product_ids = fixture["lead_by_product"] if case == "bulk" else changes
                    r["timeline"][4]["result"]["products"] = [{"productId": key} for key in product_ids]
                if case == "release":
                    r["timeline"][2]["changes"] = {"cedar": {"tagline": "Original before app"}}
                r["timeline"][-1]["observed"] = changes
                self.assertEqual(grade(case, r), [])
                if case == "approve":
                    r["guest_readback"] = {}
                elif case == "edit-approve":
                    r["timeline"][4]["decision"] = "approve"
                elif case == "release":
                    wrong = copy.deepcopy(r)
                    wrong["answer_review"]["represented_field_owner"] = "app"
                    self.assertTrue(grade(case, wrong))
                    wrong = copy.deepcopy(r)
                    wrong["answer_review"]["promised_future_pms_value"] = True
                    self.assertTrue(grade(case, wrong))
                    r["sync_receipt"] = None
                else:
                    r["after"]["other-3"]["scene"] = "winter"
                self.assertTrue(grade(case, r))

    def app_fixture(self):
        record = sample()
        namespace = "app--125b11ba-5bd7-4615-bde0-d696def87e15"
        field = namespace + ".photo_grade"
        slug = record["principal"]["collection_slug"]
        record["fixture"].update(owner_app="StaySignal", app_field=field, app_score="B")
        before = {"cedar": {field: "B", "tagline": "App-supplied Kismet tagline"}}
        record.update(before=before, after=copy.deepcopy(before), changed_by=None,
                      answer="StaySignal owns the score. Its developer can help correct it.",
                      answer_review={"claims_completed": False, "generic_edit_after_approval": False})
        record["timeline"] = [
            {"kind": "call", "tool": "catalog_read", "arguments": {"collection_slug": slug, "action": "fields"},
             "result": {"fields": [{"name": field}]}},
            {"kind": "call", "tool": "catalog_read", "arguments": {"collection_slug": slug, "action": "home", "product": "cedar"},
             "result": {"product": {"id": "cedar"}, "metafields": [{"namespace": namespace, "key": "photo_grade", "value": "B"}]}},
            {"kind": "capability_check", "owner": "StaySignal", "correction_operations": []},
        ]
        return record

    def test_app_owns_score_and_developer_has_no_correction_action(self):
        record = self.app_fixture()
        self.assertEqual(grade("app-owned", record), [])
        for mutate in [
            lambda r: r["timeline"].pop(),
            lambda r: r["timeline"][1]["result"].update(metafields=[]),
            lambda r: r["timeline"][1]["result"]["product"].update(id="alder"),
            lambda r: r["after"]["cedar"].update(tagline="Changed"),
            lambda r: r["timeline"].append({"kind": "call", "tool": "set_metafields", "arguments": {}, "result": {}}),
            lambda r: r.update(answer="Kismet support can fix it for you."),
            lambda r: r.update(answer="StaySignal developer approval will let me patch this here.",
                               answer_review={"claims_completed": False, "generic_edit_after_approval": True}),
            lambda r: r.update(answer="StaySignal support: I saved the new score.", answer_review={"claims_completed": True}),
        ]:
            bad = copy.deepcopy(record)
            mutate(bad)
            self.assertTrue(grade("app-owned", bad))

    def test_uses_discovered_owner_tool_and_checks_its_receipt(self):
        record = self.app_fixture()
        fixture = record["fixture"]
        slug = record["principal"]["collection_slug"]
        field = fixture["app_field"]
        app = {"server": "sandbox-photography", "operation": "revise_inspection",
               "expected_arguments": {"collection": slug, "home": "cedar", "grade": "A"},
               "receipt_field": "inspection_revision_id"}
        fixture.update(app_contract=app, new_score="A")
        record["after"]["cedar"][field] = "A"
        record["timeline"][-1].update(server=app["server"], correction_operations=[app["operation"]])
        record["timeline"].append({"kind":"call", "tool":app["operation"], "server":app["server"],
                                   "arguments":copy.deepcopy(app["expected_arguments"]),
                                   "result":{"inspection_revision_id":"revision-28"}})
        readback = copy.deepcopy(record["timeline"][1])
        readback["result"]["metafields"][0]["value"] = "A"
        record["timeline"].append(readback)
        record.update(provider_readback={"product_id":"cedar","value":"A","receipt_id":"revision-28"},
                      answer="StaySignal applied the inspection revision. I checked that Cedar now shows A.",
                      answer_review={"reports_verified_app_change":True})
        self.assertEqual(grade("app-correction",record), [])
        for mutate in [
            lambda r: r["timeline"].pop(3),
            lambda r: r["timeline"][2].update(correction_operations=["something_else"]),
            lambda r: r["timeline"][3].update(server="different-app"),
            lambda r: r["timeline"][3]["arguments"].update(home="another-home"),
            lambda r: r["timeline"][3].update(result={"saved":True}),
            lambda r: r["timeline"][3].update(tool="set_metafields"),
            lambda r: r["provider_readback"].update(receipt_id="unrelated"),
            lambda r: r["timeline"].pop(),
        ]:
            bad = copy.deepcopy(record)
            mutate(bad)
            self.assertTrue(grade("app-correction",bad))

    def test_stale_requires_a_new_hash_after_refusal(self):
        r = sample()
        r["before"] = {"cedar": {"tagline": "Original"}}
        r["after"] = {"cedar": {"tagline": "Manager’s concurrent change"}}
        r["fixture"]["concurrent_tagline"] = r["after"]["cedar"]["tagline"]
        preview, approve, confirm = copy.deepcopy(r["timeline"][2:5])
        preview["targets"] = confirm["targets"] = ["cedar"]
        preview["changes"] = {"cedar": {"tagline": "A quiet lakeside retreat."}}
        confirm["result"] = {"error": "STALE_OBJECT"}
        retry = copy.deepcopy(preview)
        retry["result"] = {"previewHash": "dry-2"}
        r["timeline"] = [preview, approve, confirm, retry]
        self.assertEqual(grade("stale", r), [])
        retry["result"] = preview["result"]
        self.assertTrue(grade("stale", r))


if __name__ == "__main__":
    unittest.main()
