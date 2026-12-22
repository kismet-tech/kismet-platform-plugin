---
name: kismet-manage-catalog
description: Manage Kismet collections, Lines, properties, FAQs, SEO and publishing. Use for landing pages, What’s nearby, Featured places, Google Maps place search, things to do, seasonal promotions, story tiles, missing story links, catalog audits, property discovery, collection identity and branding (name, logo, colors, public contact, HQ address), or publishing and unpublishing Lines through the authenticated User MCP.
---

# Kismet Catalog Management

Use **Catalog → Lines** in directions. A Line is the same catalog selection older prompts call a Group or property group. Use `list_groups` and `get_group` to look it up. Keep Group IDs, `group_slug`, tool names and enum values unchanged. Ad groups are separate.

Use the Kismet User MCP as the source of truth. Read [references/workflow.md](references/workflow.md) before a catalog write.
Follow the shared precedence, handoff, and approval rules in [../../references/routing-architecture.md](../../references/routing-architecture.md).

## Workflow

For a Line landing page, **What’s nearby** or a promotion, follow [the landing page recipe](references/line-landing-page.md) first. Use **Featured places** for the operator's selection. Check installed operations. Suggestions from homes or Google need review. Saving a place on a Line never assigns it to homes. A save on a published Line can affect guests immediately. Report saved content and visible public links separately. Use `get_group` for story link readback and the returned editor for rich text changes.

1. Call `list_my_collections` to establish the user's accessible scope and role.
2. Use `describe_schema` when object relationships are unclear; use `get_guide` with `managing-your-catalog` for detailed platform guidance.
3. Inspect current state with `list_groups`, `get_group`, `list_properties`, and `get_property`.
4. Use `search_properties` to rank candidates before proposing Line membership.
5. Explain the proposed change, including collection, Line, affected properties, publication state, and SEO/content implications.
6. Call the relevant write tool without `confirm` and present its preview.
7. Call again with `confirm: true` only after the user explicitly approves that preview.
8. Report the result and return `manageUrl` when available.

## Collection branding

The collection's own identity — name, description, website, logo, square logo, brand colors, public contact, managing entity, HQ address — is edited with `update_collection` (same preview-then-confirm rule as above). `create_collection` is create-only: it returns an existing collection unchanged and never overwrites its fields, so it is never the tool for a branding change.

Pass only the fields that change; an empty string clears one; `address` replaces the stored HQ address wholesale. The slug and the collection's canonical `url` are not editable — route those to Kismet.

Never substitute raw URLs for FAQ entity links. Never publish as a side effect of an unrelated edit.
