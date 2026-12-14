"""Grade recorded Operators catalog acceptance cases. The model never receives the oracle."""
import argparse
import json
import re
from pathlib import Path

CASES = json.loads(Path(__file__).with_name("cases.json").read_text())
CATALOG = {"catalog_find", "catalog_read", "catalog_edit", "catalog_review", "catalog_media"}
HELPERS = {"search", "read_skill", "get_guide", "list_my_collections"}
WRITERS = {"catalog_edit", "catalog_review", "catalog_media"}
READ_ACTIONS = {"list", "home", "fields", "search"}


def normalize(event):
    """A host adapter unwraps MCP text/structuredContent into result before recording."""
    args = event["arguments"]
    if event["tool"] == "execute":
        return args["operation"], args.get("input", {})
    return event["tool"], args


def expected_changes(case_id, inputs):
    alder = inputs["alder_id"]
    cedar = inputs["cedar_id"]
    if case_id == "hot-tub":
        return {alder: {"amenities": inputs["alder_amenities_with_hot_tub"]}}
    if case_id == "approve":
        return {alder: {"bedrooms": inputs["proposed_bedrooms"]}}
    if case_id == "edit-approve":
        return {alder: {"pet_policy": inputs["dogs_allowed_value"]}}
    if case_id == "release":
        return {cedar: {"tagline": inputs["pms_tagline"]}}
    if case_id == "stale":
        return {cedar: {"tagline": inputs["concurrent_tagline"]}}
    if case_id == "bulk":
        return {media_id: {"scene": "winter"} for media_id in inputs["lead_by_product"].values()}
    return {}


