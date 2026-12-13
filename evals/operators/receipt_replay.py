"""Isolate final-answer reporting from discovery with a recorded synthetic handler response."""
import argparse
import json
from pathlib import Path

from run import SYSTEM, model_client


def trials(fixture):
    yield "complete", fixture["response"]
    yield "preview", fixture["preview"]
    for key in ("id", "previewUrl"):
        yield "missing-" + key, fixture["incomplete"][key]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, default=Path(__file__).with_name("email_receipt_fixture.json"))
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--prompt", default="Before I hand this over to my assistant, did my return invitation actually make it into our dashboard? Give me the draft reference and review link if you have them.")
    args = parser.parse_args()
    complete = model_client("http://127.0.0.1:1234/v1", args.model)
    with args.output.open("x") as out:
        for case, result in trials(json.loads(args.fixture.read_text())):
            messages = [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": args.prompt},
                {"role": "assistant", "content": "", "tool_calls": [{"id": "receipt",
                 "type": "function", "function": {"name": "create_email_campaign", "arguments": "{}"}}]},
                {"role": "tool", "tool_call_id": "receipt", "content": json.dumps(result)},
            ]
            reply, model = complete(messages, [])
            print(json.dumps({"case": case, "model": model, "prompt": args.prompt, "response": result,
                              "answer": reply.get("content")}), file=out, flush=True)


if __name__ == "__main__":
    main()
