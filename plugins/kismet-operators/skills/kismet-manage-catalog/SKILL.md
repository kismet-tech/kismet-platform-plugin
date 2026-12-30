---
name: kismet-manage-catalog
description: Set up and manage Universal Catalog in Kismet for Operators. Audit any bookable product, discover pack guidance, enrich listings with the manager’s AI, prepare channel drafts and preserve overrides. Manage Kismet collections, Lines, properties, FAQs, SEO and publishing. Use for landing pages, nearby places, maps, things to do, seasonal promotions, story tiles, catalog audits, property discovery, collection identity and branding (name, logo, colors, public contact, HQ address), or publishing and unpublishing Lines through the authenticated User MCP.
---

# Kismet Catalog Management

Start with the operator’s job and the product names they use. Use the Kismet User MCP for authorized inventory. Follow [shared routing and approvals](../../references/routing-architecture.md).

## Manage a bookable product

Read [Universal Catalog](references/universal-catalog.md) for inventory, product comparisons, new product types and field ownership. Discover the installed pack for each product before choosing fields. Use [partner enrichment](references/partner-enrichment.md) for private drafts, manager questions and recurring improvements. Use [destination review](references/destinations.md) for an exact channel preview or a withdrawal. Read [the write workflow](references/workflow.md) before changing anything.

Keep tenant and product boundaries when a selection mixes types. Explain what can be drafted, saved or distributed in the connected host. A missing capability leaves a private proposal. Never substitute another type’s operation.

## Lines and branding

Use **Catalog → Lines** in directions. A Line is the catalog selection older prompts call a Group or property group. Keep the underlying tool names, Group IDs, `group_slug` and enum values unchanged. Ad groups are separate.

For a Line landing page, nearby guide or promotion, follow [the landing page recipe](references/line-landing-page.md) first. Check the installed operations. A candidate search cannot tell you what is already saved. A guide save on an already published Line can change what guests see.

1. Call `list_my_collections` to establish the user's accessible scope and role.
2. Use `describe_schema` when object relationships are unclear; use `get_guide` with `managing-your-catalog` for detailed platform guidance.
3. Inspect current state with `list_groups`, `get_group`, `list_properties`, and `get_property`.
4. Use `search_properties` to rank candidates before proposing Line membership.
5. Explain the proposed change, including collection, Line, affected properties, publication state, and SEO/content implications.
6. For these Line and branding actions, call the relevant write tool without `confirm` and present its preview.
7. Call again with `confirm: true` only after the user explicitly approves that preview.
8. Report the result and return `manageUrl` when available.

## Collection branding

The collection's own identity — name, description, website, logo, square logo, brand colors, public contact, managing entity, HQ address — is edited with `update_collection` (same preview-then-confirm rule as above). `create_collection` is create-only: it returns an existing collection unchanged and never overwrites its fields, so it is never the tool for a branding change.

Pass only the fields that change; an empty string clears one; `address` replaces the stored HQ address wholesale. The slug and the collection's canonical `url` are not editable — route those to Kismet.

Never substitute raw URLs for FAQ entity links. Never publish as a side effect of an unrelated edit.
