---
name: install-kismet-booking-sdk
description: Show an operator their own website with Kismet booking on a phone-friendly staging preview. Use for “show me my site”, previewing search and property pages, or handing an approved design to the agency for SDK installation, and checking sample prices, TEST receipts or live checkout. Also use for website AI readiness, making a site usable by personal agents, and the Kismet AI Storefront with Poppy. Even to plan, call list_my_collections, then get_fixture_status, then provision_staging_proxy without confirm; give only a link a call returned.
---

# Install Kismet into an existing booking engine

## First calls for "show me my site with Kismet booking"

Make these calls before answering, even when the operator says "just plan it". None of them changes anything.

1. `list_my_collections`: match the website to a collection.
2. `get_fixture_status` with that `collection_slug`. Its `staging.url` is the only preview link you may give, and only when `kv_entry_exists` is true.
3. If there is no staging entry, `provision_staging_proxy` with `collection_slug` and `origin_domain` (hostname only) and no `confirm`. It returns the plan and writes nothing. If it returns an error, that error is the answer: report the blocker.

Then follow "Show the operator their site" below.

## When an operator asks for the Kismet AI Storefront

Start with the exact website, the collection and the environment. For signed-in work, match the collection with `list_my_collections` when available. A signed-out operator can give a public URL and get a builder brief; leave collection access and installation unverified. A request to assess AI readiness can be answered with public readbacks where available. Keep changes to an operator's site and LIVE activation subject to their own approval.

Give an agency or site builder this request with the known values filled in:

> Install the Kismet AI Storefront on [exact HTTPS origin] for [collection] in TEST using [Next.js, managed Cloudflare or WordPress, if known]. Use the Developer MCP’s `ai-storefront` recipe. Return the deployed property, discovery URLs and original User-Agent receipt, with the result of each check.

