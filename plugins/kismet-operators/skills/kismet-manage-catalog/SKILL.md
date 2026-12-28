---
name: kismet-manage-catalog
description: Manage Kismet collections, Lines, properties, FAQs, SEO and publishing. Use for landing pages, nearby places, maps, things to do, seasonal promotions, story tiles, catalog audits, property discovery, collection identity and branding (name, logo, colors, public contact, HQ address), or publishing and unpublishing Lines through the authenticated User MCP. Also use for stored attributes (metafields), to record or read a fact kept on each home, a Line or the collection (for example ski-in, hot tub, view). For metafields a home is owner_type product, with its slug as owner_id; define before set.
---

# Kismet Catalog Management

Use **Catalog → Lines** in directions. A Line is the same catalog selection older prompts call a Group or property group. Use `list_groups` and `get_group` to look it up. Keep Group IDs, `group_slug`, tool names and enum values unchanged. Ad groups are separate.

Use the Kismet User MCP as the source of truth. Read [references/workflow.md](references/workflow.md) before a catalog write.
Follow the shared precedence, handoff, and approval rules in [../../references/routing-architecture.md](../../references/routing-architecture.md).

**Calling an operation.** If your connector lists an operation such as `create_group` directly, call it by that name. With the compact connector, pass the same plain operation ID to `search` (`{"operation": "create_group"}`) to get its schema, then to `execute`. `search` finds operations, not account data: an empty search result says nothing about the catalog. A tool call performs the step. Describing it in the answer leaves it undone, and a page URL, member list or stored value exists only when a call returned it.

## Workflow

For a Line landing page, nearby guide or promotion, follow [the landing page recipe](references/line-landing-page.md) first. Check the installed operations. A candidate search cannot tell you what is already saved. A guide save on an already published Line can change what guests see.

1. Call `list_my_collections` to establish the user's accessible scope and role.
2. Use `describe_schema` when object relationships are unclear; use `get_guide` with `managing-your-catalog` for detailed platform guidance.
3. Inspect current state with `list_groups`, `get_group`, `list_properties`, and `get_property`.
4. Use `search_properties` to rank candidates before proposing Line membership.
5. Explain the proposed change, including collection, Line, affected properties, publication state, and SEO/content implications.
6. Call the relevant write tool without `confirm` and present its preview.
7. Call again with `confirm: true` only after the user explicitly approves that preview.
8. Report the result and return `manageUrl` when available.

## Stored attributes (metafields)

When the operator wants a fact kept on each home, on a group or on the collection, store it as a metafield. Do not write it into description text. Owners are `product` (a home; `owner_id` is its slug), `group` and `collection`.

- **Read.** Call `get_metafields` for the specific home or group and answer from the returned value. A missing value is "not recorded", not "no".
- **Add a new attribute.** Call `define_metafield` without `confirm`: your own namespace (`custom`), a lowercase snake_case key, a type by Shopify's name (`boolean` for yes or no, `single_line_text_field` with `validations.choices` for a choice list). Keep `storefront_public` off unless the operator wants guest-facing sites to read it.
- **Set values.** `set_metafields` works only after the definition exists. Preview it per home, then confirm with the returned `compare_digests`.
- For a preview-only request, show the definition preview and list the values you would set on each home. Create nothing until the operator approves.

## Collection branding

The collection's own identity — name, description, website, logo, square logo, brand colors, public contact, managing entity, HQ address — is edited with `update_collection` (same preview-then-confirm rule as above). `create_collection` is create-only: it returns an existing collection unchanged and never overwrites its fields, so it is never the tool for a branding change.

Pass only the fields that change; an empty string clears one; `address` replaces the stored HQ address wholesale. The slug and the collection's canonical `url` are not editable — route those to Kismet.

Never substitute raw URLs for FAQ entity links. Never publish as a side effect of an unrelated edit.
