---
name: find-kismet-apps
description: Find a Kismet app for an operator's workflow or prepare a product request when the Store has no suitable solution.
---

Identify the collection and what the operator wants to accomplish. Check the tools already available in the current session. If an installed capability fits, use its normal authorization flow.

Call `apps` with the collection slug and a short search such as “reorder featured homes” or “preview storefront theme”. Leave the query out to browse. Explain which part of the workflow the listing covers and whether the release is TEST or LIVE. Open the collection’s Apps directory to review dependencies and current installation state. Publisher use cases describe potential uses. A Store listing, an app-local tool name, and a linked chat client each mean different things. Only offer to run actions the authenticated connector actually advertises.

If the directory is owner-only, explain how to ask Kismet for an installation review. If the directory is unavailable, report that lookup failed. Neither response establishes that the app does not exist.

If no suitable app turned up, offer to draft a request. State the workflow, inputs and desired outcome in the operator’s words. Omit guest identifiers, secrets and conversation transcripts. Call `apps` with action `request` and the draft as `query`. Show the exact text, destination and collection. Only after the operator agrees, send the same text with `confirm: true`. Report the returned issue reference. If intake is unavailable, give the operator the draft and support contact. Never claim delivery without a receipt.
