---
name: kismet-manage-catalog
description: Audit a hospitality catalog, find homes with missing details, read stored facts and photos, correct content, review facts proposed by apps, or hand a field back to the PMS. Use for bulk catalog work, group pages, FAQs, publishing, stored attributes and collection branding. Show each proposed change before saving it.
---

# Manage a catalog

Work in the collection the operator selects from `list_my_collections`. Use the signed-in Operators connection. Discover the operations available on this connection. With the compact connector, use `search` to find an operation and `execute` with the returned schema to call it. A search result describes a capability. Read the catalog to answer a question about a home.

**Audit.** Use `catalog_find` to page through matching homes. Use `catalog_read` for the field reference and individual records. Compare descriptions with recorded amenities, beds, house rules, taglines and photo tags. Separate missing facts from explicitly false values. Put guest-impacting inconsistencies first and show the evidence for each. A mention of a shared or nearby hot tub deserves a different recommendation from a private hot tub at the home.

**Correct one home or fill gaps in bulk.** Check what the field accepts, who supplied the current value, and the batch limit in the operation schema. With `catalog_edit`, show the preview per home and field. Get approval for that preview, confirm it with the returned hash, and read back the saved values. If another edit makes the preview stale, show the new preview for fresh approval. For a manager-held Kismet text or direct Kismet field, explain that the correction stays until the manager changes or releases it. For custom data, check the field’s permissions for other writers.

**Review app suggestions.** With `catalog_review`, compare the proposal against the current fact and the operator’s evidence. Check the bedroom count against the layout, distinguish dogs from all pets, and verify a licence’s jurisdiction and validity. Preview approval, an edited approval, or rejection. Confirm only the reviewed choice and re-read the result. Open the guest view before claiming guests can see it.

**Check who owns the field.** Read the field reference for ownership and the home record for the last writer. A Kismet tagline still belongs to Kismet when an app supplied its current text. Name both facts and use the Kismet release workflow for that tagline. For a field owned by an app, find that app’s correction workflow. When the app offers that workflow, use the operation it actually exposes, follow its approval steps, and read its saved value back. The app developer decides what the operator can change. If the app offers no correction here, ask its developer to make the correction or provide a supported way to submit it. Developer approval alone cannot enable a generic catalog edit. Report a change only after the app confirms it.

**Hand a Kismet field back.** Preview which home, field and current value `catalog_edit` will release. Confirm after approval. A release preview shows what you are releasing. The next value is unknown until a completed PMS sync and readback.

**Manage photos and keep up with changes.** Use available media actions for the lead photo, order and membership. For scene tags, identify the current lead media ID for each home before previewing a batch. On a product or metafield change event, use the collection, product and changed fields in the receipt to re-read only the affected records. For delivery setup, use the webhook skill.

Use `get_guide` with topic `operator-catalog` for supported fields, limits and workflows. If the requested capability is unavailable, say which part you could verify. For earlier installs and group curation, see [the workflow reference](references/workflow.md). Price, availability, location, payments and bookings belong in their respective workflows. A content edit never changes them.
