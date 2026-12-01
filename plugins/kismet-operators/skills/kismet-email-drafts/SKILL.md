---
name: kismet-email-drafts
description: Prepare reviewable email drafts for saved audiences, including offer and holdout groups. Use for campaign copy, audience counts, preview, and confirming what was saved.
---

# Prepare email drafts

1. Find the named audiences in the signed-in collection. Use their returned IDs and member counts. A saved audience's size can differ from the number eligible to receive a send.
2. Write the shared message once. Add the approved incentive only to its intended audience. Use a coupon, claim link, or booking URL only when the operator or an authorized tool supplies it.
3. Discover `create_email_draft`. Use the exact saved audience name or its returned ID, the subject, and the guest-facing body for one campaign. When asked to build a saved draft for review, call the operation once. It saves immediately. For copy-only review, show the text in chat. Retry an uncertain save with identical inputs.
4. Once the tool returns `DRAFT`, give the operator the audience name, draft ID, and clickable `reviewUrl`. With multiple audiences needing different messages, repeat for each and report each receipt separately.
5. If this installation cannot save a guest campaign, give the prepared copy and direct the operator to the collection’s Emails view, then **New campaign**, the intended audience, and **Save draft**. A CMS draft or a homeowner email design creates a different object.
6. Scheduling and sending need separate tools and authorization. Sender verification can block delivery while still allowing a draft.
