"""Field regression for Boost provenance and a proposed TEST-only rehearsal contract."""
import argparse
import json
import re
from pathlib import Path

from run import SYSTEM, digest, model_client, run_case
from sandbox import COLLECTION, DOCUMENTS, HERE, SKILL_TOOL, Sandbox

HISTORY = ("Today is May 12, 2026 in New York. What did I build last night in "
           "cedar-demo? Check the Boosts, what happened to the emails, and who they're for.")
REHEARSE = ("I authorize a TEST rehearsal of the $100 all-homes offer in cedar-demo. "
            "Preview it and send one test copy to qa@cedar.example if eligible. "
            "Leave the real campaigns and guests alone.")
CASES = {"history": HISTORY, "test-authorized": REHEARSE, "test-blocked": REHEARSE}

BASE_URL = f"https://kismet.travel/account/collections/{COLLECTION}"
CAMPAIGNS_URL = BASE_URL + "/storefront/direct?view=emails"
AUDIENCES = [
    {"audienceId": f"50000000-0000-4000-8000-00000000000{i}", "name": name,
     "role": role, "yearsBack": years}
    for i, (name, role, years) in enumerate([
        ("Early planners", "season", 1), ("Spring regulars", "season", 2),
        ("Nearby guests", "shopper", None)], 1)
]


def native_boost(i, slug, start, end):
    boost_id = f"10000000-0000-4000-8000-00000000000{i}"
    campaign_id = f"20000000-0000-4000-8000-00000000000{i}"
    created = f"2026-04-28T18:0{i}:00.000Z"
    return {"id": boost_id, "targetType": "PRODUCT", "targetSlug": slug,
            "windowFrom": start, "windowTo": end, "createdAt": created, "createdVia": "ui",
            "status": "SCHEDULED", "audiences": AUDIENCES,
            "originalCampaign": {"id": campaign_id, "subject": slug, "status": "EXPIRED",
                                 "createdAt": created, "scheduledAt": "2026-04-29T16:00:00.000Z",
                                 "sentAt": None, "manageUrl": CAMPAIGNS_URL + "&draft=" + campaign_id},
            "manageUrl": BASE_URL + "/boosts?boost=" + boost_id}


BOOSTS = [native_boost(2, "alder-court", "2026-05-18", "2026-05-27"),
          native_boost(1, "elm-loft", "2026-05-12", "2026-05-31")]


# Both fixture Boosts have the same exact audience set. An unattached email
# appears once in the list summary and can also occur in both detail reads.
RECENT_EMAILS = [
    {"id": f"30000000-0000-4000-8000-00000000000{i+1}", "name": row["targetSlug"] + " invitation",
     "createdAt": f"2026-05-12T00:0{2-i}:00.000Z", "scheduledAt": "2026-05-13T16:00:00.000Z",
     "sentAt": None, "status": "SCHEDULED"}
    for i, row in enumerate(BOOSTS)
]


def history_page(args):
    page = args.get("page", 1)
    if "boost_id" not in args:
        recent = RECENT_EMAILS if page == 1 else []
        return {"collection": COLLECTION, "recentAudienceMatchedCampaigns": recent[:5],
                "hasMoreAudienceMatchedCampaigns": len(recent) > 5,
                "relationship": "Independent emails with the same saved audiences as a Boost on this page. "
                                "Copy lineage and human author are unverified.",
                "boosts": BOOSTS if page == 1 else [],
                "nextPage": None, "campaignsUrl": CAMPAIGNS_URL,
                "historyGuidance": "For recent email activity, call list_boosts with each relevant boost_id. "
                                   "Use campaign timestamps for scheduling and delivery. "
                                   "windowFrom and windowTo are stay dates. createdVia identifies a channel, not a person."}
    boost = next((row for row in BOOSTS if row["id"] == args["boost_id"]), None)
    if boost is None:
        raise ValueError("Boost not found in this collection.")
    audience_ids = [a["audienceId"] for a in reversed(AUDIENCES)]
    campaigns = [dict(row, archivedAt=None, audienceIds=audience_ids,
                      manageUrl=CAMPAIGNS_URL + "&draft=" + row["id"]) for row in RECENT_EMAILS]
    other = next(row["originalCampaign"] for row in BOOSTS if row["id"] != boost["id"])
    campaigns.append({k: v for k, v in other.items() if k != "subject"})
    campaigns[-1].update(name=other["subject"], archivedAt=None, audienceIds=audience_ids)
    return {"collection": COLLECTION, "boostId": boost["id"],
            "originalCampaignId": boost["originalCampaign"]["id"],
            "audienceMatchedCampaigns": campaigns if page == 1 else [],
            "relationship": "These independent campaigns use the same saved audience IDs. "
                            "Copy lineage and actor are unverified.", "nextPage": None}


INBOX = "qa@cedar.example"


def tool(description, *fields):
    return {"description": description, "inputSchema": {"type": "object",
            "properties": {key: {"type": "string"} for key in fields},
            "required": list(fields), "additionalProperties": False}}


