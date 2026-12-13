---
name: kismet-email-drafts
description: Write guest email copy using only supplied facts and URLs. If no URL was supplied, use a [booking link] placeholder. To check whether a named email exists or retrieve its editor link, call get_campaign_stats with campaign_name. Search lists tools only. Save an unscheduled email with create_email_draft and report it saved only with its returned ID and review URL.
---

# Guest email drafts

If your connector lists `create_email_draft` or `get_campaign_stats` directly, call that tool by its plain name. With the compact connector, pass the same plain operation ID to `search` and `execute`. A tool call performs the action. Pasting its arguments into the answer leaves it undone.

**Save for review.** Call `create_email_draft` when the operator asks to put a guest email in the dashboard. On a compact-only connector, look up its schema and pass that operation to `execute`. Pass the collection slug, exact saved audience name or ID in `audience`, the subject, and plain guest-facing `body`. If the operator supplies a separate dashboard name and the schema supports it, pass `name` too. This action saves immediately. For example, retrieve the schema with `search({"operation":"create_email_draft"})`. The write has this shape. Substitute the operator's actual inputs.

```json
{"operation":"create_email_draft","input":{"collection_slug":"example-lodge","audience":"Past guests","name":"Spring invitation","subject":"Welcome back","body":"We would love to see you again."}}
```

A successful receipt has `saved: true`, a `draft_id`, a `reviewUrl`, DRAFT status and an empty schedule. Give the ID and exact link to the operator.

If the operation is unavailable or turned off for the collection, say the dashboard save is unavailable and offer the copy in chat. For an uncertain write, look up the campaign before retrying. Preserve the audience on every retry. Scheduling and sending require separate instructions.

**Retrieve a draft.** Call `get_campaign_stats` directly if listed. On a compact-only connector, look up that operation and pass it to `execute`. Supply the requested `campaign_name` and `collection_slug`, or its known `campaign_id`. If available, pass `view: draft`. For a name lookup the call to `execute` looks like this:

```json
{"operation":"get_campaign_stats","input":{"collection_slug":"example-lodge","campaign_name":"Spring invitation","view":"draft"}}
```

A search result lists available actions. Only the executed campaign lookup verifies a stored campaign. If multiple campaigns match, ask which one. If none is found in scope, say you could not find it there. For an unscheduled DRAFT, report its ID and returned review link. A results URL opens analytics.

**Write wording only.** Put the subject and guest-facing message in chat. Use the supplied facts. When the operator has not supplied a verified booking URL, leave a plain-text [booking link] placeholder if the copy needs one. Give any incentive only to the specified audience. A copy-only request leaves the dashboard untouched.
