# Kismet Developer

Build hotel and vacation rental websites with the [Kismet TypeScript SDK](https://developers.kismet.travel/sdk/),
[REST API](https://developers.kismet.travel/api/) or [Fixtures for existing sites](https://developers.kismet.travel/fixtures/).

The plugin connects to the public, build-time Developer MCP. It can read canonical operation references, select and apply integration recipes, inspect Fixture coverage, explain stable API problems, and validate supplied source or configuration before promotion. It does not fetch guest or booking data at runtime and it never stores a Kismet credential.

## From search to checkout

Start with the [booking integration guide](https://developers.kismet.travel/guides/checkout-integration/).
Keep the property, dates and party size together when a guest moves from search
results to checkout. Use a TEST installation to rehearse a booking request.
A sandbox receipt cannot confirm a live reservation.

For a site serving guest assistants, [publish discovery links for your collection](https://developers.kismet.travel/sdk/agent-discoverability/).
Use the collection’s published endpoints for guests. The [Developer MCP](https://developers.kismet.travel/mcp/)
helps the coding agent build the site.

## Start here

1. Use `build-kismet-site` for a new SDK site or data-plane integration.
2. Use `use-kismet-fixtures` when live credentials or content are not ready.
3. Add bounded surfaces with the semantic-search, guest-account, or sandbox-booking skills.
4. Run `validate-kismet-integration` before deployment.
5. Use `kismet-staging-proxy-setup` to stand up a staging proxy for a partner's existing site before the first fixture install.
6. Use `kismet-install-fixture-on-partner-page` to mount a fixture into a partner page with worker rules and theme CSS, then publish.
7. Use `kismet-smoke-fixture-install` to check a fixture install in the browser and produce the pass or fail report before publishing.
8. Use `kismet-smoke-edge-tracking` to walk a guest journey on the staging host and prove every tracking write by session id before the edge worker reaches a production route.
9. Use `add-kismet-agent-discoverability` to put the collection's agent doors on an SDK site: the Muse, ChatGPT and Instinct marks, the footer row, llms.txt, robots.txt, the MCP server card and the Organization node, from one resolved entry.

The MCP recipe registry is canonical. Skills fetch recipes and operation references at use time so package guidance cannot silently drift from the shipped API.

## Install in Codex

```sh
codex plugin marketplace add kismet-tech/kismet-platform-plugin
codex plugin add kismet-developer@kismet-platform
```

Open a new task after installation and ask Codex to use Kismet Developer to
plan or validate an integration. Public documentation and planning require no
credential. Sign in with the required role to manage a collection.

## Install in Claude

In Claude, open **Customize → Plugins → Personal plugins → + → Add
marketplace**, add `https://github.com/kismet-tech/kismet-platform-plugin`,
then install **Kismet Developer**.

In Claude Code, run:

```text
/plugin marketplace add kismet-tech/kismet-platform-plugin
/plugin install kismet-developer@kismet-platform
```

Open a new conversation after installation so Claude loads the plugin skills
and the Kismet Developer MCP.

## Connect from Lovable

Lovable connects to the Developer MCP rather than installing the repository
plugin. Open **Connectors → Chat connectors**, add a custom MCP server named
`Kismet Developer`, and enter:

```text
https://mcp.kismet.travel/developer-mcp
```

The connection provides the canonical MCP tools, recipes, prompts, and
resources. It does not install the plugin's eleven local workflow skills, so ask
Lovable to call `list_recipes` or `plan_integration` before it starts changing
the application.
