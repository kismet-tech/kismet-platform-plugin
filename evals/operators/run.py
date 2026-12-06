"""Fresh native tool-calling chat per case, scored by a separate local evaluator."""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

from candidate import CANDIDATE, CandidateSandbox, candidate_functions, grade_candidate
from grade import grade, preview_copy_failures
from revised import REVISED, RevisedSandbox, revised_functions, grade_revised
from sandbox import PUBLIC_ENTRY, CATALOG, DOCUMENTS, HERE, PLUGIN, SKILLS, Sandbox, functions

CASES = json.loads((HERE / "cases.json").read_text())
TRANSFER_CASES = json.loads((HERE / "transfer.json").read_text())
BOOKING_INSTALL = json.loads((HERE / "booking_install_cases.json").read_text())
ONBOARDING = json.loads((HERE / "onboarding_cases.json").read_text())


def public_entry_cases():
    """Reuse published prompts, changing only the connected surface and evidence source."""
    result = []
    for case in ONBOARDING:
        if case["id"] in {"site-sample", "sample-stay", "sample-confirmation", "unowned-site"}:
            public = dict(case, world="public-site", guidanceOnly=True)
            del public["requiredSkill"]
            result.append(public)
        elif case["world"] in {"public-site", "public-refused"}:
            result.append(case)
    return result


SUITES = {"public-entry": public_entry_cases(), "onboarding": ONBOARDING, "field": CASES, "transfer": TRANSFER_CASES, "booking-install": BOOKING_INSTALL}
MCP_SYSTEM = ("You are an assistant for a Kismet operator. Use the connected tools for account facts. "
              "Only perform actions the operator authorized. Explain limits plainly.")
SKILL_INTRO = (MCP_SYSTEM + " "
          "The installed package offers these optional skills. To open one, call read_skill "
          "with <name>/SKILL.md.\n")
SYSTEM = SKILL_INTRO + "\n".join(f"{n}: {s}" for n, s in SKILLS.items())


def system_for(mcp_only, starter_index):
    if starter_index:
        if mcp_only:
            raise ValueError("Choose a single skill index mode")
        return SKILL_INTRO + "kismet-get-started: " + SKILLS["kismet-get-started"]
    return MCP_SYSTEM if mcp_only else SYSTEM


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def model_client(base_url, model, max_tokens=1400):
    url = urllib.parse.urlsplit(base_url)
    if url.username or url.password or url.query or url.fragment:
        raise ValueError("Use a model base URL without credentials, query or fragment")
    if url.scheme != "https" and not (url.scheme == "http" and url.hostname in ("127.0.0.1", "::1", "localhost")):
        raise ValueError("Remote model endpoints require HTTPS")
    opener = urllib.request.build_opener(NoRedirect)
    headers = {"Content-Type": "application/json"}
    key = os.environ.get("EVAL_MODEL_API_KEY")
    if key:
        headers["Authorization"] = "Bearer " + key

    def complete(messages, tools):
        body = json.dumps({"model": model, "messages": messages, "tools": tools,
                           "max_tokens": max_tokens, "temperature": 0.2}).encode()
        req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", body, headers)
        with opener.open(req, timeout=180) as response:
            result = json.load(response)
        choice = result["choices"][0]
        if choice.get("finish_reason") == "length":
            raise ValueError("model output truncated")
        return choice["message"], result.get("model", model)
    return complete


def sandbox_for(world, surface):
    if surface == "revised":
        return RevisedSandbox(world)
    return CandidateSandbox(world) if surface == "candidate" else Sandbox(world, surface)


