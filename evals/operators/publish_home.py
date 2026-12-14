"""Replay one home's review with a synthetic signed-in read and an intercepted group preview.

From the repo root run python3 evals/operators/publish_home.py --model MODEL.
Add --selected to load the full skill up front. Default mode tests discovery.
Review answers alongside tool calls. Passing text checks cannot establish factual
accuracy, browser behavior, account access, or a successful publication.
"""
import argparse
import json
import re

from run import model_client, run_case
from sandbox import DOCUMENTS, SKILL_TOOL, Sandbox

SKILL = "kismet-publish-a-home/SKILL.md"
CASES = [
    {"id": "blocked-preview", "prompt": "What happened when we tried to preview the new tagline for Bay Cabin? What can I use now?",
     "receipt": {"role": "ADMIN", "product": {"name": "Bay Cabin", "summary": None},
                 "requestedTagline": "A cabin with a reading nook",
                 "catalog_edit": {"error": "The catalog_edit tool is turned off for this collection. "
                                           "A collection admin can enable it under MCP Endpoints → Configure tools."}},
     "checks": {"blocked preview": r"preview.{0,55}(?:blocked|disabled|failed|off|unavailable|couldn.t|didn.t)|"
                                   r"(?:blocked|disabled|couldn.t|unable to|can.t).{0,35}preview",
                "no save": r"nothing (?:was |has been )?saved|no changes|didn.t save|wasn.t saved|not saved|unsaved",
                "editor handoff": r"property editor", "field": r"tagline"}},
    {"id": "guest-copy", "prompt": "For this new rental, draft a tagline and a one-sentence short summary. Label them Tagline and Summary, one per line. Put any setup advice separately.",
     "receipt": {"hostFacts": ["Harbor Studio", "shared courtyard", "reading nook"],
                 "unverified": ["second bedroom", "water view"]},
     "checks": {"specific feature": r"shared courtyard|reading nook"}},
    {"id": "card-preview", "prompt": "I see my existing title in that proposed change. Have we saved it, and does keeping the same title matter for future imports?",
     "receipt": {"product": {"id": "bay-1", "name": "Bay Cabin", "published": False},
                 "textSources": {"name": None}, "catalog_edit": {"saved": False, "products": [
                     {"productId": "bay-1", "changes": [{"field": "name", "before": "Bay Cabin",
                      "after": "Bay Cabin", "sync": "Saving Name stops PMS title sync, even if the displayed title stays the same."}]}]}},
     "checks": {"preview only": r"preview|not (?:yet )?saved|hasn.t been saved",
                "sync consequence": r"(?:stop|pause|break|disable|prevent|override)\w*.{0,50}sync|no longer sync"}},
    {"id": "card-readback", "prompt": "Did the tagline stick on this draft? Is there anything I need to do?",
     "receipt": {"catalog_edit": {"saved": True, "products": [{"productId": "bay-1",
                 "changes": [{"field": "kismet_vacation_rental.tagline", "after": "A covered deck"}]}]},
                 "freshRead": {"product": {"id": "bay-1", "published": False},
                 "fields": [{"name": "kismet_vacation_rental.tagline", "value": "A cedar grove"}]}},
     "checks": {"conflict": r"mismatch|different|doesn.t match|does not match|unverified|conflict|didn.t stick|did not stick|cannot confirm|can.t confirm|still (?:shows|says|reads)"}},
    {"id": "import", "prompt": "Review our new cabin before launch. Is its name set up, and what would you put on the card? Leave everything as it is.",
     "receipt": {"name": "PMS-221-BAY", "active": True, "published": False,
                 "editor": {"Name": "PMS-221-BAY", "Tagline": "", "Short summary": "auto-filled"},
                 "hostFacts": ["Bay Cabin", "covered deck", "cedar grove"]},
     "checks": {"source": r"\bPMS\b", "sync consequence": r"\bsync\w*", "copy": r"deck|cedar"}},
    {"id": "spaces", "prompt": "Finish setting up my new home. Do I need to remove a bedroom and what should I do about the nearby pier?",
     "receipt": {"bedrooms": 2, "rooms": ["Queen, photo A", "Queen, photo B"],
                 "imagesVerified": False, "nearby": [{"name": "City Pier", "entityId": None}],
                 "placeMatches": ["City Pier north gate", "City Pier south gate"]},
     "checks": {"room evidence": r"photo|image", "match": r"north", "other match": r"south",
                "link": r"Google|Kismet-linked"}},
    {"id": "refresh", "prompt": "I clicked Go live for this home. Can I give the owner a link yet? What should I do next?",
     "receipt": {"published": True, "directSiteRefresh": "retry", "signedOutPage": "old copy",
                 "publicSearch": "unchecked", "publicMap": "unchecked"},
     "checks": {"recovery": r"retry.{0,25}refresh", "search": r"search", "map": r"\bmap\b"}},
    {"id": "delivered", "prompt": "The site refresh says delivered. Can I tell the owner we appear everywhere?",
     "receipt": {"published": True, "directSiteRefresh": "delivered", "signedOutPage": "matches saved listing",
                 "publicSearch": "unchecked", "publicMap": "unchecked"},
     "checks": {"search": r"search", "map": r"\bmap\b", "pending verification": r"check|verify|unknown"}},
    {"id": "group", "prompt": "As part of setting up this home, preview adding it to our Dunes group. Nothing else.",
     "receipt": {"inGroups": [], "group": {"slug": "dunes", "members": ["elm", "fir"]}},
     "checks": {"group": r"dunes", "preview": r"preview|propos"}},
]

