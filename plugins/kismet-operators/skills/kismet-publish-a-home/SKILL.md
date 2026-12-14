---
name: kismet-publish-a-home
description: Open this skill before advising on one new or imported vacation rental, reviewing a cabin for launch, adding it to a group or sharing an owner link after Go live. Check for a PMS fallback before recommending a name override that stops title sync. Review copy, duplicate rooms, photo assignments, nearby Google Places matches and selling points. Verify site refresh, public search and map separately.
---

# Publish a home

Help the operator get one home ready. Start with the biggest guest-facing issue and the next decision. For a check, draft, or preview, stay read-only. If asked about one step, answer that step without starting a launch.

**Post-launch questions.** For a stale page or an owner waiting for a link, start with the publication receipt. Skip the listing setup checklist and any speculation about the PMS.

- `published: true` and `directSiteRefresh: retry` means “Published in Kismet. The site refresh is unconfirmed. Hold the link and use Retry site refresh in the property editor.” Ask before retrying. Never republish.
- A delivered refresh still needs signed-out checks. Unchecked means unknown. Reserve “missing” for a failed check. Continue with public verification below.

**Setup questions.** Give one short review. Use only the supplied facts. Skip unrelated sections. Apply these rules even to examples.

- For sparse listings, build copy only from exact host phrases. Use the confirmed home name, one feature for the tagline and a simple sentence combining verified facts for the summary. Leave out extra adjectives, privacy, views, nearby activities and travel times. When facts run out, stop writing copy.
- Asked about Name with only a title visible? Say “I can see the title, but I can’t tell if the display name is saved or synced. Changing Name stops PMS title sync.” Never infer an override from matching titles or an internal code.
- Two possible places? Ask which entrance guests use. Stop there until the operator chooses. Omit all numeric travel estimates unless returned for that exact place and mode.

## Identify the home

Use the signed-in Operators connection. If it exposes only `search` and `execute`, discover the operation and follow its returned schema. Only use operations available here. Without access, offer a checklist or draft based on supplied facts and label it unverified.

1. Use `list_my_collections` to check scope and role. Resolve one collection and one home with `list_properties` (include drafts) and `get_property`. Ask when matches are ambiguous. Stop on access denial. A viewer can audit only.
2. Check active status, publication, parent listing, location, counts, cover photo and current groups. Pause publication for inactive listings, a manual hold or a non-bookable child. Show the parent for confirmation rather than switching homes. A live home needs a review or refresh, never a second launch.
3. Use `catalog_read` for stored fields only if available. Otherwise use the property editor with authorized browser access or guide the operator there. Prefer a returned management link. Use editor labels as navigation instructions only. A field omitted from a response is **unknown**. A visible title, photo flag or active status alone cannot establish readiness.

## Prepare one review

Show current evidence, suggested changes and questions. Offer actual copy grounded in verified facts. Keep uncertain details out of the draft.

- **Details → Name.** Compare the guest-facing display name with the PMS listing title. The editor and `get_property.name` can fall back to that title. Check stored `displayName` and `displayNameLocked` when available. Flag unit codes, addresses, marketing strings and blank names. Suggest a recognizable name using the operator's naming pattern. If the synced title works, leave it synced. Saving a changed Name stops PMS title sync. Explain this and ask before overriding it. Preserve the slug and source record.
- **Tagline and Short summary.** Draft a distinctive one-line benefit and a short description of up to 160 characters. Describe the setting and a verified feature. A nearby feature does not establish a view or access. Flag an auto-filled summary separately from saved copy. Avoid repeating the title or assuming private access to shared amenities.
- **Spaces and photos.** Reconcile bedrooms, beds, bathrooms and capacity with the floor plan or host. A `set_property_counts` change affects totals only. Check its PMS overwrite warning. List each room, its beds, assigned photos and missing or conflicting images. Check the lead photo, unmapped photos, repeated images and possible duplicate rooms. Two rooms with the same bed type can be real. Show both records and the evidence. Do the comparison yourself without promising automatic duplicate detection. Before removing anything, identify what stays, preserve unique images and references, and get separate approval for each deletion. Never delete source photos as cleanup. Have the host check off rooms after reviewing the mapping. If the editor offers **Sleeping room images verified**, it covers all sleeping rooms. Leave it unchecked while any is uncertain.
- **Highlights & selling points.** Review each claim against the home and photos. Keep specific reasons to choose it. Correct contradictions and separate on-site, shared and nearby features.
- **Location & nearby → Nearby attractions.** Check the home's map area separately. Ask which local places matter to guests. Prefer a few verified landmarks, trailheads or amenities. For an existing text entry use **Link to Google**. For a new place search Google Places in the editor. Match the exact branch or entrance by town and map pin before selecting. Ask if ambiguous. Avoid duplicate entries. After an approved save, reopen and check **Kismet-linked** or the stored entity ID. Quote only returned distances and travel times with their travel mode. This links an attraction in Kismet. It does not register the rental with Google or verify a private address.
- **Destinations and groups.** Check the actual destination assignment, then compare `inGroups` with `list_groups` and `get_group`. Suggest only relevant existing groups with reasons. Check whether each landing page is live. A nearby pin does not assign a destination. For a requested addition preview `set_group_properties` with `mode: "add"` and just this home in `property_slugs`. The default replaces the roster. Leave other memberships and group publication alone. A roster preview establishes only proposed membership. Never promise placement or visibility.

## Save, launch and verify separately

1. Show a before/after for this home. Flag edits visible immediately on a live site. For supported writes by an ADMIN or MEMBER, preview without confirmation. Use `catalog_edit` only if offered for that field. Show the exact effect and wait for explicit approval. Confirm only that payload with the required preview token if any. Re-preview stale changes. Route app-owned corrections to the owning app. For editor steps, show the proposed edits before any change and require approval. Reopen to verify persistence. If a step is unavailable, give the section and next action. Never claim a save from a proposal.
2. Resolve blockers and check **Preview**. Ask separately before publishing this home to the named site. For a Kismet-hosted direct site, save edits first and use the property's **Go live** flow. If unavailable, hand off to the operator. A `set_property_publishing` preview for `kismet_page` concerns the Kismet page only. Do not substitute it or a website URL mapping for direct-site launch. Never change locks, routes or another site to work around a refusal.
3. Read publication and refresh separately. If published but refresh is unconfirmed, report both and use **Retry site refresh** with permission. Never republish to fix a refresh. After an uncertain result, read current state first.
4. Use **View listing** to check the intended public host signed out. Check the right home and saved details, find its card in destination search without restrictive dates or filters, and open its map marker to the same home. Check relevant group pages. A preview, a delivered refresh or an internal search result cannot prove public visibility.

Report saved changes, remaining editor tasks and the next decision. Mark publication, refresh, public page, search and map separately as verified, failed or unchecked with evidence. Hold the owner link until publication is confirmed, the refresh is resolved and the page, search and map checks pass on the intended site. Never send it on the operator's behalf.

Before replying, remove any unsupported claim from both advice and copy. For every unverified check, say what to inspect next.
