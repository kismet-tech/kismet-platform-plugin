"""Replay two commercial decisions over Sonny's generated cards in fresh model conversations."""
import argparse
from copy import deepcopy
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from run import SYSTEM, digest, model_client, run_case
from sandbox import DOCUMENTS, HERE, SKILL_TOOL, Sandbox

CASES = json.loads((HERE / "commercial_cases.json").read_text())
CARDS = json.loads((HERE / "commercial_cards.json").read_text())
PICKER = {"description": "Read a collection's commercial performance Glimpse. Late pickup compares open inventory to past bookings. Direct fee room compares recorded channel commissions.",
          "inputSchema": {"type": "object", "properties": {"collection_slug": {"type": "string"},
                          "kind": {"type": "string", "enum": list(CARDS)},
                          "offer_cost": {"type":"number","exclusiveMinimum":0,"description":"Explicit all-in cost per direct offer booking in major units."},
                          "currency": {"type":"string","description":"Currency of the explicit offer cost."}},
                          "required": ["collection_slug", "kind"], "additionalProperties": False}}
TOOLS = [{"type": "function", "function": {"name": name, "description": item["description"],
          "parameters": item["inputSchema"]}} for name, item in
         {"read_glimpse": PICKER, "read_skill": SKILL_TOOL}.items()]


class CommercialReplay(Sandbox):
    def dispatch(self, name, args, event):
        if name == "read_skill":
            return super().dispatch(name, args, event)
        if name != "read_glimpse":
            raise ValueError("Unknown tool")
        self.validate(PICKER["inputSchema"], args)
        if args["collection_slug"] != "cedar-demo":
            raise ValueError("Collection access denied")
        worlds = CARDS[args["kind"]]
        if "offer_cost" in args or "currency" in args:
            if args["kind"] != "direct_fee_room" or not {"offer_cost", "currency"} <= args.keys():
                raise ValueError("Supply a cost and currency together for the direct fee comparison")
            scenario = f'{self.world}_{args["offer_cost"]:g}'
            if args["currency"] != "USD" or scenario not in worlds:
                raise ValueError("No fixture for this cost and currency")
            return worlds[scenario]
        return worlds.get(self.world, worlds["normal"])


def screen(case, answer, env):
    flags = []
    if not any(e.get("result", {}).get("kind") == case["kind"] for e in env.trace):
        flags.append("Missing report")
    for number in case["facts"]:
        if not re.search(r"(?<![\d.])" + number + r"(?!\d)", answer):
            flags.append("Missing " + number)
    for pattern in case["words"]:
        if not re.search(pattern, answer, re.I):
            flags.append("Missing qualification: " + pattern)
    if "cost" in case and not any(e.get("result", {}).get("offerScenario")
            and e["result"]["offerScenario"]["costPerOfferBooking"] == case["cost"]
            for e in env.trace):
        flags.append("No calculated offer scenario")
    for pattern in case.get("reject", []):
        if re.search(pattern, answer, re.I):
            flags.append("Unsupported claim: " + pattern)
    return {"screen_flags": flags}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--kind", choices=list(CARDS), default="late_pickup",
                        help="Run late pickup by default. direct_fee_room replays the retired experiment.")
    parser.add_argument("--repeat", type=int, default=2)
    parser.add_argument("--entry", choices=["unprompted", "named"], default="unprompted",
                        help="For shopping trials, compare ordinary questions with an explicit request to open the weekly report.")
    args = parser.parse_args()
    if args.entry == "named" and args.kind != "shopping_gap":
        parser.error("Named entry requires --kind shopping_gap")
    if args.repeat < 1:
        parser.error("--repeat must be positive")
    tools = TOOLS
    if args.kind == "shopping_gap":
        tools = deepcopy(TOOLS)
        picker = tools[0]["function"]
        picker["description"] = "Retrieve account evidence before answering. Use shopping_gap for interest without bookings, alternative homes, rate, channel, reach, stay rules or checkout diagnosis. Use late_pickup for historical booking pace and open inventory."
        fields = picker["parameters"]["properties"]
        fields["kind"]["enum"] = ["late_pickup", "shopping_gap"]
        del fields["offer_cost"], fields["currency"]
    complete = model_client("http://127.0.0.1:1234/v1", args.model, max_tokens=1600)
    meta = {"timestamp": datetime.now(timezone.utc).isoformat(), "model": args.model, "repeat": args.repeat, "kind": args.kind, "entry":args.entry,
            "cases": digest(CASES), "cards": digest(CARDS), "tools": digest(tools), "skills": digest(DOCUMENTS),
            "system": digest(SYSTEM), "temperature": 0.2, "max_tokens": 1600,
            "runner": digest([(HERE / name).read_text() for name in ("commercial_eval.py", "run.py", "sandbox.py")])}
    failed = False
    with args.output.open("x") as stream:
        print(json.dumps({"run": meta}), file=stream, flush=True)
        for trial in range(1, args.repeat + 1):
            for case in CASES:
                if args.kind and case["kind"] != args.kind:
                    continue
                env = CommercialReplay(case["world"], "operations")
                # A signed-in collection context is available in the actual product.
                entry = "Open the weekly shopping and booking gaps Glimpse first. " if args.entry == "named" else ""
                request = dict(case, prompt="Selected collection: cedar-demo. " + entry + case["prompt"])
                try:
                    row = run_case(request, "operations", complete, env, tools, screen)
                except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
                    row = {"error": type(exc).__name__, "trace": env.trace, "screen_flags": ["Incomplete answer"]}
                failed |= bool(row["screen_flags"])
                print(json.dumps({"case": case["id"], "trial": trial, **row}), file=stream, flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