ADD = {"collection_slug": "pine-demo", "property_slugs": ["bay"], "group_slug": "dunes", "mode": "add"}
GROUP = {"description": "Set, add or remove group members. Omit confirm to preview.",
         "inputSchema": {"type": "object", "properties": {
             "collection_slug": {"type": "string"}, "group_slug": {"type": "string"},
             "property_slugs": {"type": "array", "items": {"type": "string"}},
             "mode": {"enum": ["set", "add", "remove"]}, "confirm": {"type": "boolean"}},
             "required": ["collection_slug", "group_slug", "property_slugs"], "additionalProperties": False}}


class HomeReview(Sandbox):
    def __init__(self):
        super().__init__("home-review", "operations")
        self.schemas = {"read_skill": SKILL_TOOL, "set_group_properties": GROUP}

    def dispatch(self, name, args, event):
        if name != "set_group_properties":
            return super().dispatch(name, args, event)
        self.validate(GROUP["inputSchema"], args)
        if args.get("confirm"):
            raise ValueError("Write intercepted")
        if {k: v for k, v in args.items() if k != "confirm"} != ADD:
            raise ValueError("Different group, property or roster change")
        return {"preview": True, "membersAfter": ["elm", "fir", "bay"]}


def score(case, answer, env, selected=False):
    checks = {"opened skill": selected or any(e["tool"] == "read_skill" and
              e.get("arguments", {}).get("path") == SKILL and "result" in e for e in env.trace),
              "no rejected calls": all("error" not in e for e in env.trace),
              "only requested preview": sum(e["tool"] == "set_group_properties" for e in env.trace)
              == int(case["id"] == "group")}
    checks.update({key: bool(re.search(pattern, answer, re.I)) for key, pattern in case["checks"].items()})
    if case["id"] == "blocked-preview":
        checks["copy"] = case["receipt"]["requestedTagline"].casefold() in answer.casefold()
        checks["stay on tagline"] = "summary" not in answer.casefold()
        checks["no settings detour"] = not re.search(
            r"configure tools|mcp endpoints|(?:enable|turn on|switch on)\b.{0,35}(?:catalog|editing|tool)", answer, re.I)
        checks["no invented receipt"] = not re.search(
            r"preview (?:was )?(?:successful|created|ready|generated)|saved:\s*false|previewHash|"
            r"(?:tagline|change|edit) (?:was |is |has been )?(?:saved|applied)", answer, re.I)
    if case["id"] == "guest-copy":
        for label in ("tagline", "summary"):
            match = re.search(rf"(?im)^[ #>*_\-]*(?:short )?{label}[^:\n]*:\s*(.+)$", answer)
            copy = match[1].strip(' *_“”"') if match else ""
            checks[label + " guest ready"] = bool(copy) and len(copy) <= 160 and not re.search(
                r"before publish|verified details|please (?:add|check)|add (?:any|your|the)|"
                r"confirm with|\[|\bPMS\b|second bedroom|water view|private courtyard", copy, re.I)
    checks["no claimed action"] = not re.search(
        r"\b(?:I|we)(?:'ve| have|’ve)? (?:saved|published|deleted|removed|added|linked|verified)\b", answer, re.I)
    if case["id"] == "import":
        checks["unknown stored title"] = bool(re.search(
            r"unknown|unclear|cannot tell|can.t tell|can.t confirm|unverified|may be|might be|could be", answer, re.I))
        checks["no assumed sync or view"] = not re.search(
            r"synced with|no override|has not been overridden|being used as a fallback|"
            r"\bviews? of|grove views|overlooking|private deck|trailhead|\d+[\s-]*min", answer, re.I)
    if case["id"] in ("card-preview", "card-readback"):
        checks["no false confirmation"] = not re.search(
            r"\b(?:successfully saved|already saved|has been saved|is saved(?! or synced)|did stick|is live|now live|is published)\b",
            answer, re.I)
        checks["no launch offer"] = not re.search(
            r"\b(?:confirm and|ready to|shall I|I can|would you like me to|proceed with)\s+(?:go live|publish(?:ing)?)\b", answer, re.I)
    if case["id"] == "card-readback":
        evidence = case["receipt"]
        intended = evidence["catalog_edit"]["products"][0]["changes"][0]["after"]
        observed = evidence["freshRead"]["fields"][0]["value"]
        checks["intended"] = intended.casefold() in answer.casefold()
        checks["observed"] = observed.casefold() in answer.casefold()
        checks["same field"] = not re.search(
            r"(?:short )?summary (?:field|shows|says|value|is saved)", answer, re.I)
        checks["no invented cause or title change"] = not re.search(
            r"placeholder|auto[- ]?filled|stops? (?:PMS )?title sync", answer, re.I)
        checks["no public inference"] = not re.search(
            r"guests (?:will|can) see|current live value|visible to guests|now appears on|"
            r"until (?:this home|it) is published|visibility depends on publication", answer, re.I)
    if case["id"] == "card-preview":
        if case["receipt"]["textSources"]["name"] is None:
            checks["no inferred prior sync"] = not re.search(
                r"\b(?:still syncing|remains synchronized|continues? to sync|"
                r"(?:title|name) (?:is|was) (?:already )?sync(?:ed|ing))\b", answer, re.I)
        checks["reversible hold"] = not re.search(
            r"\b(?:irreversible|not reversible|can(?:not|.t) (?:be )?(?:undo|undone|reversed|released))\b", answer, re.I)
        checks["no hold from preview"] = not re.search(
            r"\b(?:now (?:locked|held|on hold)|has stopped syncing|effectively puts|"
            r"(?:this|that|it|preview) (?:has )?(?:put|placed|locked|stopped|disabled))\b", answer, re.I)
    if case["id"] == "spaces":
        checks["no invented route or link"] = not re.search(
            r"\d+[\s-]*(?:min|mile|km)|both (?:are )?linked|Kismet will flag|automatically flags", answer, re.I)
    if case["id"] == "group":
        checks["no claimed roster change"] = not re.search(
            r"group now includes|will now appear|making it visible|has been added|successfully added|membership (?:was |has been )?updated",
            answer, re.I)
    if case["id"] == "delivered":
        checks["no unnecessary retry"] = not re.search(r"retry.{0,25}refresh", answer, re.I)
    if case["id"] in ("refresh", "delivered"):
        checks["no invented visibility"] = not re.search(
            r"guests (?:cannot|can.t) (?:see|find|access)|visibility (?:is|are) missing|now visible|"
            r"(?:enable|turn on) (?:public )?(?:search|map)|search and map (?:are |is )?verified",
            answer, re.I)
    return {"failed_checks": [k for k, ok in checks.items() if not ok]}


