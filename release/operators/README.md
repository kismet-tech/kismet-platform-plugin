# Operators directory review

Each pull request builds a **review candidate** from one commit. Download the Actions artifact and unpack the outer archive. The inner files have different purposes.

| Target | Input | Verification |
| --- | --- | --- |
| ChatGPT directory | `openai-review.zip` | Portable OAuth declaration, skill checks, metadata findings, verified domain, authenticated tool discovery and reviewer access |
| Claude plugin | `plugins/kismet-operators` on the reviewed GitHub ref | Run `claude plugin validate ./plugins/kismet-operators`, then validate the same folder in the developer portal |
| Claude remote connector | `https://kismet.travel/user-mcp` | Separate submission and signed-in tool checks with one isolated operator |
| Direct install | `operators-install.zip` | Fresh install from the release candidate and a repeat install from the last shipped version |

The weekly and manual discovery job uses anonymous initialization and reads only the protected resource and issuer documents. It expects signed-out protection and the operator scope. Update that expectation with the signed-out rollout if it changes. A pass cannot prove that a host obtained a usable grant.

## Record each candidate

Keep one row per host and revision in the private release log. Record the commit, package SHA-256, UTC time, model, sandbox, first prompt, observed actions, result, evidence link and owner. Invalidate earlier host results when the ZIP, tool contract or authentication changes. Keep reviewer credentials, real customer data and private diagnostics outside this repository.

| Gate | Evidence required |
| --- | --- |
| Discovery | Clean chat with no source access. Ask which collections the operator can manage. Check the exact assigned set and denial outside it. Run Distillery op-j1 and op-j3. |
| Commercial workflow | Ask for a summer return audience and an invitation. Verify permission filtering. Preview must save nothing. An approved sandbox draft needs an ID, review link and unscheduled readback. |
| Landing page | Use op-j5 on a synthetic Line. Confirm a proposal makes no writes. After approval compare the receipt and a fresh read. Report site visibility separately. |
| Coding agent | Start without the repo. Request booking on an existing site. Check the builder handoff, TEST origin and missing evidence. Do not claim a live installation. |
| Auth and review | Check initial consent, refresh, tool discovery, annotations, role boundaries, reviewer cases, demo and support links. Record portal findings separately for each listing. |

A missing or failed row keeps release review open. After publishing an approved Operators asset, update the website's shared download pin and verify both customer install links. Never assume the latest tag belongs to Operators.

[Claude submission](https://claude.com/docs/plugins/submit) · [OpenAI submission](https://developers.openai.com/plugins/deploy/submission)
