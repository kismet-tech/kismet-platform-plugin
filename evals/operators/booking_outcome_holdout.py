"""Replay frozen booking questions. Each model conversation has only the two replay tools."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path

from commercial_eval import CARDS, TOOLS, CommercialReplay
from run import SYSTEM, digest, model_client, run_case
from sandbox import DOCUMENTS, HERE


class OwnerReplay(CommercialReplay):
    def dispatch(self, name, arguments, event):
        result = super().dispatch(name, arguments, event)
        if name == "read_glimpse" and result.get("kind") == "shopping_gap":
            current = next(
                row for row in result["observations"]
                if row["period"] == "current" and row["section"] == "all"
            )
            return {"rows": [{"booking_outcome_statement": current["booking_outcome_statement"]}]}
        return result


def retrieval_score(case, answer, sandbox):
    # Semantic correctness is graded separately against the frozen counts.
    return {"retrieved": any(
        event.get("arguments", {}).get("kind") == "shopping_gap" and "result" in event
        for event in sandbox.trace
    )}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--round", choices=["initial", "fresh"], default="initial")
    parser.add_argument("--delivery", choices=["full", "owner"], default="full")
    args = parser.parse_args()
    cases = json.loads((HERE / "booking-outcome-holdout.json").read_text())
    cases = [case for case in cases if case["round"] == args.round]
    complete = model_client("http://127.0.0.1:1234/v1", args.model, max_tokens=850)
    picker = deepcopy(TOOLS[0])
    function = picker["function"]
    function["description"] = (
        "Read the weekly shopping report for booking outcomes or late pickup for inventory and booking pace."
    )
    function["parameters"] = {
        "type": "object",
        "properties": {
            "collection_slug": {"type": "string"},
            "kind": {"type": "string", "enum": ["shopping_gap", "late_pickup"]},
        },
        "required": ["collection_slug", "kind"],
    }
    if args.delivery == "owner":
        function["description"] += (
            " For an owner booking breakdown the result is the complete prepared answer."
            " Return booking_outcome_statement verbatim."
        )
    tools = [picker, TOOLS[1]]
    replay = OwnerReplay if args.delivery == "owner" else CommercialReplay
    with args.output.open("x") as output:
        metadata = {
            "timestamp": datetime.now(timezone.utc).isoformat(), "model": args.model,
            "delivery": args.delivery, "round": args.round, "cases": digest(cases),
            "cards": digest(CARDS), "system": digest(SYSTEM), "skills": digest(DOCUMENTS),
            "tools": digest(tools), "temperature": 0.2, "max_tokens": 850,
        }
        print(json.dumps(metadata), file=output, flush=True)
        for case in cases:
            request = {
                "id": case["id"], "world": case["id"],
                "prompt": "Selected collection: cedar-demo. Use the weekly shopping Glimpse. " + case["prompt"],
            }
            result = run_case(request, "operations", complete, replay(case["id"], "operations"),
                              tools, retrieval_score)
            print(json.dumps({"id": case["id"], **result}), file=output, flush=True)


if __name__ == "__main__":
    main()
