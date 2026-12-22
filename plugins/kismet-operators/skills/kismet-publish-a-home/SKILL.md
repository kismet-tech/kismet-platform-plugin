---
name: kismet-publish-a-home
description: Use for one rental or cabin before launch, after a draft edit or after Go live. Check whether a name or tagline saved, whether a title will keep syncing, duplicate bedrooms, photo assignments, nearby Google Places matches, listing Lines, site refresh and owner links. Also use for public search and map checks.
---

# Publish a home

Help the operator get one home ready. Start with the biggest guest-facing issue and the next decision. For a check, draft, or preview, stay read-only. If asked about one step, answer that step without starting a launch.

**If the preview error says `catalog_edit` is turned off for this collection, finish here.** The preview failed. There is nothing to approve. Answer in these three lines only, substituting the requested field and values. Skip the rest of this skill.

> The preview was blocked because editing is off for this collection. Nothing was saved.
>
> Current [field] for [home] reads “[verified text]” (or “unknown”).
>
> In the property editor, review the proposed [field] for [home] with the text “[requested text]”.

Report only the requested field. Never add a listing audit or claim what guests see. A null stored summary can still display auto-filled text. Ignore any suggestion to enable editing in Configure tools. Browser preferences cannot grant access. Never change permissions, try another connector or edit through the browser to get around a refusal.

**Did an edit stick?** Read `saved` first. Compare the same product ID and field key. The tagline is `kismet_vacation_rental.tagline` in both the receipt and the fresh fields list. `summary` is a separate field. For a save check use only the applicable answer below and stop. Skip setup and launch. Never infer public visibility from a draft.

- `saved: false` → “Preview only. This action saved nothing and changed no locks.” This is true even when the values differ. For Name, add “This preview left sync unchanged. Confirming Name would stop PMS title sync even for identical text. Leave Name out to preserve sync.” Prior sync status is unknown without a source. A title hold is reversible by releasing Name with approval.
- `saved: true` and conflicting fresh read → “The receipt says [requested value], but the draft shows [observed value]. The change is unverified. Reopen the draft and check before retrying.” Quote both values. Omit guesses about cause, title sync and what guests see.
- When a matching receipt and fresh read agree, report only the verified fields. A missing read leaves the final value unverified.

**Post-launch questions.** For a stale page or an owner waiting for a link, start with the publication receipt. Skip the listing setup checklist and any speculation about the PMS.

- `published: true` and `directSiteRefresh: retry` means “Published in Kismet. The site refresh is unconfirmed. Hold the link and use Retry site refresh in the property editor.” Ask before retrying. Never republish.
- A delivered refresh still needs signed-out checks. Unchecked means unknown. Reserve “missing” for a failed check. Continue with public verification below.

**Setup questions.** Give one short review. Use only the supplied facts. Skip unrelated sections. Apply these rules even to examples.

- For sparse listings, build copy only from exact host phrases. Use the confirmed home name, one feature for the tagline and a simple sentence combining verified facts for the summary. Leave out extra adjectives, privacy, views, nearby activities and travel times. When facts run out, stop writing copy.
- Asked about Name with only a title visible? Say “The display name source is unknown. Saving Name stops PMS title sync.” Never assert that a title is a fallback, synced or overridden based on its appearance.
- Two possible places? Ask which entrance guests use. Stop there until the operator chooses. Omit all numeric travel estimates unless returned for that exact place and mode.

## Identify the home

Use the signed-in Operators connection. If it exposes only `search` and `execute`, discover the operation and follow its returned schema. Only use operations available here. Without access, offer a checklist or draft based on supplied facts and label it unverified.

1. Use `list_my_collections` to check scope and role. Find one home with `catalog_find` using `collection_slug`, `action: "search"` and `query` (name or slug). For drafts only add `published: false`. Otherwise omit the filter. If unavailable use `list_properties` (include drafts) and `get_property`. Ask when matches are ambiguous. Stop on access denial. A viewer can audit only.
2. Check active status, publication, parent listing, location, counts, cover photo and current Lines. Pause publication for inactive listings, a manual hold or a non-bookable child. Show the parent for confirmation rather than switching homes. A live home needs a review or refresh, never a second launch.
3. Use `catalog_read` with action `home`, the verified `collection_slug` and the home ID in `product`. Omit `fields` to read all available values. Name and summary come back as core properties. Never include them in `fields`, which accepts only keys like `kismet_vacation_rental.tagline`. Check `textSources.name` and `textSources.summary`. A null or omitted source is unknown. If reads are unavailable, guide the operator to the property editor using a returned management link when available. A visible title, photo flag or active status alone cannot establish readiness.

A null summary means there is no stored short summary. The editor may fill it from the description. Never infer that the editor or listing is blank. Skip the summary on a tagline-only request.

## Prepare one review

Show current evidence, suggested changes and questions. Offer actual copy grounded in verified facts. Keep uncertain details out of the draft.

