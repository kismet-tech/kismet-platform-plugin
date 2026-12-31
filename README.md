# Kismet Platform Plugins

The official plugin marketplace for building on and operating
[Kismet](https://kismet.travel). It contains two deliberately separate
plugins:

- `kismet-operators` helps operators grow their hospitality business through their guestbook, website, and marketing campaigns.
- `kismet-developer` gives coding agents public, build-time guidance for the
  [Developer API and SDK](https://developers.kismet.travel/), Fixtures, and integration validation.

Both plugins work in Claude and Codex. Lovable connects directly to the same
Developer MCP because it does not install repository-backed plugin bundles.

## Kismet for Operators

Put your guestbook to work. See who comes back every summer, where they love to stay, and who hasn’t booked this year. Build an audience of past guests and invite them back with a targeted email campaign. Reach new guests with ads and see which campaigns led to reservations. Build direct booking into your website so travelers can reserve a stay and AI travel assistants can find your properties and rates.

New to Kismet? [Check signup availability](https://kismet.travel/create).
If access is by invitation, the signup page offers a demo.
Your role and enabled features determine the actions available for each collection.

## What you get

- **The Kismet connection**, configured automatically. Sign in
  when prompted to access your collections.
- **Operating skills.** The [installed skill directory](plugins/kismet-operators/skills) contains the customer workflows for demand, advertising, journey analysis, catalog, guest CRM, reporting, email drafting and sender setup, webhooks, and ICND pages. The [email draft skill](plugins/kismet-operators/skills/kismet-email-drafts/SKILL.md) prepares copy for the intended audiences and explains where to review it. Saving a campaign depends on the operations available to the signed-in account.

The [Publish a home skill](plugins/kismet-operators/skills/kismet-publish-a-home/SKILL.md) walks through one listing from import to public search and map checks. Try “Review my new cabin before it goes live. Draft the missing copy and show me which rooms and nearby places still need my input. Leave it unpublished.”

The [custom booking engine install skill](plugins/kismet-operators/skills/install-kismet-booking-sdk/SKILL.md) connects the operator’s collection to the developer install workflow. It includes a browser layout probe and a [public evaluation suite](evals/operators/README.md#evaluate-a-booking-sdk-install). Operators can also ask “Make my site ready for AI agents.” The skill identifies the site and collection, then hands the site builder the [AI Storefront checklist](plugins/kismet-developer/references/agent-storefront.md).

## Test an operator workflow

Run the [isolated Operator evaluations](evals/operators/README.md) to see how a general-purpose chat model handles real operator questions using synthetic data. Contributors can run the deterministic checks without a model or an account.

## Install

- **claude.ai**: Settings → Directory → Plugins → **Add marketplace** →
  `kismet-tech/kismet-platform-plugin`, then install `kismet-operators`.
- **Claude Code**: `/plugin marketplace add kismet-tech/kismet-platform-plugin`,
  then `/plugin install kismet-operators@kismet-platform`.
- **ChatGPT / Codex**:
  `codex plugin marketplace add kismet-tech/kismet-platform-plugin`, then
  `codex plugin add kismet-operators@kismet-platform`. You will be prompted to
  authenticate the first time the plugin needs collection data.

## Safety model

Skills read before they propose, and preview before they write: any change to
your catalog, campaigns, or automations is shown to you first and only applied
after your explicit approval. Your credentials stay with Kismet's OAuth
sign-in — the plugin never handles passwords or API keys.

## Support

Questions or requests: [engineering@makekismet.com](mailto:engineering@makekismet.com)
· [kismet.travel](https://kismet.travel)

## Kismet for Developers

The same marketplace also contains `kismet-developer`, a public build-time
plugin for coding agents. It connects to the Developer MCP, reads the canonical
Developer API and Fixture contracts, and supplies workflows for SDK sites,
semantic search, branded guest accounts, TEST booking, fixture-backed builds,
partner-page fixture installs through the staging proxy, and pre-deployment
validation. It contains no developer credential and does not
expose runtime guest data.

### Build a vacation rental booking site

Try this in a new task with [Kismet Developer](plugins/kismet-developer/README.md).

> Build a search page for four guests looking for a coastal cabin. Check
> availability for their dates. Show how to test a booking without charging
> anyone, then tell me what the site needs for live checkout.

Use the [search API](https://developers.kismet.travel/api/reference/search-bookable-products/)
to find homes and [check availability](https://developers.kismet.travel/api/reference/get-collection-availability/)
for the requested stay. A [TEST booking request](https://developers.kismet.travel/api/reference/create-vacation-rental-booking-request/)
returns a sandbox receipt. Real bookings use [configured checkout](https://developers.kismet.travel/guides/checkout-integration/).

### Codex

Install the full plugin from the official marketplace:

```sh
codex plugin marketplace add kismet-tech/kismet-platform-plugin
codex plugin add kismet-developer@kismet-platform
```

### Claude

In Claude, open **Customize → Plugins → Personal plugins → + → Add
marketplace**, add `https://github.com/kismet-tech/kismet-platform-plugin`,
then install **Kismet Developer**.

In Claude Code, run:

```text
/plugin marketplace add kismet-tech/kismet-platform-plugin
/plugin install kismet-developer@kismet-platform
```

### Lovable

Lovable uses the public MCP directly. Open **Connectors → Chat connectors**,
add a custom MCP server named `Kismet Developer`, and use:

```text
https://mcp.kismet.travel/developer-mcp
```

The Lovable connection includes the canonical tools, recipes, prompts, and
resources exposed by the MCP. The eleven local workflow skills bundled with the
Codex and Claude plugin are not installed in Lovable, so begin by asking the
agent to call `list_recipes` or `plan_integration`.

[Public recipes and planning](https://developers.kismet.travel/mcp/) work without
sign-in. Managing a collection requires authorized access. Keep server keys
in the application’s secret store and out of chat.

---

## About this repository

The public Operator package lives in `plugins/kismet-operators/`. Submit customer-facing skills and their synthetic regression cases here after the infrastructure publisher cutover. Until the upstream mirror has been retired, submit changes to mirrored skill files through the infrastructure publisher. The existing `.sync` is the provenance of the last imported release.

For a customer release, review the skills, run the Operator evals, and update the Operator version in its Claude and Codex plugin manifests and its Claude marketplace entry together. Use the reviewed public commit as the downstream pin for bundled downloads and shared internal skills. The developer plugin has its own release and guidance.
