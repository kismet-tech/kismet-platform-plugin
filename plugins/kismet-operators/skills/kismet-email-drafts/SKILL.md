---
name: kismet-email-drafts
description: Save an unscheduled guest email, retrieve a named campaign and its review link, or write copy in chat. Use execute for campaign records. Only report a saved draft after the action returns its ID and standalone review URL.
---

# Guest email drafts

**Find a draft.** Run the read action even if the operator only asks whether the draft exists. In the compact connector, call `search` with `operation: get_campaign_stats` to see the schema. Call `execute` with that operation and an input containing `collection_slug` and `campaign_name` from the request. If the operator gives the draft ID, pass `campaign_id` instead. Searching the tool catalog or listing audiences checks zero campaigns.

Report the ID and exact `campaign.previewUrl` when the returned campaign is a DRAFT and `scheduledAt` is null. If there are multiple matches, ask which campaign. If no accessible campaign matches, say so. A results URL opens analytics.

**Save an unscheduled draft.** Inspect the `create_email_campaign` operation, then execute it. Use `collection_slug`, campaign `name`, `subject`, exact saved `audience_name` and guest-facing `body_text` if the schema offers them. For a connection using rich content, look up the audience ID and supply the body as a document containing paragraph blocks with text nodes.

An explicit request to save authorizes the unscheduled write. After the preview, execute `nextCallIfSaveRequested` when supplied, or repeat the verified inputs with `confirm: true`. A note promising to call the tool leaves the dashboard untouched. Use the returned ID and exact standalone review URL for each saved draft. If either is missing, run the scoped campaign lookup before retrying. Another create may duplicate the draft. Sending and scheduling require separate instructions.

**Write copy only.** Put the subject and guest-facing body in chat. Leave the dashboard untouched. Use the facts supplied, keep shared copy consistent and apply any incentive only to the designated audience.
