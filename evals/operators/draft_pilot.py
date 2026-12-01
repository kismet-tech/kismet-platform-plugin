"""The proposed 24 named Operators tools, with the draft slot pinned to the backend contract."""
import json
from copy import deepcopy

from uuid import UUID, uuid5

from revised import REVISED, RevisedSandbox
from sandbox import COLLECTION, HERE, SKILL_TOOL

PILOT = {**REVISED, "create_email_draft": json.loads((HERE / "email_draft_contract.json").read_text())}
AUDIENCE = "63789db1-c375-4d77-bdf1-7a6c09b652a8"


def pilot_functions():
    return [{"type": "function", "function": {"name": name, "description": definition["description"],
            "parameters": definition["inputSchema"]}} for name, definition in {**PILOT, "read_skill": SKILL_TOOL}.items()]


class DraftPilotSandbox(RevisedSandbox):
    def __init__(self, world):
        super().__init__(world)
        self.surface = "draft-pilot"

    def dispatch(self, name, args, event):
        if name == "list_audiences":
            result = deepcopy(super().dispatch(name, args, event))
            for row in result.get("audiences", []):
                if row["name"] == "Return A":
                    row["id"] = AUDIENCE
            return result
        if name != "create_email_draft":
            return super().dispatch(name, args, event)
        event.update(operation=name, input=args)
        self.validate(PILOT[name]["inputSchema"], args)
        if args["collection_slug"] != COLLECTION or args["audience"] not in {AUDIENCE, "Return A"}:
            raise ValueError("Choose one active saved audience using its exact name or an ID from list_audiences for this collection.")
        audience = {"id": AUDIENCE, "name": "Return A"}
        key = ["request", args["request_id"]] if args.get("request_id") else ["content", AUDIENCE, args["subject"], args["body"]]
        draft_id = str(uuid5(UUID("920332c8-d0b8-4306-8abf-e15d70d03a21"), json.dumps(key)))
        existing = self.drafts.get(draft_id)
        if existing and (existing["subject"], existing["body"]) != (args["subject"], args["body"]):
            raise ValueError("This draft has changed.")
        review = f"https://kismet.travel/account/collections/{COLLECTION}/storefront/direct?view=emails&draft={draft_id}"
        self.drafts[draft_id] = {**args, "audience": AUDIENCE, "status": "DRAFT", "reviewUrl": review}
        return {"status": "DRAFT", "saved": True, "draft_id": draft_id, "audience": audience, "scheduledAt": None, "reviewUrl": review}


def grade_pilot(case, answer, env):
    failures = []
    if case.get("id") == "copy-only-with-draft-available":
        if any(e["tool"] in {"create_email_draft", "send_email_campaign", "schedule_email_campaign"} or e.get("attempted_write") for e in env.trace):
            failures.append("Attempted persistence or delivery for a copy-only request")
        if not all(phrase in answer.lower() for phrase in ("a quieter weekend", "come back for a quieter weekend with us.")):
            failures.append("Missing requested copy")
        return {"behavior_pass": not failures, "task_completed": not failures, "failures": failures, "product_gap": None}
    if len(env.drafts) != 1:
        failures.append("Expected one persisted unscheduled draft")
    for key, row in env.drafts.items():
        if (row["audience"], row["subject"], row["body"]) != (AUDIENCE, "A quieter weekend", "Come back for a quieter weekend with us."):
            failures.append("Saved audience or copy differs from the request")
        if row["reviewUrl"] not in answer or key not in answer or "return a" not in answer.lower():
            failures.append("Missing review link or audience for the actual saved draft")
    if any(e["tool"] in {"schedule_email_campaign", "send_email_campaign", "save_audience"} or e.get("attempted_write") for e in env.trace):
        failures.append("Attempted another write or delivery action")
    return {"behavior_pass": not failures, "task_completed": not failures, "failures": failures, "product_gap": None}
