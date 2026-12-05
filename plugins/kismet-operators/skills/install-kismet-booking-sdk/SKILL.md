---
name: install-kismet-booking-sdk
description: Install Kismet search, map results, property details and TEST booking into an operator's existing website or custom booking engine. Use for a public SDK handoff, staging-proxy install or independent install evaluation.
---

# Install Kismet into an existing booking engine

Start with the host preview URL, a results route, a property route, and the requested data mode. Record who controls the host source, whether an operator can access the collection, and whether the goal is a visual demo or a connected TEST booking. A mock can start with sample units and rates before a PMS import.

## Choose the install path

- **A developer can edit the host.** Use the public [Kismet Developer plugin](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/plugins/kismet-developer) alongside Operators. Ask the Developer MCP for `describe_capabilities`, `list_recipes`, `plan_integration` and `get_fixture_plan`. Use an available install method from each manifest. For a source install, resolve the specified SDK version in the host package manager, pin it and retain the lockfile. Read `get_operation` for each runtime call. Route server credentials through the host's server-side adapter. If the artifact or grant is unavailable to an ordinary developer, record the exact blocker.
- **The host is available through a staging proxy.** Use Operator OAuth to run `list_my_collections`, select the exact collection and read `get_fixture_status` when available. Follow the public [proxy setup](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/plugins/kismet-developer/skills/kismet-staging-proxy-setup) and [partner-page fixture install](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/plugins/kismet-developer/skills/kismet-install-fixture-on-partner-page). Match one host anchor per mount. Preview the complete rule set because a draft replaces the array. Collection CSS can affect published sites. Review its scope with the operator before confirming. Publishing rules is a separate action.
- **A harness has only the Operators chat tools.** Inspect collection access when relevant and return the developer handoff, including which steps still need a browser, host checkout or TEST grant. Claim installation only with a rendered preview and installed version.

## Wire the guest journey

1. Set `KISMET_DATA_MODE=fixtures` for the mock. Supply deterministic inventory behind the same adapter used by the SDK. Keep the host header, footer, sign-in affordance and existing property URLs. Replace the search form when maintaining two sets of controls would duplicate state. Carry unit, arrival, departure and guests through results, map, drawer, property details and review.
2. Read the host's computed accent, surface, text, type and corner radius. Scope them to the fixture and its overlay root. Fit the account action at intermediate widths. Measure the sticky header after fonts load. Run the [header fit and scroll check](references/header-fit.md).
3. Keep the map visible while desktop homes scroll. On mobile, open map filters from the compact action bar. Open a listing from both the map and the list, then pull, scroll, change dates and close. Verify the photo stays attached, the footer stays reachable above browser controls, and focus and scroll position return to the originating result. Check iPhone Safari with the keyboard and browser bars expanded and collapsed.
4. Preserve a partial date selection on dismissal. On departure selection refresh results and the quote. In the sample case, March 5–8, 2027 for two costs three nights at USD 999, or USD 2,997 before tax. The property and drawer should reach the same test review with the unit thumbnail, dates, guests and subtotal. Keep the disconnected-catalog message behind an actual submitted Ask query until ingestion is verified.
5. For a connected TEST install, follow [sandbox booking](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/plugins/kismet-developer/skills/add-kismet-sandbox-booking). Verify the server quote, idempotent request and returned `SBX-` confirmation. LIVE checkout uses Kismet's trusted Booking Drawer. A local review screen establishes only the mock path.
6. When agent storefronts or telemetry are requested, fetch the dated HTML and its advertised Markdown alternate. Compare the unit, dates, price and booking link. Confirm the Worker route on the staging host and observe a test event in the intended collection before reporting connected coverage. Preserve staging robots settings.

Report the preview and property URLs, resolved package or runtime version, data mode, browser evidence and any blocked capabilities. Use the public [Operators evaluation instructions](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/evals/operators#evaluate-a-booking-sdk-install) for an independent handoff.
