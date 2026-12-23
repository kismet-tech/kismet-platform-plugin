---
name: kismet-manage-catalog
description: Manage Kismet collections, Lines, properties, FAQs, SEO and publishing. Use for homepage merchandising, featured homes, storefront edit requests, landing pages, nearby places, maps, things to do, seasonal promotions, story tiles, catalog audits, property discovery, collection identity and branding (name, logo, colors, public contact, HQ address), or publishing and unpublishing Lines through the authenticated User MCP.
---

# Kismet Catalog Management

Use **Catalog → Lines** in directions. A Line is the same catalog selection older prompts call a Group or property group. Use `list_groups` and `get_group` to look it up. Keep Group IDs, `group_slug`, tool names and enum values unchanged. Ad groups are separate.

Use the Kismet User MCP as the source of truth. Read [references/workflow.md](references/workflow.md) before a catalog write.
Follow the shared precedence, handoff, and approval rules in [../../references/routing-architecture.md](../../references/routing-architecture.md).

## When someone asks to change the website

First identify the intended workspace, collection and page. A sandbox and a live business can use the same Operators installation with separate authorization. If the intended collection is missing or the connection shows the wrong workspace, stop and help the operator check the connection. Never substitute a similar collection or create one to work around missing access.

Separate the content from its placement. Inspect the current theme settings and placements when the connected tools expose them. On Vanilla, a featured home, a Line and a headline color can have different controls. Offer a change only when the current tool supports that exact field and target. A Line hero is different from the homepage hero. Never change brand colors or site-wide fixture CSS to recolor one headline. If a setting exists only in the editor, point to that control. If you cannot inspect it, say what is unverified.

For a new component, custom styling, responsive layout or booking behavior outside those controls, explain the limit in ordinary language. Recommend a coding agent such as Codex or Claude Code with the site source and Kismet Developer guidance. Offer a brief with the page, desired result, behavior to preserve and phone and desktop checks. Keep any supported changes separate and preview them for approval. Respect an Operators-only request without switching tools.

Example reply when the homepage already uses a verified Line and has no mobile layout setting:

> I can preview the dog-friendly homes for the featured Line. Changing the photo grid on phones needs theme code. I’d use a coding agent to build that layout and check it on phone and desktop. Would you like a brief for that part?

## Workflow

For a Line landing page, nearby guide or promotion, follow [the landing page recipe](references/line-landing-page.md) first. Check the installed operations. A candidate search cannot tell you what is already saved. A guide save on an already published Line can change what guests see.

1. Use `list_my_collections` when available. Otherwise verify the collection from the authorized workspace and a scoped read. Never infer a role from the site URL.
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
