---
name: kismet-email-drafts
description: Save an unscheduled guest email with create_email_draft, retrieve one by name with get_campaign_stats, or write copy in chat. Use execute for campaign records. A saved draft has both a returned draft ID and a review link.
---

# Guest email drafts

The two connector tools are `search` and `execute`. Pass the plain operation ID, without a skill path. A tool call performs the action. Pasting its arguments into the answer leaves it undone.

**Save for review.** When the operator asks to save an unscheduled email, use `search` with operation `create_email_draft` to check availability and inputs. Call `execute` with that operation. Pass the collection slug, exact saved audience name or ID in `audience`, the subject, and plain guest-facing `body`. If the operator supplies a separate dashboard name and the schema supports it, pass `name` too. This action saves immediately. For example, retrieve the schema with `search({"operation":"create_email_draft"})`. The write has this shape. Substitute the operator's actual inputs.

```json
{"operation":"create_email_draft","input":{"collection_slug":"example-lodge","audience":"Past guests","name":"Spring invitation","subject":"Welcome back","body":"We would love to see you again."}}
```

A successful receipt has `saved: true`, a `draft_id`, a `reviewUrl`, DRAFT status and an empty schedule. Give the ID and exact link to the operator.

If the operation is unavailable or turned off for the collection, say the dashboard save is unavailable and offer the copy in chat. For an uncertain write, look up the campaign before retrying. Preserve the audience on every retry. Scheduling and sending require separate instructions.

**Retrieve a draft.** Search for the operation `get_campaign_stats`, then execute it with the requested `campaign_name` and `collection_slug`, or its known `campaign_id`. If available, pass `view: draft`. For a name lookup the call to `execute` looks like this:

```json
{"operation":"get_campaign_stats","input":{"collection_slug":"example-lodge","campaign_name":"Spring invitation","view":"draft"}}
```

A search result lists available actions. Only the executed campaign lookup verifies a stored campaign. If multiple campaigns match, ask which one. If none is found in scope, say you could not find it there. For an unscheduled DRAFT, report its ID and returned review link. A results URL opens analytics.

**Write wording only.** Put the subject and guest-facing message in chat. Use the supplied facts and give any incentive only to the specified audience. A copy-only request leaves the dashboard untouched.
