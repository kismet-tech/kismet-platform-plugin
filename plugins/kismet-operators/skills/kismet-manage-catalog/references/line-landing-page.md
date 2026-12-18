# Curate a Line landing page

Start by identifying the page and the decision. “Show me what we could do” ends at a proposal. Review, saving, publishing and promoting are separate choices. Never use a supplier site as a trial.

## Find the right page

1. Use `list_my_collections` and `list_groups` to resolve one collection and Line. Disambiguate duplicate labels. Keep `collection_slug`, `group_slug` and the returned Line ID together. A request for a new Line starts with a separate unpublished `create_group` preview and approval. Never create a duplicate to work around access.
2. On a compact connection, use `search` with the task, then with the exact operation to inspect its schema. Use `execute` with that operation and its input. On a named-tool connection inspect the installed definitions directly. If available, read `get_guide` with topic `managing-your-catalog`. A guide cannot grant a missing capability.
3. Read `get_group` with just the two slugs. Check `group.published`, `lineType`, `savedLocationGuide`, `guideEditable`, `guideRevision`, `featuredArticleSlugs` and `manageUrl`. Only an authorized ADMIN or MEMBER may write. Missing saved data means **unknown**. Explicit null means no guide. Use the returned editor link under Catalog → Lines. Use `landingPageUrl` for the actual published destination when available. A dashboard link or a relative `pageUrl` alone does not prove the public destination works.
4. To change page copy or SEO, preview just those fields via `update_group`. Keep membership, FAQs, serving URLs and publication out of that change. Follow the catalog workflow for each separately. An ICND site build uses the ICND skill for native page configuration.

## Choose the stops and layout

If the schema includes `location_query`, make a separate `get_group` call with the two slugs and one query such as `coffee` or `trails`. Omit catalog and pricing options. `group.locationGuide.candidates` comes from published member attractions. It is a suggestion list, capped at 24. Narrow the query if `total` exceeds that count. A missing result does not prove a place has closed.

Ask which public stops to feature. Keep unapproved candidates out of the page. Use each approved Google place ID once. Never use home pins, supplier notes, invented distances, hours or travel times. Use the operator's supported facts for each short story. Link only a confirmed published featured article by its existing slug. Never infer an article URL.

| Evidence | Suggested treatment |
| --- | --- |
| Existing saved layout | Keep it, including a promotion with a map, unless the operator chooses another. |
| New guide for a `DESTINATION` with curated places | Suggest `both` for tiles and a map. |
| Seasonal things to do on a promotion or `THEME` | Suggest `tiles` without a map. |
| Explicit `map` | Include an accessible ordered text list. |
| Eligible unclassified Line when a new guide is requested | Suggest `tiles`. Never classify from a title or slug or automatically select stops. |
| No guide or no approved public stops | Omit the guide, map, empty section and place schema. Preserve an existing guide. |

## Preview, then stop

For a new guide or an edit, verify `update_group` supports **all** of `location_guide`, `guide_revision` and `preview_hash`. Require an editable full read with a current revision. If unavailable, give the operator a clearly labeled unsaved proposal and the returned `manageUrl`. Never put a guide in the description, paste HTML, call an undocumented endpoint or clear an unread guide.

Use the complete desired guide. Preserve every unaffected story, link and stop in its original order. This illustrative input shows a new guide after the operator selected a public stop. Substitute verified values. Never use the example as a replacement for an existing guide.

```json
{
  "collection_slug": "<selected collection>",
  "group_slug": "<selected Line>",
  "guide_revision": "<group.guideRevision>",
  "location_guide": {
    "version": 1,
    "pack": "vacation_rental",
    "layout": "both",
    "title": "A morning in town",
    "stops": [
      {"googlePlaceId": "<approved ID>", "story": "<reviewed story>", "articleSlug": "<published featured slug>"}
    ]
  }
}
```

Omit optional `articleSlug` without a verified link. Use 1 to 12 unique stops, title up to 100 characters and stories up to 640 characters. Omit `confirm` and `preview_hash`. Show the exact target, current publication state, before and after, ordered stories, layout, additions, edits and removals. Highlight every lost link or stop. If already published, explain that a save may change the public page immediately. Ask for approval of this exact preview and stop.

## Verify the outcome

Only after explicit approval repeat that exact input with `confirm: true` and the returned `preview_hash`. On a conflict or changed evidence, reread and obtain a new approval. For an ambiguous result, read back before retrying. Say saved only after a successful receipt and a fresh `get_group` match on the same Line, layout, title, ordered stops, stories and linked articles. Never infer publication from a save.

When public verification is requested, check the actual landing page on desktop and mobile. Confirm human-readable ordered stories and crawlable article links without interacting with a map. Check keyboard access and a text alternative for map layouts. Confirm tiles alone render no map. Compare the public structured output with approved stops. Report anything you couldn't verify separately.