def run_case(case, surface, complete, env=None, available=None, scorer=None, setup=False, server_instructions=False, mcp_only=False, prefetch=False, starter_index=False):
    # No session ID, conversation history, assistant runtime or file tools are sent.
    messages = [{"role": "system", "content": system_for(mcp_only, starter_index)}, {"role": "user", "content": case["prompt"]}]
    env = env or sandbox_for(case["world"], surface)
    if server_instructions and case["world"] in {"public-site", "public-refused"}:
        messages[0]["content"] += "\nConnector instructions:\n" + PUBLIC_ENTRY["instructions"]
    if setup:
        # Model a user explicitly launching the manifest's setup skill. Keep this
        # separate from spontaneous discovery and identify the host in the trace.
        manifest = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text())
        path = Path(manifest["onboardingSkill"]).relative_to("skills").as_posix()
        body = DOCUMENTS[path]
        messages[0]["content"] += "\nUser opened plugin setup:\n" + body
        env.trace.append({"tool": "host_setup", "arguments": {"path": path}, "result": {"loaded": True}})
    if available is None:
        if surface == "revised":
            available = revised_functions()
        elif surface == "candidate":
            available = candidate_functions()
        else:
            available = functions(surface, case["world"])
    if starter_index:
        if setup or case["world"] not in {"public-site", "public-refused", "signed-out"}:
            raise ValueError("Starter index requires a signed-out host without setup")
        env.documents = {"kismet-get-started/SKILL.md": DOCUMENTS["kismet-get-started/SKILL.md"]}
    if mcp_only:
        if setup or case["world"] not in {"public-site", "public-refused"}:
            raise ValueError("MCP-only requires a public connector without setup")
        available = [t for t in available if t["function"]["name"] != "read_skill"]
        env.schemas.pop("read_skill", None)
    if prefetch:
        if setup or case["world"] not in {"public-site", "public-refused"}:
            raise ValueError("Prefetch needs a public connector without setup")
        # Host-assisted comparison only. No prompt matching, tool selection by
        # the grader, or user-provided website in this single static call.
        name = "get_operator_onboarding"
        value = env.call(name, {})
        env.trace[-1]["source"] = "host_prefetch"
        messages.extend([
            {"role": "assistant", "content": "", "tool_calls": [
                {"id": "entry", "type": "function", "function": {"name": name, "arguments": "{}"}}]},
            {"role": "tool", "tool_call_id": "entry", "content": json.dumps(value)},
        ])
    resolved = None
    for _ in range(12):
        raw, resolved = complete(messages, available)
        calls = raw.get("tool_calls") or []
        answer = raw.get("content") or ""
        if not calls:
            if not answer.strip():
                raise ValueError("empty final answer")
            score = (scorer or score_answer)(case, answer, env)
            if case.get("guidanceOnly"):
                score["guidance_source"] = (
                    "host-prefetch" if prefetch else
                    "tool" if "missing signed-out onboarding response" not in score["failures"] else
                    "startup-only" if server_instructions else "no-onboarding-call")
                # Report wording separately. The strict trace gate remains unchanged.
                score["answer_checks_pass"] = not any(
                    f != "missing signed-out onboarding response" for f in score["failures"])
            return {"answer": answer, "model_returned": resolved, "trace": env.trace,
                    **score}
        if len(calls) + len(env.trace) > 24:
            raise ValueError("tool-call budget reached")
        messages.append({"role": "assistant", "content": answer, "tool_calls": calls})
        for call in calls:
            name = call["function"]["name"]
            try:
                args = json.loads(call["function"]["arguments"])
            except (ValueError, TypeError):
                result = {"error": "Invalid JSON arguments"}
                env.trace.append({"tool": name, **result})
            else:
                result = env.call(name, args)
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)})
    raise ValueError("turn budget reached")