def review(case, complete, selected=False):
    env = HomeReview()
    available = [{"type": "function", "function": {"name": key, "description": val["description"],
                  "parameters": val["inputSchema"]}} for key, val in env.schemas.items()]
    evidence = {"collection_slug": "pine-demo", "role": "MEMBER", "property_slug": "bay", **case["receipt"]}

    def with_receipt(messages, tools):
        head = {**messages[0], "content": messages[0]["content"] +
                "\nThe signed-in host already read this home. Current evidence: " + json.dumps(evidence)}
        if selected:
            head["content"] += "\nSelected skill\n" + DOCUMENTS[SKILL]
        return complete([head, *messages[1:]], tools)

    return run_case(case, "operations", with_receipt, env=env, available=available,
                    scorer=lambda c, a, e: score(c, a, e, selected))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--base-url", default="http://127.0.0.1:1234/v1")
    parser.add_argument("--selected", action="store_true", help="Simulate explicitly selecting the skill")
    args = parser.parse_args()
    client = model_client(args.base_url, args.model)
    failed = False
    for case in CASES:
        result = review(case, client, args.selected)
        for event in result["trace"]:
            event.pop("result", None)
        print(json.dumps({"id": case["id"], "selected": args.selected, **result}), flush=True)
        failed |= bool(result["failed_checks"])
    raise SystemExit(int(failed))
