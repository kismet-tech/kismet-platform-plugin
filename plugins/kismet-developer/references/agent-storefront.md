# Install the Kismet AI Storefront

> Install the Kismet AI Storefront on <exact HTTPS origin> for <collection> in TEST. Include Poppy where eligible and show what works on the deployed site.

Start with the existing site. Identify the collection, exact serving origin, installation environment, published SDK or plugin version, and who handles each route and cache hit. Pick one public catalog property with dated rates and record its canonical URL. Preserve the guest design and booking controls.

## Plan before editing

1. Call `describe_capabilities` and `list_recipes` on the Developer MCP. If `ai-storefront` is available, call `get_recipe` with its `id`, then `plan_integration` with that `recipeId`, framework, and data mode. Otherwise use the available `agent-discoverability` recipe and complete the checks below individually. Read the [agent entry skill](../skills/add-kismet-agent-discoverability/SKILL.md) for the shared resolver, marks, briefs and relay.
2. Use `dataMode: "live"` for an API-backed plan, including a site on a **TEST** installation. Use `fixtures` for local fixtures. Keep the environment and its credentials separate from the plan's data mode. Use the site's protected server configuration.
3. Resolve one authority-provided entry for the exact host and collection. Reuse it for human links, machine discovery and routing. Where the authority returns only a central guest endpoint, show that working fallback and record branded MCP as pending. Leave an unknown or ineligible host unbound.

## Choose the adapter on the serving path

| Adapter | What to do and what to verify |
| --- | --- |
| Next.js | Reuse the site's catalog loader and SDK page, Markdown, schema and agent-entry helpers. Use a request-time handler for agent HTML and content negotiation. A static export needs its actual serving function or edge route wired. For a supported Next.js App Router release, verify the exact SDK pin on npm and its install documentation. Run `npx @kismet-tech/sdk@<verified-version> install poppy --dry-run`, inspect the planned change, then apply on the TEST checkout. Set `KISMET_COLLECTION`, the exact HTTPS `NEXT_PUBLIC_SITE_URL` without trailing slash and `KISMET_INSTALLATION_ENVIRONMENT=TEST`. A second run should leave the tree unchanged. Exit 2 means an existing custom route needs an ownership decision. This installer supplies TEST website discovery only. |
| Managed Cloudflare | Verify the enrolled hostname, deployed Worker, route patterns and active mode. Use the existing managed integration for supported injection, relays and capture before cache. Assign each route and capture to one owner. Probe both cached and uncached responses. CDN headers alone cannot establish that the managed Worker ran. |
| WordPress | Verify the active Kismet plugin version on the actual site. Use its supported public permalink rewrites and template hooks. Check precedence against the host and CDN. When caches bypass PHP, verify an existing supported edge capture path or report the receipt gap. Only claim capabilities observed on this WordPress installation. |

## Acceptance on the named origin

| Surface | Evidence to return |
| --- | --- |
| Discovery and Markdown | Fetch `/llms.txt` and `/robots.txt`. Follow the published property link to its property Markdown twin (for example, `<property>.md`) and its rates Markdown twin (`<property>/rates.md`). Check GET and HEAD status, content type, canonical property identity and dated rows with currency and price basis. Request the listing with `Accept: text/markdown` as a separate check. Keep TEST crawler restrictions and private pages intact. |
| Agent-readable HTML | Compare initial HTML for an ordinary browser, a search crawler and `ChatGPT-User`. Check the public property schema and Markdown alternate, and verify that the agent HTML itself includes dated rates for that property. Label indicative rates. Repeat in both cache orders and verify that the normal guest page and booking controls still work. |
| Human agent card | Open the human “For AI agents” card from the guest page. Check the collection name, visible marks, footer entry and brief or install buttons against the resolved entry. Follow each supported action to the right client or collection brief. Offer only actions the authority supplies. |
| Advertised guest MCP | Record the MCP URL printed in `/llms.txt`, the one on the human agent card, and the one in `/.well-known/mcp.json` reached from the HTML discovery pointer. All three must match the authority's **unmarked branded guest MCP URL** for the collection. Compare the published values before removing any query parameters. In each connector brief, the advertised MCP URL may carry that brief's approved attribution mark. Remove only that mark for comparison; the origin, path and collection scope must still match. |
| Callable guest MCP | Initialize the branded endpoint, list tools and make one public collection-scoped read. Record the URL and returned collection. Report branded reachability and advertised discovery separately: if the relay works but `/llms.txt` or the machine card still points to the central Kismet endpoint, record the working relay and flag each central pointer. A central fallback does not pass branded discovery. |
| Poppy | Check `/.well-known/poppy.json` for the exact origin and verify consistency with `/.well-known/oauth-protected-resource` where an issuer is authorized. Website-only TEST discovery may have no issuer and a 404 protected-resource document. Record that scope explicitly. For eligible LIVE supplier access, verify the supported protocol version, issuer, native supplier Session, scoped read and attested usage receipt. |
| Capture | Make a timestamped, identifiable agent fetch with the original User-Agent. Obtain one authorized, persisted receipt matching host, collection, path, time and the complete original User-Agent. Record the receipt reference, including which adapter captured it. If no authorized readback exists, mark capture unverified. An outbound event or HTTP 200 alone does not prove persistence. |

**Optional guest consent.** Enable only when the supplier opts in and the exact host supports it. Verify the top-level brand consent page, signed-in guest identity, registered callback and requested scope. Exercise approval, refusal, revocation and a supplier-scoped read in TEST before LIVE. Keep private consent traffic out of discovery and tracking. Public shopping can proceed independently.

Return one row per check with environment, origin, deployed version, result, evidence and next owner. Use **verified**, **failed**, **unverified** or **ineligible**. Keep a TEST report and a separate LIVE report for the verified production hostname. For source validation use `validate_integration` with the selected recipe; on the deployed TEST site run the pinned CLI’s `kismet check <url> --env staging --json` and attach the per-surface readbacks. Give each result only the scope its evidence supports.