If the public Developer MCP is available in this session, use `list_recipes`, `get_recipe` and `plan_integration` there. Select the actual framework and use API-backed `live` data mode for a TEST installation that reads the Developer API. Follow the [builder checklist](https://github.com/kismet-tech/kismet-platform-plugin/blob/main/plugins/kismet-developer/references/agent-storefront.md). If only Operators is installed, give the request and checklist to the builder; they can use the [Developer plugin](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/plugins/kismet-developer). If an older Developer endpoint only lists `agent-discoverability`, use that recipe and check the remaining surfaces individually.

Explain what a guest or their assistant can actually do. Verify the property and rates Markdown, dated agent HTML and schema, human install actions, and the same unmarked branded MCP URL in `/llms.txt`, the human card and `/.well-known/mcp.json`. A callable branded relay can still be missing from discovery. Report eligible Poppy website discovery, guest consent and LIVE supplier access separately. A plan or a working manifest is only evidence for that step.

## Show the operator their site

Start with the current public site URL. Keep the operator's header, navigation, photos and property URLs. Lead with one familiar home and a stay the operator can try. A redesign or a new storefront is an optional second demonstration.

Call the operations; do not describe them. If your connector lists `get_fixture_status` directly, call it by name. With the compact connector, pass the same plain operation ID to `search` (`{"operation": "get_fixture_status"}`) for its schema, then to `execute`. A staging link, plan or receipt exists only when a call returned it. Never construct one.

1. Use only the authenticated Operators connection. Match the website to an accessible collection with `list_my_collections`. Resolve an ambiguous match with the operator. Read `get_fixture_status` before provisioning. Its staging hostname can be derived even when no Worker entry exists. If an existing staging entry is confirmed, give the operator its clickable HTTPS link. When a browser is available, open it and try a listing first. Otherwise label it “registered staging link, browser check pending.” Zero fixture rules means no managed embeds are configured. The origin can already run the SDK. Only an observed guest page can establish which search and booking controls are present.
2. If the collection has no staging entry or the operator needs to repair one, discover `provision_staging_proxy` and read its schema. Pass the collection slug and the verified public origin hostname (no scheme or path). Omit `confirm` to get the plan. Review the DNS, Worker route, origin and warnings. A plan can contain a proposed URL before anything exists. For a mismatched existing route or origin, stop and report the conflict. For missing service configuration, explain the blocker and hand the error to the Kismet team. Stay on the operator connection.
3. If the plan requires creating objects, show the staging host, origin and intended changes and obtain approval for that plan. Repeat with `confirm: true` and that plan's `preview_receipt` only for the reviewed inputs, after the operator approves. A confirm without the receipt is refused; preview again. After a partial failure, re-read the plan. Verify the returned smoke URL and the final hostname after redirects. A proxy can serve the original website before any Kismet fixture is installed.
4. Inspect `get_fixture_status` and the rendered results and property routes. A complete draft replaces the previous rules. Preserve unrelated mounts and check for intervening edits. If you cannot retrieve the existing rules safely, hand off the mount work. Keep shared CSS, published rules, production routing and live checkout outside the preview.
5. Give the operator the verified link, a specific home or search to try, and the furthest step actually observed. Distinguish a reachable host, a rendered guest journey and a server-confirmed TEST booking. If browser verification is unavailable, label the returned link as unverified. Report telemetry only after a consent-appropriate TEST event reaches the selected collection. Keep preview traffic out of campaign audiences and business reporting.

## When they want to run it

Carry the approved origin, collection, route map, theme, fixture or SDK version, data mode and smoke results into the agency handoff. For the existing site, install the same guest journey on the current host. For a managed storefront, first confirm a supported Kismet Cloud runtime and terms for this account. The preview runs in Kismet infrastructure and requires no operator Cloudflare or Vercel signup. Production requires a separate approved host, LIVE grants, commercial terms, a verified checkout handoff and an agreed rollback. Use the collection's agreement for charges. Opening a preview authorizes no subscription, booking commission or paid hosting change.

## Choose the install path

- **A developer can edit the host.** Use the public [Kismet Developer plugin](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/plugins/kismet-developer) alongside Operators. Ask the Developer MCP for `describe_capabilities`, `list_recipes`, `plan_integration` and `get_fixture_plan`. Use an available install method from each manifest. For a source install, resolve the specified SDK version in the host package manager, pin it and retain the lockfile. Read `get_operation` for each runtime call. Route server credentials through the host's server-side adapter. If the artifact or grant is unavailable to an ordinary developer, record the exact blocker.
- **The host is available through a staging proxy.** Use Operator OAuth to run `list_my_collections`, select the exact collection and read `get_fixture_status` when available. Follow the public [proxy setup](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/plugins/kismet-developer/skills/kismet-staging-proxy-setup) and [partner-page fixture install](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/plugins/kismet-developer/skills/kismet-install-fixture-on-partner-page). Match one host anchor per mount. Preview the complete rule set because a draft replaces the array. Collection CSS can affect published sites. Review its scope with the operator before confirming. Publishing rules is a separate action.
- **A harness has only the Operators chat tools.** Inspect collection access when relevant and return the developer handoff, including which steps still need a browser, host checkout or TEST grant. Claim installation only with a rendered preview and installed version.

## Wire the guest journey

1. Set `KISMET_DATA_MODE=fixtures` for the mock. Supply deterministic inventory behind the same adapter used by the SDK. Keep the host header, footer, sign-in affordance and existing property URLs. Replace the search form when maintaining two sets of controls would duplicate state. Carry unit, arrival, departure and guests through results, map, drawer, property details and review.
2. Read the host's computed accent, surface, text, type and corner radius. Scope them to the fixture and its overlay root. Fit the account action at intermediate widths. Measure the sticky header after fonts load. Run the [header fit and scroll check](references/header-fit.md).
3. Keep the map visible while desktop homes scroll. On mobile, open map filters from the compact action bar. Open a listing from both the map and the list, then pull, scroll, change dates and close. Verify the photo stays attached, the footer stays reachable above browser controls, and focus and scroll position return to the originating result. Check iPhone Safari with the keyboard and browser bars expanded and collapsed.
4. Preserve a partial date selection on dismissal. On departure selection refresh results and the quote. Derive the lodging subtotal from the selected nights and their actual rates. Reconcile fees, currency and tax against the server quote before describing a total. The property and drawer should reach the same test review with the unit thumbnail, dates, guests and subtotal. Keep the disconnected-catalog message behind an actual submitted Ask query until ingestion is verified.
5. For a connected TEST install, follow [sandbox booking](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/plugins/kismet-developer/skills/add-kismet-sandbox-booking). Verify the server quote, idempotent request and returned `SBX-` confirmation. LIVE checkout uses Kismet's trusted Booking Drawer. A local review screen establishes only the mock path.
6. When agent storefronts or telemetry are requested, fetch the dated HTML and its advertised Markdown alternate. Compare the unit, dates, price and booking link. Confirm the Worker route on the staging host and observe a test event in the intended collection before reporting connected coverage. Preserve staging robots settings.

Report the preview and property URLs, resolved package or runtime version, data mode, browser evidence and any blocked capabilities. Use the public [Operators evaluation instructions](https://github.com/kismet-tech/kismet-platform-plugin/tree/main/evals/operators#evaluate-a-booking-sdk-install) for an independent handoff.
