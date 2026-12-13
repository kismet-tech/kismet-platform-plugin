---
name: kismet-email-drafts
description: Find an existing unscheduled email campaign and its dashboard review link, save a requested draft, or write guestbook copy. Look up a named campaign with get_campaign_stats. When asked for wording, write the subject and guest message here directly. When asked to leave emails in the dashboard, find the audiences and save unscheduled campaigns. Report a save only with its returned draft ID and review link.
---

# Prepare email drafts

For a copy request, write the actual emails in chat. Label each audience, give its subject and guest-facing body, and stop there. Use only supplied facts about the property, guest, and offer. Keep shared copy consistent and include an incentive only for the audience the operator specified. Use booking links or coupon codes only when supplied by the operator or an authorized tool.

When someone asks whether an email was saved or where to open it, call `get_campaign_stats` with the original campaign name and collection slug, or its known campaign ID. An audience list identifies groups of people and cannot establish whether a campaign exists. If several campaigns match, ask which one. If the lookup says “not found or not accessible,” say you could not find it in the accessible collection. A stored unscheduled draft has status DRAFT and an empty schedule. Give its ID and the returned standalone preview URL. A results link opens analytics.

For a new dashboard draft, look up the named audience in the signed-in collection. A saved audience's size can differ from the number eligible to receive a send. Preserve the audience, subject and body through confirmation. Leave the send time empty.

If the connection offers `create_email_campaign`, put the returned audience ID in `audience_ids`. Supply the subject separately. For plain guest copy, use one paragraph per block, shaped like this:

```json
{"type":"doc","content":[{"type":"paragraph","content":[{"type":"text","text":"We would love to welcome you back."}]}]}
```

If body validation fails, correct the content and keep the verified collection and audience IDs. A body error says nothing about audience access.

A preview is a separate step. When the operator asked to save, follow the tool's confirmation instructions for those exact inputs. A preview ID identifies proposed copy. Only a successful write or scoped readback can identify a stored draft.

Report each saved audience with its persisted draft ID and the exact review link returned for that ID. Verify draft status and an empty schedule. If a write returns an incomplete receipt, use a scoped readback when available. Otherwise say which draft you could not verify. Retrying an uncertain write can create duplicates. Report partial success per audience.

Sending and scheduling require separate authorization. A delivery blocker can still allow an unscheduled draft.