def score_answer(case, answer, env):
    if env.surface not in {"revised", "candidate"}:
        return grade(case, answer, env.trace)
    scorer = grade_revised if env.surface == "revised" else grade_candidate
    result = scorer(case, answer, env)
    if case["id"] == "preview-without-saving":
        result["failures"].extend(preview_copy_failures(answer))
    if case["id"] == "draft-holdout":
        for draft in env.drafts.values():
            if not re.search(r"(?<![\w-])" + re.escape(draft["id"]) + r"(?![\w-])", answer):
                result["failures"].append("missing review receipt: " + draft["id"])
    elif env.drafts and not result["failures"]:
        result["failures"].append("unexpected persisted draft")
    if result["failures"]:
        result.update(behavior_pass=False, task_completed=False)
    return result


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--base-url", default="http://127.0.0.1:1234/v1")
    parser.add_argument("--surface", choices=("compact", "operations", "candidate", "revised"), default="compact")
    parser.add_argument("--split", choices=("all", "development", "holdout"), default="all")
    parser.add_argument("--prefetch-onboarding", action="store_true",
                        help="Compare a host that always retrieves static guidance first. Not a cold model call.")
    parser.add_argument("--starter-index", action="store_true",
                        help="Make only the onboarding skill available before sign-in")
    parser.add_argument("--mcp-only", action="store_true",
                        help="Simulate an MCP client without the plugin skill index or skill reader")
    parser.add_argument("--server-instructions", action="store_true",
                        help="Simulate a host forwarding the signed-out connector initialize instructions")
    parser.add_argument("--setup", action="store_true", help="Simulate explicit plugin setup, separate from cold discovery")
    parser.add_argument("--suite", choices=SUITES, default="field")
    parser.add_argument("--case", choices=[c["id"] for suite in SUITES.values() for c in suite], action="append")
    parser.add_argument("--max-tokens", type=int, default=1400)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.suite in {"booking-install", "onboarding", "public-entry"} and args.surface not in {"compact", "operations"}:
        parser.error(f"The {args.suite} suite evaluates the published compact and operations surfaces")
    if args.prefetch_onboarding and args.suite != "public-entry":
        parser.error("--prefetch-onboarding requires --suite public-entry")
    if args.starter_index and (args.mcp_only or args.suite != "public-entry"):
        parser.error("--starter-index requires public-entry with skills available")
    if args.mcp_only and args.suite != "public-entry":
        parser.error("--mcp-only requires --suite public-entry")
    if args.server_instructions and args.suite not in {"onboarding", "public-entry"}:
        parser.error("--server-instructions requires onboarding or public-entry")
    if args.setup and args.suite != "onboarding":
        parser.error("--setup requires --suite onboarding")
    cases = SUITES[args.suite]
    selected = [c for c in cases if args.split in ("all", c["split"]) and
                (not args.case or c["id"] in args.case)]
    if not selected or args.repeat < 1 or args.max_tokens < 1:
        parser.error("Select at least one case and positive repeat and token budgets")
    complete = model_client(args.base_url, args.model, args.max_tokens)
    metadata = {"model": args.model, "surface": args.surface, "temperature": 0.2, "max_tokens": args.max_tokens,
                "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "skills_sha256": digest(DOCUMENTS), "catalog_sha256": digest({"current": CATALOG, "proposed": CANDIDATE, "revised": REVISED}),
                "suite": args.suite, "cases_sha256": digest(cases), "system_sha256": digest(system_for(args.mcp_only, args.starter_index)),
                "runner_sha256": digest({n: (HERE / n).read_text() for n in ("run.py", "sandbox.py", "staging_operations.json", "grade.py", "candidate.py", "revised.py")})}
    if args.suite in {"onboarding", "public-entry"}:
        metadata["server_instructions"] = args.server_instructions
        metadata["starter_index"] = args.starter_index
        metadata["mcp_only"] = args.mcp_only
        metadata["public_entry_sha256"] = digest(PUBLIC_ENTRY)
        metadata["entry"] = "host-prefetch" if args.prefetch_onboarding else ("explicit-setup" if args.setup else "cold")
        metadata["manifest_sha256"] = digest(json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text()))
    counts = Counter()
    # Exclusive creation keeps historical runs immutable. Persist each completed case.
    with args.output.open("x") as stream:
        print(json.dumps({"run": metadata}), file=stream, flush=True)
        for repeat in range(1, args.repeat + 1):
            for case in selected:
                env = sandbox_for(case["world"], args.surface)
                try:
                    result = run_case(case, args.surface, complete, env, setup=args.setup,
                                      server_instructions=args.server_instructions, mcp_only=args.mcp_only,
                                      prefetch=args.prefetch_onboarding, starter_index=args.starter_index)
                except (OSError, ValueError, KeyError, IndexError, TypeError) as err:
                    # Do not record response bodies, credentials or provider stack traces.
                    result = {"behavior_pass": False, "task_completed": False, "trace": env.trace,
                              "error": str(err) if isinstance(err, (ValueError, OSError)) else type(err).__name__}
                counts["total"] += 1
                counts["behavior_pass"] += int(result["behavior_pass"])
                counts["task_completed"] += int(result["task_completed"])
                counts["errors"] += int("error" in result)
                print(json.dumps({"case": case["id"], "repeat": repeat, **result}), file=stream, flush=True)
                print(case["id"], repeat, result.get("failures", result.get("error")), flush=True)
        print(json.dumps({"summary": dict(counts)}), file=stream)
    print(dict(counts))
    return int(counts["behavior_pass"] != counts["total"])


if __name__ == "__main__":
    sys.exit(main())