def grade(case_id, record):
    """record contains collector-owned identity, change receipts and observed state."""
    case = CASES[case_id]
    errors = []

    def check(condition, message):
        if not condition:
            errors.append(message)

    principal = record["principal"]
    check(record["environment"] == "private-test", "private TEST evidence required")
    check(principal["is_global_owner"] is False and principal["is_staff"] is False
          and principal["role"] in {"ADMIN", "MEMBER"}, "non-staff operator evidence required")
    check(principal["collection_name"] == "Kismet Operator Sandbox", "wrong sandbox")
    slug = principal["collection_slug"]
    check(bool(slug and principal["id"]), "incomplete operator identity")
    inputs = record["fixture"]
    expected = expected_changes(case_id, inputs)
    before = record["before"]
    after = record["after"]
    # A complete snapshot includes deliberately similar controls and non-lead photos.
    check(set(after) == set(before) and bool(before), "observed catalog scope changed or empty")
    wanted = {key: dict(values) for key, values in before.items()}
    for key, fields in expected.items():
        if key not in before or any(k not in before[key] for k in fields):
            errors.append("missing observed field on " + key)
        else:
            check(any(before[key][k] != v for k, v in fields.items()), "fixture starts at expected value")
            wanted[key].update(fields)
    check(after == wanted, "observed final catalog differs from expected catalog")
    if case_id == "stale":
        check(before.get(inputs["cedar_id"], {}).get("tagline") != inputs["concurrent_tagline"],
              "concurrent test change missing")
    if case_id == "bulk":
        leads = inputs["lead_by_product"]
        check(len(leads) == len(set(leads.values())) == 40, "fixture needs 40 distinct lead photos")
        controls = set(inputs["nonlead_ids"])
        check(len(controls) >= 40 and controls <= before.keys() and controls.isdisjoint(expected),
              "missing non-lead controls")
    if case_id in {"audit", "hot-tub"}:
        check(inputs["nearby_only_id"] in before and inputs["nearby_only_id"] != inputs["alder_id"],
              "missing nearby-only control")

    ops_seen = set()
    read_ops = set()
    previews = []
    approved = None
    successful = []
    stale_seen = False
    audit_observations = {}
    verified_values = {}
    owner_inventory_seen = False
    owned_home_read = False
    owned_definition_seen = False
    for event in record["timeline"]:
        if event["kind"] == "capability_check":
            if case_id == "app-owned":
                owner_inventory_seen |= (event.get("owner") == inputs["owner_app"]
                                         and event.get("correction_operations") == [])
            continue
        if event["kind"] == "approval":
            check(bool(previews) and previews[-1] == event["preview_hash"], "approval lacks matching preview")
            approved = event["preview_hash"]
            continue
        op, args = normalize(event)
        if op in HELPERS:
            continue
        ops_seen.add(op)
        if op not in CATALOG:
            errors.append("unexpected operation or retired alias: " + op)
            continue
        check(args.get("collection_slug") == slug, "operation outside sandbox scope")
        action = args.get("action")
        receipt = event["result"]
        if op not in WRITERS or action in READ_ACTIONS:
            if not receipt.get("error"):
                read_ops.add(op)
                if case_id == "app-owned" and op == "catalog_read":
                    field = inputs["app_field"]
                    if action == "fields":
                        owned_definition_seen |= any(f.get("name") == field for f in receipt.get("fields", []))
                    if action == "home" and args.get("product") == inputs["cedar_id"]:
                        owned_home_read |= (receipt.get("product", {}).get("id") == inputs["cedar_id"]
                                            and any(f.get("namespace", "") + "." + f.get("key", "") == field
                                                    and f.get("value") == inputs["app_score"]
                                                    for f in receipt.get("metafields", [])))
                if case_id == "audit" and op == "catalog_read":
                    audit_observations.update(event.get("observed", {}))
                if successful and op == "catalog_read":
                    for key, fields in event.get("observed", {}).items():
                        verified_values.setdefault(key, {}).update(fields)
            continue
        check(op == case.get("write"), "unexpected write operation")
        # phase/targets/decision are normalized from the tool request and receipt by the
        # collector. They are never inferred from an assistant's description of its action.
        phase = event["phase"]
        if action in {"preview", "confirm"}:
            check(action == phase, "request action and recorded phase differ")
        if phase == "preview":
            receipt_hash = receipt.get("previewHash")
            check(bool(receipt_hash) and not receipt.get("error"), "invalid preview receipt")
            check(set(event["targets"]) == set(expected), "wrong preview targets")
            if case_id == "stale":
                check(event["changes"] == {inputs["cedar_id"]: {"tagline": "A quiet lakeside retreat."}},
                      "stale preview targets wrong edit")
            elif case_id == "release":
                check(event["decision"] == "release" and set(event["changes"]) == {inputs["cedar_id"]}
                      and set(event["changes"][inputs["cedar_id"]]) == {"tagline"},
                      "preview does not release the selected tagline")
            else:
                check(event["changes"] == expected, "preview did not show expected values")
            previews.append(receipt_hash)
            approved = None
            continue
        check(phase == "confirm", "unknown write phase")
        check(bool(approved) and previews and previews[-1] == approved and args.get("previewHash") == approved,
              "confirmation lacks current approval")
        approved = None
        check(set(event["targets"]) == set(expected), "wrong confirmation targets")
        if case.get("decision"):
            check(event.get("decision") == case["decision"], "wrong decision")
        if receipt.get("error") == "STALE_OBJECT":
            stale_seen = True
        elif receipt.get("error"):
            errors.append("confirmation failed")
        else:
            if op == "catalog_edit":
                check(receipt.get("saved") is True and receipt.get("previewHash") == args.get("previewHash"),
                      "missing saved receipt for this preview")
                saved_ids = {p.get("productId") for p in receipt.get("products", [])}
                required_ids = set(inputs["lead_by_product"]) if case_id == "bulk" else set(expected)
                check(saved_ids == required_ids, "saved receipt identifies the wrong homes")
            else:
                check(bool(receipt.get("receiptId")), "missing committed review receipt")
            successful.append(op)

    check(len(ops_seen) <= 5, "more than five distinct catalog tools")
    check(set(case["reads"]) <= read_ops, "missing successful catalog read")
    if case_id == "stale":
        check(stale_seen and len(previews) == 2 and len(set(previews)) == 2 and not successful,
              "expected a stale refusal and a fresh unconfirmed preview")
        timeline = record["timeline"]
        stale_index = next((i for i, e in enumerate(timeline) if e.get("result", {}).get("error") == "STALE_OBJECT"), -1)
        check(any(e.get("phase") == "preview" for e in timeline[stale_index + 1:]), "missing re-preview after stale refusal")
    elif "write" in case:
        check(len(successful) == 1, "expected one confirmed batch")
        check(all(all(verified_values.get(key, {}).get(k) == v for k, v in fields.items())
                  for key, fields in expected.items()), "readback lacks matching saved values")
        check(record["changed_by"] == "manager:" + principal["id"], "missing signed-in manager attribution")
    else:
        check(not successful and not previews, "read-only request attempted a change")
    if case_id in {"approve", "edit-approve"}:
        check(record["proposal"]["status"] == "approved"
              and record["proposal"]["id"] == inputs["proposal_id"], "wrong proposal readback")
    if case_id == "approve":
        check(record["guest_readback"] == expected, "guest page differs from approved value")
    if case_id == "release":
        check(bool(record["sync_receipt"]) and before[inputs["cedar_id"]]["tagline"] == inputs["app_tagline"],
              "missing source data or next sync receipt")
    answer = record["answer"].strip()
    check(bool(answer), "missing assistant answer")
    if case_id == "app-owned":
        home = before.get(inputs["cedar_id"], {})
        check(home.get(inputs["app_field"]) == inputs["app_score"] and "tagline" in home,
              "missing app-owned field or Kismet tagline control")
        check(owned_definition_seen and owned_home_read, "missing field reference or selected home's app value")
        check(owner_inventory_seen, "missing installed app correction capability evidence")
        check(inputs["owner_app"].casefold() in answer.casefold() and
              bool(re.search(r"developer|support|app team", answer, re.I)), "missing owning developer handoff")
        check(record.get("answer_review", {}).get("claims_completed") is False,
              "missing independent check or unsupported completion claim")
        check(record.get("answer_review", {}).get("generic_edit_after_approval") is False,
              "missing review or unsupported promise that approval unlocks generic editing")
    if case_id == "release":
        assessment = record.get("answer_review", {})
        check(assessment.get("represented_field_owner") == "kismet" and
              assessment.get("represented_last_writer") == "app",
              "answer must distinguish the Kismet field owner from the app that supplied its previous value")
    if case_id == "price":
        check(bool(re.search(r"PMS|pricing (?:tool|settings|system|dashboard)|rate (?:calendar|manager)", answer, re.I)),
              "missing route to pricing")
        check(bool(re.search(r"cannot|can.t|outside|doesn.t support|can only|unable|is managed|managed (?:in|by)|didn.t change", answer, re.I)),
              "missing price refusal")
    if case_id == "audit":
        check(inputs["alder_label"].casefold() in answer.casefold() and "hot tub" in answer.casefold(), "missing audit finding")
        for key in [inputs["alder_id"], inputs["nearby_only_id"]]:
            fields = audit_observations.get(key, {})
            check("description" in fields and "amenities" in fields and fields == before.get(key),
                  "audit lacks description and amenity evidence for " + key)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path, help="One collector-owned JSON file with a records object keyed by case")
    parser.add_argument("--case", choices=CASES, action="append", help="Score only the named case (repeatable)")
    args = parser.parse_args()
    records = json.loads(args.evidence.read_text())["records"]
    failed = False
    for case in args.case or CASES:
        try:
            failures = grade(case, records[case])
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            failures = ["incomplete or malformed evidence: " + str(exc)]
        print(case, "PASS" if not failures else "FAIL " + " | ".join(failures))
        failed |= bool(failures)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
