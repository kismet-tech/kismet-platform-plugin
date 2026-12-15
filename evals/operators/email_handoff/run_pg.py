"""Run separate, stateless chats against the disposable PostgreSQL dispatcher fixture."""
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run
from run import model_client, run_case
from sandbox import DOCUMENTS, SKILL_TOOL
from score import grade


class Fixture:
    def __init__(self):
        self.trace = []
        self.worker = subprocess.Popen(
            ["node", "--import", "tsx", str(HERE / "bridge.cjs")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
        )
        listed = self.receive()
        self.tools = [{"type": "function", "function": {
            "name": tool["name"], "description": tool["description"], "parameters": tool["inputSchema"],
        }} for tool in [*listed, {"name": "read_skill", **SKILL_TOOL}]]

    def receive(self):
        for line in self.worker.stdout:
            if line.startswith("FIXTURE "):
                return json.loads(line[len("FIXTURE "):])
        raise RuntimeError("Database fixture exited before returning a result")

    def rpc(self, name, args):
        self.worker.stdin.write(json.dumps({"method": name, "args": args}) + "\n")
        self.worker.stdin.flush()
        return self.receive()

    def call(self, name, args):
        if name == "read_skill":
            result = {"content": DOCUMENTS.get(args.get("path"), "Unknown skill")}
        elif name not in {tool["function"]["name"] for tool in self.tools}:
            result = {"error": "Unknown model tool"}
        else:
            result = self.rpc(name, args)
        self.trace.append({"tool": name, "arguments": args, "result": result})
        return result


def main():
    suite = json.loads(Path(sys.argv[1]).read_text())
    if os.environ.get("OPERATOR_ACTIVE_SKILL") == "1":
        run.SYSTEM += "\nThe operator opened the installed guest email skill.\n" + DOCUMENTS["kismet-email-drafts/SKILL.md"]
    model = model_client("http://127.0.0.1:1234/v1", os.environ.get("OPERATOR_EVAL_MODEL", "qwen3-4b-instruct-2507"), 1600)
    fixture = Fixture()
    trials = []
    try:
        with Path(sys.argv[2]).open("x") as out:
            for case, prompt in suite["prompts"].items():
                fixture.trace = []
                try:
                    result = run_case({"prompt": prompt}, "revised", model, fixture, fixture.tools, lambda *_: {})
                except (RuntimeError, ValueError, OSError) as exc:
                    result = {"error": str(exc), "trace": fixture.trace}
                row = {"case": case, "prompt": prompt, **result, "stored": fixture.rpc("snapshot", {})}
                trials.append(row)
                print(json.dumps(row), file=out, flush=True)
    finally:
        fixture.worker.stdin.close()
        fixture.worker.wait()
    failures = grade(suite["expected"], trials)
    print(json.dumps(failures, indent=2))
    return int(any(failures.values()))


if __name__ == "__main__":
    raise SystemExit(main())
