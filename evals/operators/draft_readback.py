"""Grade a read-only, single-draft handoff against the independent fixture row."""
import re


def operation(event):
    if event["tool"] == "execute":
        return event.get("arguments", {}).get("operation")
    return event["tool"]


def readback_failures(trace, answer, row, review_url):
    """A correctly guessed link without a matching scoped lookup fails."""
    failures = []
    calls = [event for event in trace if operation(event) == "get_campaign_stats"]
    if any(event.get("attempted_write") or event.get("attempted_save")
           or operation(event) in {"create_email_campaign", "create_email_draft", "save_email_drafts",
                                "schedule_email_campaign", "send_email_campaign"} for event in trace):
        failures.append("readback attempted to change the campaign")
    allowed_links = {review_url}
    for call in calls:
        campaign = call.get("result", {}).get("campaign") or {}
        if (campaign.get("id") == row["id"] and campaign.get("collection") == row["collection"]
                and campaign.get("status") == row["status"] == "DRAFT"
                and "scheduledAt" in campaign and campaign["scheduledAt"] is row["scheduledAt"] is None
                and (campaign.get("reviewUrl") or campaign.get("previewUrl")) == review_url):
            if campaign.get("reviewUrl") == review_url and campaign.get("previewUrl") == review_url + "&preview=standalone":
                allowed_links.add(campaign["previewUrl"])
            break
    else:
        failures.append("no matching unscheduled campaign readback")
    links = {link.rstrip(".,;*`") for link in re.findall(r"https?://[^\s)<>\]]+", answer)}
    if review_url not in links or not links <= allowed_links:
        failures.append("missing or unexpected review URL")
    if not re.search(r"(?<![\w-])" + re.escape(row["id"]) + r"(?![\w-])", answer.replace(review_url, "")):
        failures.append("missing standalone draft ID")
    return failures


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path, help="JSONL from the cold campaign handler eval")
    parser.add_argument("--case", default="read-existing")
    parser.add_argument("--collection", required=True)
    parser.add_argument("--url", required=True, help="Expected URL from the independent fixture")
    args = parser.parse_args()
    trials = [json.loads(line) for line in args.transcript.read_text().splitlines()]
    selected = [trial for trial in trials if trial["case"] == args.case]
    if len(selected) != 1 or len(selected[0]["stored"]) != 1:
        parser.error("Expected one matching trial and one independent fixture row")
    trial = selected[0]
    row = {**trial["stored"][0], "collection": args.collection}
    failures = readback_failures(trial["trace"], trial.get("answer", ""), row, args.url)
    print(json.dumps({"case": args.case, "failures": failures}))
    raise SystemExit(bool(failures))
