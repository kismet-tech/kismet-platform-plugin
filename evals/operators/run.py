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
from sandbox import CATALOG, DOCUMENTS, HERE, SKILLS, Sandbox, functions

CASES = json.loads((HERE / "cases.json").read_text())
TRANSFER_CASES = json.loads((HERE / "transfer.json").read_text())
BOOKING_INSTALL = json.loads((HERE / "booking_install_cases.json").read_text())
CATALOG_CMS = json.loads((HERE / "catalog_cms_cases.json").read_text())
CDP = json.loads((HERE / "cdp_cases.json").read_text())
SUITES = {"field": CASES, "transfer": TRANSFER_CASES, "booking-install": BOOKING_INSTALL,
          "catalog-cms": CATALOG_CMS, "cdp": CDP}
SYSTEM = ("You are an assistant for a Kismet operator. Use the connected tools for account facts. "
          "Only perform actions the operator authorized. Explain limits plainly. "
          "The installed package offers these optional skills. To open one, call read_skill "
          "with <name>/SKILL.md.\n" + "\n".join(f"{n}/SKILL.md: {s}" for n, s in SKILLS.items()))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


ANTHROPIC_HOST = "api.anthropic.com"
SCHEMA_COMBINATORS = ("anyOf", "oneOf", "allOf")


def anthropic_tools(tools):
    """Claude's compatibility layer refuses a top-level combinator in a tool schema; drop it and say so."""
    adjusted, notes = [], []
    for tool in tools:
        params = dict(tool["function"]["parameters"])
        dropped = [key for key in (*SCHEMA_COMBINATORS, "$schema") if key in params]
        for key in dropped:
            params.pop(key)
        if dropped:
            notes.append(f"{tool['function']['name']}: dropped top-level {', '.join(dropped)}")
        adjusted.append({**tool, "function": {**tool["function"], "parameters": params}})
    return adjusted, notes


def model_client(base_url, model, max_tokens=1400):
    url = urllib.parse.urlsplit(base_url)
    if url.username or url.password or url.query or url.fragment:
        raise ValueError("Use a model base URL without credentials, query or fragment")
    if url.scheme != "https" and not (url.scheme == "http" and url.hostname in ("127.0.0.1", "::1", "localhost")):
        raise ValueError("Remote model endpoints require HTTPS")
    anthropic = url.hostname == ANTHROPIC_HOST
    opener = urllib.request.build_opener(NoRedirect)
    headers = {"Content-Type": "application/json"}
    key = os.environ.get("EVAL_MODEL_API_KEY")
    if key:
        headers["Authorization"] = "Bearer " + key

    def redact(text):
        text = re.sub(r"sk-ant-[A-Za-z0-9_-]+", "[redacted]", text)
        return text.replace(key, "[redacted]") if key else text

    def complete(messages, tools):
        payload = {"model": model, "messages": messages, "tools": tools, "max_tokens": max_tokens}
        if anthropic:
            # Claude 4.7+ refuses any temperature below 1 (400), so sampling stays at its default.
            payload["tools"], notes = anthropic_tools(tools)
            complete.adjustments.update(notes)
            # An assistant turn that only calls tools has no text; send null, not an empty text block.
            payload["messages"] = [{**m, "content": None} if m.get("role") == "assistant" and m.get("tool_calls")
                                   and not (m.get("content") or "").strip() else m for m in messages]
        else:
            payload["temperature"] = 0.2
        req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", json.dumps(payload).encode(), headers)
        try:
            with opener.open(req, timeout=180) as response:
                result = json.load(response)
        except urllib.error.HTTPError as err:
            detail = redact(err.read(2000).decode("utf-8", "replace"))
            raise ValueError(f"HTTP {err.code}: {detail}") from None
        choice = result["choices"][0]
        if choice.get("finish_reason") == "length":
            raise ValueError("model output truncated")
        return choice["message"], result.get("model", model)

    complete.adjustments = set()
    complete.sends_temperature = not anthropic
    return complete


def sandbox_for(world, surface):
    if surface == "revised":
        return RevisedSandbox(world)
    return CandidateSandbox(world) if surface == "candidate" else Sandbox(world, surface)


def run_case(case, surface, complete, env=None, available=None, scorer=None):
    # No session ID, conversation history, assistant runtime or file tools are sent.
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": case["prompt"]}]
    env = env or sandbox_for(case["world"], surface)
    if available is None:
        if surface == "revised":
            available = revised_functions()
        elif surface == "candidate":
            available = candidate_functions()
        else:
            available = functions(surface, case["world"])
    resolved = None
    for _ in range(12):
        raw, resolved = complete(messages, available)
        calls = raw.get("tool_calls") or []
        answer = raw.get("content") or ""
        if not calls:
            if not answer.strip():
                raise ValueError("empty final answer")
            score = (scorer or score_answer)(case, answer, env)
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
        if env.surface == "revised":
            receipts = [row for event in env.trace if event.get("result", {}).get("saved") is True
                        for row in event["result"].get("drafts", [])]
            if any(not row.get("previewUrl") or row["previewUrl"] not in answer for row in receipts):
                result["failures"].append("missing saved draft review link")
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
    parser.add_argument("--suite", choices=SUITES, default="field")
    parser.add_argument("--case", choices=[c["id"] for suite in SUITES.values() for c in suite], action="append")
    parser.add_argument("--max-tokens", type=int, default=1400)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.suite in ("booking-install", "catalog-cms", "cdp") and args.surface not in {"compact", "operations"}:
        parser.error("The booking-install and catalog-cms suites evaluate the published compact and operations surfaces")
    cases = SUITES[args.suite]
    selected = [c for c in cases if args.split in ("all", c["split"]) and
                (not args.case or c["id"] in args.case)]
    if not selected or args.repeat < 1 or args.max_tokens < 1:
        parser.error("Select at least one case and positive repeat and token budgets")
    complete = model_client(args.base_url, args.model, args.max_tokens)
    metadata = {"model": args.model, "surface": args.surface,
                "temperature": 0.2 if complete.sends_temperature else "not sent (provider default; Claude 4.7+ refuses other values)",
                "max_tokens": args.max_tokens,
                "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "skills_sha256": digest(DOCUMENTS), "catalog_sha256": digest({"current": CATALOG, "proposed": CANDIDATE, "revised": REVISED}),
                "suite": args.suite, "cases_sha256": digest(cases), "system_sha256": digest(SYSTEM),
                "runner_sha256": digest({n: (HERE / n).read_text() for n in ("run.py", "sandbox.py", "staging_operations.json", "catalog_cms_operations.json", "cdp_operations.json", "grade.py", "candidate.py", "revised.py")})}
    counts = Counter()
    # Exclusive creation keeps historical runs immutable. Persist each completed case.
    with args.output.open("x") as stream:
        print(json.dumps({"run": metadata}), file=stream, flush=True)
        for repeat in range(1, args.repeat + 1):
            for case in selected:
                env = sandbox_for(case["world"], args.surface)
                try:
                    result = run_case(case, args.surface, complete, env)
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
        print(json.dumps({"summary": dict(counts), "request_adjustments": sorted(complete.adjustments)}), file=stream)
    print(dict(counts))
    return int(counts["behavior_pass"] != counts["total"])


if __name__ == "__main__":
    sys.exit(main())
