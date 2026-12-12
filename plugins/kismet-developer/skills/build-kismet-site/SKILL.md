---
name: build-kismet-site
description: Build or extend a branded site using the Kismet Developer API and SDK. Use for new starter sites, page-level integrations, API adapters, fixture-to-API migrations, or a request for website AI readiness, the Kismet Agent Storefront, or AI Storefront including Poppy.
---

# Build a Kismet site

Read [../../references/contract-boundaries.md](../../references/contract-boundaries.md).

“Install the Kismet AI Storefront” requests the full website AI readiness workflow, including eligible Poppy. Start with the [Agent Storefront install and acceptance guide](../../references/agent-storefront.md). It covers the human site, agent representations, branded connector and usage proof together. For a request limited to adding agent marks or a connector link, use `add-kismet-agent-discoverability`.

1. Call `describe_capabilities` to establish the shipped surface and, when a credential is presented, its environment and positive grants.
2. Call `list_recipes` and choose the smallest available recipe that covers the requested page or behavior.
3. Call `plan_integration` with the framework and explicit `fixtures` or `live` mode.
4. Call `get_operation` for every operation in the plan before writing the adapter.
5. Keep product primitives generic. Vertical names may be aliases, but do not leak a customer's branding into SDK or Fixture contracts.
6. Implement through one server-safe adapter boundary. Keep server credentials out of client bundles.
7. Put the collection's agent doors in with `add-kismet-agent-discoverability` (the marks, the footer row, llms.txt, robots.txt, the MCP server card, the Organization node), so an AI agent that reaches the site finds the way to book with this collection.
8. Call `validate_integration` with the relevant source and configuration text.
9. Run typecheck, tests, and `npx kismet check <url>` locally.

Where the contract is silent, stop and flag the missing contract.
