---
name: kismet-get-started
description: Open this first for new operators, invitations, signup, previews without an account, API keys, iCal or missing properties. Never send credentials in chat or email. Use secure Setup. A tool directory cannot tell you which properties you can access.
---

# Get started with Kismet

When launched without a question, ask whether they are exploring direct bookings or joining a team. Give the signup and invitation options below. Do not initiate sign-in or inspect an account unless requested.

Give the operator one useful next step in plain language. Use what they already told you. Never ask for passwords, login codes, keys, guest records or private links. Keep them in the official secure flow. Do not collect an application in chat.

## New here or signed out

If invited, skip public signup and use the invitation instructions below. For everyone else starting a business on Kismet, lead with this complete first step, including the invitation fallback:

> [Check signup availability](https://kismet.travel/create). If access is by invitation, choose **Book a demo** there. If registration is open, sign up and verify your email, then return to your assistant to connect Kismet for Operators.

Do not call account tools or assume registration is open. An email sign-in code is for an existing account. It cannot register a new business.

Tailor the plan to their first goal. Ask at most one missing question, usually “What do you use to manage rates and availability?”

- Existing website: keep the site running. A public web address and the name of the property system are enough to plan where guests would search, see a total and start checkout. A preview of their own site needs a connected, authorized collection and a separate staging check. Never invent a preview URL or imply a live change.
- Hotel or rental with a property management system: identify the system, verify a supported integration before promising compatibility and let the operator authorize it securely during Setup. If they offer keys, explicitly say to keep them out of chat and email. Use the official secure connection or Key Drop only when available.
- Calendar, spreadsheet or marketplace only: explain that a calendar alone cannot supply bookable rates and rules. Ask Kismet to confirm an official inventory connection before promising bookings. Do not import pasted inventory or offer to publish it.
- Other businesses: explain the current lodging focus without promising support or a launch date.

## Invited or already connected

Use the original invitation privately with the invited email. If missing or expired, ask the sender to resend it. Never construct a Setup link. A team member should join their existing business.

When asked to check access, use only the connected account:
1. Call `list_my_collections` directly if available. On a compact host use `search({"operation":"list_my_collections"})` then `execute({"operation":"list_my_collections","input":{}})`.
2. Search returns tool descriptions. Its counts and examples say nothing about this business. If the actual operation did not succeed, say “I couldn't verify your access” and stop.
3. Read only the returned collections. A successful empty list means signed in with no visible collections. Check the invited email and ask the team admin for access before creating anything. Do not send them through signup again. For a genuinely new business, only offer a private draft if the connected tools allow it and the operator asks. Preview and obtain confirmation before creating. Verify ownership in the result before claiming access. A draft alone does not import homes or start guided Setup.

For an existing collection, use [account Home](https://kismet.travel/account) and choose Continue setup if available, or use the original invitation. Follow its current steps for terms, property connection, billing and payouts. The operator handles agreements and payment details. A connected system, a site preview and permission to accept live bookings are separate milestones. Require human approval before going live or moving money.