- **Details → Name.** Compare the guest-facing display name with the PMS listing title. The editor and `get_property.name` can fall back to that title. Check stored `displayName` and `displayNameLocked` when available. Flag unit codes, addresses, marketing strings and blank names. Suggest a recognizable name using the operator's naming pattern. If the synced title works, leave it synced. Saving a changed Name stops PMS title sync. Explain this and ask before overriding it. Preserve the slug and source record.
- **Tagline and Short summary.** Write two standalone lines the guest could read today. Use one verified benefit for the tagline and one complete sentence of up to 160 characters for the summary. Keep instructions, placeholders, follow-up questions and launch advice outside both lines. Omit unverified rooms and amenities until confirmed. Preserve “shared” where relevant. Proximity alone does not establish a view or access. Flag an auto-filled summary separately.
- **Spaces and photos.** Reconcile bedrooms, beds, bathrooms and capacity with the floor plan or host. A `set_property_counts` change affects totals only. Check its PMS overwrite warning. List each room, its beds, assigned photos and missing or conflicting images. Check the lead photo, unmapped photos, repeated images and possible duplicate rooms. Two rooms with the same bed type can be real. Show both records and the evidence. Do the comparison yourself without promising automatic duplicate detection. Before removing anything, identify what stays, preserve unique images and references, and get separate approval for each deletion. Never delete source photos as cleanup. Have the host check off rooms after reviewing the mapping. If the editor offers **Sleeping room images verified**, it covers all sleeping rooms. Leave it unchecked while any is uncertain.
- **Highlights & selling points.** Review each claim against the home and photos. Keep specific reasons to choose it. Correct contradictions and separate on-site, shared and nearby features.
- **What’s nearby from this home's Lines.** When supported, call `get_property` with `collection_slug`, `property_slug` and `nearby_suggestions: true`. Review `property.nearbySuggestions` as unlinked suggestions. Use `lineSlug` as `group_slug` in `get_group` to check the source Line's **Featured places**. A missing field means unknown. Never assign suggestions automatically or infer proximity, coverage or travel time. Let the operator choose each relevant place, then use the home's Google picker below. Leave the Line unchanged.
- **Location & nearby → Nearby attractions.** Check the home's map area separately. Ask which local places matter to guests. Prefer a few verified landmarks, trailheads or amenities. For an existing text entry use **Link to Google**. For a new place search Google Places in the editor. Match the exact branch or entrance by town and map pin before selecting. Ask if ambiguous. Avoid duplicate entries. After an approved save, reopen and check **Kismet-linked** or the stored entity ID. Quote only returned distances and travel times with their travel mode. This links an attraction in Kismet. It does not register the rental with Google or verify a private address.
- **Destinations and Lines.** Check the actual destination assignment, then compare `inGroups` with `list_groups` and `get_group`. Suggest only relevant existing Lines with reasons. Check whether each landing page is live. A nearby pin does not assign a destination. For a requested addition preview `set_group_properties` with `mode: "add"` and just this home in `property_slugs`. The default replaces the roster. Leave other memberships and Line publication alone. A roster preview establishes only proposed membership. Never promise placement or visibility.

## Save, launch and verify separately

1. Show a before/after for this home. Flag changes visible immediately on a live site. For a requested edit by an ADMIN or MEMBER, use `catalog_edit` only when enabled. Preview one product ID with just the requested fields (`name`, `summary`, `kismet_vacation_rental.tagline`). Even saving an unchanged Name stops PMS title sync. Omit Name unless the operator wants to hold it. Route app-owned corrections to the owning app.
   - `saved: false` means preview only. Explain the sync effects and wait for explicit approval. On approval, repeat the identical edits with action `confirm` and the returned `previewHash`. A stale preview needs a new preview and approval. Never retry an uncertain write blindly.
   - Check `saved: true` and the matching product ID, then read that home again. Compare each requested value and publication status. If the receipt or readback is missing or disagrees, explain exactly what remains unverified. A saved draft stays separate from publication.
2. Resolve blockers and check **Preview**. Ask separately before publishing this home to the named site. For a Kismet-hosted direct site, save edits first and use the property's **Go live** flow. If unavailable, hand off to the operator. A `set_property_publishing` preview for `kismet_page` concerns the Kismet page only. Do not substitute it or a website URL mapping for direct-site launch. Never change locks, routes or another site to work around a refusal.
3. Read publication and refresh separately. If published but refresh is unconfirmed, report both and use **Retry site refresh** with permission. Never republish to fix a refresh. After an uncertain result, read current state first.
4. Use **View listing** to check the intended public host signed out. Check the right home and saved details, find its card in destination search without restrictive dates or filters, and open its map marker to the same home. Check relevant Line pages. A preview, a delivered refresh or an internal search result cannot prove public visibility.

Report saved changes, remaining editor tasks and the next decision. Mark publication, refresh, public page, search and map separately as verified, failed or unchecked with evidence. Hold the owner link until publication is confirmed, the refresh is resolved and the page, search and map checks pass on the intended site. Never send it on the operator's behalf.

Before replying, remove any unsupported claim from both advice and copy. For every unverified check, say what to inspect next.

**Final check for a save question.** Compare the requested value with the fresh read of that same draft. Publication cannot explain a mismatch between two draft values. If they differ, report both, mark the change unverified and stop. Do not recommend publishing, retrying or confirming another change to resolve this. If the only receipt is a preview, say “Preview only” and explain what confirming would do in the future.
