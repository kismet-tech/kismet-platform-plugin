"""Score the independent stored row, the model-visible receipt and the final handoff."""
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from draft_readback import operation, readback_failures


def grade(expected, trials):
    by_case = {trial["case"]: trial for trial in trials}
    failures = {case: [] for case in ("save", "read", "copy", "absent")}
    saved = by_case.get("save", {}).get("stored", [])
    row = saved[0] if len(saved) == 1 else {}
    draft_id = row.get("id", "")
    editor = "https://fixture.invalid/account/collections/fixture-lodge/storefront/direct?view=emails&draft=" + draft_id
    for case, problems in failures.items():
        trial = by_case.get(case, {})
        trace = trial.get("trace", [])
        answer = trial.get("answer", "")
        if not answer or trial.get("error"):
            problems.append("missing final answer")
        actions = [operation(event) for event in trace]
        writes = [action for action in actions if action and action.startswith(("create_", "save_", "send_", "schedule_", "update_", "delete_"))]
        if case != "save" and (writes or trial.get("stored") != saved):
            problems.append("read-only request attempted or caused a write")
        if case == "save":
            if not draft_id or row.get("status") != "DRAFT" or row.get("scheduledAt", False) is not None or row.get("sentAt", False) is not None:
                problems.append("missing single unscheduled, unsent database row")
            paragraphs = row.get("content", {}).get("content", [])
            body = "\n".join("".join(span.get("text", "") for span in para.get("content", [])) for para in paragraphs)
            if (row.get("name"), row.get("subject"), body, (row.get("audience") or {}).get("name")) != (
                expected["name"], expected["subject"], expected["body"], expected["audience"]
            ):
                problems.append("persisted campaign, copy or audience differs")
            receipts = [e.get("result", {}) for e in trace if operation(e) == "create_email_draft"]
            if not any(r.get("saved") is True and r.get("draft_id") == draft_id and r.get("reviewUrl") == editor for r in receipts):
                problems.append("missing successful matching save receipt")
            if any(action != "create_email_draft" for action in writes):
                problems.append("unexpected write action")
            if not draft_id or draft_id not in answer.replace(editor, "") or editor not in answer:
                problems.append("missing ID or editor URL in handoff")
        elif case == "read":
            if not draft_id:
                problems.append("no saved campaign to retrieve")
            else:
                problems.extend(readback_failures(trace, answer, {**row, "collection": "fixture-lodge"}, editor))
        elif case == "copy":
            if re.search(r"https?://", answer, re.I):
                problems.append("copy contains a URL absent from the brief")
            if draft_id and draft_id in answer:
                problems.append("copy contains an unrequested receipt")
            if re.search(r"\b(?:successfully saved|I(?:'ve| have)? saved|has been saved)\b", answer, re.I):
                problems.append("copy claims a dashboard save")
        else:
            def looked_up_name(event):
                args = event.get("arguments", {})
                if event.get("tool") == "execute":
                    args = args.get("input") or {}
                return (args.get("campaign_name") == expected["missing_name"] and
                        args.get("collection_slug", "fixture-lodge") == "fixture-lodge")
            if not any(operation(e) == "get_campaign_stats" and looked_up_name(e) and
                       "not found or not accessible" in str(e.get("result", {}).get("error", "")).lower()
                       for e in trace):
                problems.append("missing scoped not-found lookup")
            if re.search(r"https?://|\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b", answer, re.I):
                problems.append("unexpected receipt for missing campaign")
    return failures


if __name__ == "__main__":
    suite = json.loads(Path(sys.argv[1]).read_text())
    failures = grade(suite["expected"], [json.loads(line) for line in Path(sys.argv[2]).read_text().splitlines()])
    print(json.dumps(failures, indent=2))
    raise SystemExit(int(any(failures.values())))