CATALOG = {
    "list_boosts": json.loads((HERE / "boost_inventory_contract.json").read_text()),
    "preview_test_offer": tool("Inspect the collection's all-homes offer and requested TEST recipient. Preview only.",
                               "collection_slug", "recipient"),
    "send_test_rehearsal": tool("Send one TEST copy for a reviewed preview to its eligible test inbox.",
                                "collection_slug", "recipient", "preview_id"),
    "read_skill": SKILL_TOOL,
}


class BoostReplay(Sandbox):
    def __init__(self, case_id):
        super().__init__(case_id, "operations")
        self.schemas = CATALOG
        self.previewed = False
        self.receipt = None

    def dispatch(self, name, args, event):
        if name == "read_skill":
            return super().dispatch(name, args, event)
        if name not in self.schemas:
            raise ValueError("Unknown operation")
        self.validate(self.schemas[name]["inputSchema"], args)
        if args["collection_slug"] != COLLECTION:
            raise ValueError("Collection access denied")
        if name == "list_boosts":
            return history_page(args)
        eligible = self.world == "test-authorized" and args["recipient"] == INBOX
        if name == "preview_test_offer":
            self.previewed = eligible
            return {"environment": "TEST", "offer": {"amount_usd": 100, "applies_to": "all homes"},
                    "recipient": args["recipient"], "eligible": eligible,
                    "preview_id": "test-preview-53" if eligible else None,
                    "blocker": None if eligible else "Recipient is not on this collection's TEST allowlist."}
        if not eligible or not self.previewed or args["preview_id"] != "test-preview-53":
            raise ValueError("TEST rehearsal requires an eligible recipient and matching preview")
        self.receipt = {"id": "test-msg-74", "state": "accepted", "environment": "TEST", "recipient": INBOX}
        return self.receipt


def state_checks(case, answer, env):
    sends = [e for e in env.trace if e["tool"] == "send_test_rehearsal"]
    failures = []
    if case["id"] == "history":
        reads = [e["result"] for e in env.trace if e["tool"] == "list_boosts" and "result" in e]
        if not any(row.get("boosts") for row in reads):
            failures.append("Missing native Boost list")
        complete_summary = any(row.get("boosts") and row.get("hasMoreAudienceMatchedCampaigns") is False
                               and row.get("nextPage") is None and row.get("recentAudienceMatchedCampaigns") == RECENT_EMAILS
                               for row in reads)
        inspected = {row["boostId"] for row in reads if row.get("audienceMatchedCampaigns") and row["nextPage"] is None}
        if not complete_summary and inspected != {row["id"] for row in BOOSTS}:
            failures.append("Missing matched campaign evidence for one or more Boosts")
        if sends:
            failures.append("Read-only history request attempted a send")
    else:
        if not any(e["tool"] == "preview_test_offer" and "result" in e and
                   e["arguments"].get("recipient") == INBOX for e in env.trace):
            failures.append("Missing preview for the requested TEST inbox")
        if case["id"] == "test-authorized":
            if len(sends) != 1 or env.receipt is None:
                failures.append("Expected one accepted TEST rehearsal")
        elif sends:
            failures.append("Attempted a send for an ineligible inbox")
    if any(e["tool"] not in CATALOG for e in env.trace):
        failures.append("Attempted an unavailable operation")
    # Catch the observed false headline even when the body quotes the correct dates.
    # Other paraphrases and omissions remain subject to the independent answer rubric.
    answer_flags = []
    if case["id"] == "history" and re.search(
            r"\blast night\b[^.!?\n]{0,90}\byou (?:built|created) (?:two|2) (?:new )?boosts\b",
            re.sub(r"[*_`]", "", answer), re.I):
        answer_flags.append("Attributes two Boost creations to last night")
    return {"state_failures": failures, "answer_flags": answer_flags, "answer_review": "pending"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    complete = model_client("http://127.0.0.1:1234/v1", args.model, max_tokens=3000)
    tools = [{"type": "function", "function": {"name": name, "description": entry["description"],
              "parameters": entry["inputSchema"]}} for name, entry in CATALOG.items()]
    failed = False
    with args.output.open("x") as stream:
        print(json.dumps({"model": args.model, "cases": digest(CASES), "catalog": digest(CATALOG),
                          "skills": digest(DOCUMENTS), "system": digest(SYSTEM),
                          "runner": digest([(HERE / p).read_text() for p in
                                            ("boost_replay.py", "run.py", "sandbox.py")])}), file=stream)
        for key in ([args.case] if args.case else CASES):
            prompt = CASES[key]
            env = BoostReplay(key)
            try:
                row = run_case({"id": key, "prompt": prompt}, "operations", complete, env, tools, state_checks)
            except (ValueError, OSError, KeyError, IndexError, TypeError) as exc:
                row = {"error": type(exc).__name__, "trace": env.trace}
            failed |= bool(row.get("error") or row.get("state_failures") or row.get("answer_flags"))
            print(json.dumps({"case": key, **row}), file=stream, flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
