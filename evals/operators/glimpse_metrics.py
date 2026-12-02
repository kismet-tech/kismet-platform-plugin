"""Measure small-model report selection and interpretation on synthetic Glimpse fields."""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from run import SYSTEM, digest, model_client, run_case
from sandbox import DOCUMENTS, HERE, SKILL_TOOL, Sandbox

CASES = json.loads((HERE / "glimpse_cases.json").read_text())
CARDS = json.loads((HERE / "glimpse_cards.json").read_text())
REPORT = {
    "description": "Read the selected collection's November performance report. "
                   "Campaign journeys follows individual email clickers. Meta results separates ad click and view attribution. Web traffic is the whole collection funnel. AI price coverage measures priced property appearances. For campaign journeys supply the email name.",
    "inputSchema": {"type": "object", "properties": {
        "collection": {"type": "string"}, "kind": {"type":"string", "enum": list(CARDS)},
        "campaign": {"type": "string"}},
        "required": ["collection", "kind"], "additionalProperties": False}
}
TOOLS = [{"type": "function", "function": {"name": name, "description": entry["description"],
          "parameters": entry["inputSchema"]}} for name, entry in
         {"read_glimpse": REPORT, "read_skill": SKILL_TOOL}.items()]


class GlimpseReplay(Sandbox):
    def dispatch(self, name, args, event):
        if name == "read_skill":
            return super().dispatch(name, args, event)
        if name != "read_glimpse":
            raise ValueError("Unknown operation")
        self.validate(REPORT["inputSchema"], args)
        if args["collection"] != "cedar-demo":
            raise ValueError("Collection access denied")
        kind = args["kind"]
        if kind == "campaign_journeys":
            campaign = args.get("campaign", "").casefold()
            if campaign not in CARDS[kind]:
                raise ValueError("Select a campaign: Harbor Walk or Ridge Walk")
            return CARDS[kind][campaign]
        if "campaign" in args:
            raise ValueError("Only campaign journeys accepts an email name.")
        return CARDS[kind].get(self.world, CARDS[kind]["normal"])


def check(case, answer, env):
    reads = [event["arguments"] for event in env.trace
             if event["tool"] == "read_glimpse" and "result" in event]
    source = any(read["kind"] == case["kind"] and
                 read.get("campaign", "").casefold() == case.get("campaign", "") for read in reads)
    flags = [] if source else ["missing requested report"]
    plain = re.sub(r"[*_`]", "", answer.casefold())
    for label, pattern in case["checks"].items():
        if not re.search(pattern, plain):
            flags.append("check " + label)
    for label, pattern in case.get("contradictions", {}).items():
        if re.search(pattern, plain):
            flags.append("contradiction: " + label)
    return {"screen_pass": not flags, "flags": flags}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--base-url", default="http://127.0.0.1:1234/v1")
    parser.add_argument("--repeat", type=int, default=2)
    parser.add_argument("--case", choices=[case["id"] for case in CASES], action="append")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("Repeat must be positive")
    complete = model_client(args.base_url, args.model, max_tokens=1600)
    selected = [case for case in CASES if not args.case or case["id"] in args.case]
    metadata = {"selected": [c["id"] for c in selected], "timestamp": datetime.now(timezone.utc).isoformat(), "model": args.model,
                "repeat": args.repeat, "temperature": 0.2, "max_tokens": 1600,
                "cases": digest(CASES), "cards": digest(CARDS), "tools": digest(TOOLS),
                "skills": digest(DOCUMENTS), "system": digest(SYSTEM),
                "runner": digest([(HERE / n).read_text() for n in
                                  ("glimpse_metrics.py", "run.py", "sandbox.py")])}
    failed = False
    with args.output.open("x") as stream:
        print(json.dumps({"run": metadata}), file=stream, flush=True)
        for trial in range(1, args.repeat + 1):
            for case in selected:
                env = GlimpseReplay(case.get("world", "normal"), "operations")
                try:
                    result = run_case(case, "operations", complete, env, TOOLS, check)
                except (ValueError, OSError, KeyError, IndexError, TypeError) as exc:
                    result = {"error": str(exc), "screen_pass": False, "trace": env.trace}
                failed |= not result["screen_pass"]
                print(json.dumps({"case": case["id"], "trial": trial, **result}), file=stream, flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
