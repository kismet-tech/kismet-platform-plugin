# Smart Cards TEST connector review

This is an offline contract. The plugin's local sample and the official hosted connector are separate. No URLs for an issuer or protected resource have been approved. No clients, grants or deployments are created here.

## Proposed public clients

| Client ID | Host | Only callback |
|---|---|---|
| kismet-smart-cards-claude-test | Claude web, pre-registered client | https://claude.ai/api/mcp/auth_callback |
| kismet-smart-cards-coding-test | Dedicated coding companion | http://127.0.0.1:4211/oauth/callback |

Use authorization code and S256 with fresh state and verifier for each transaction, no client secrets and scope `smart-cards:test` only. Bind the coding listener before opening the browser. Stop if the port is occupied. Never paste a callback, grant or token into chat. Each client needs separate human approval and revocation.

The coding companion owns this loopback port. Native Codex and ChatGPT are outside this pair. Any later native trial needs its own approved client, actual saved redirect and separate test run. OpenAI callbacks can be client-specific depending on issuer identification support. See [Claude custom connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp), [OpenAI plugin authentication](https://developers.openai.com/plugins/build/auth) and [Codex MCP OAuth](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).

## Wiring

1. Deployment and Identity independently approve the exact HTTPS resource ending in /user-mcp and a dedicated HTTPS issuer on a different origin, including authorization and token endpoints. Never derive approved pins from host headers, incoming requests or discovery. Supply the same full resource and sole scope at authorization and token exchange. Challenge unauthenticated callers with 401 and protected-resource metadata for this exact path.
2. Identity handles Kismet sign-in and the proposed, disabled consent UI. A one-use browser challenge is separate from the two OAuth redirects. The UI cannot grant shared Operators access or select a customer by slug. An account session authenticates a person. A separate signed approval must match their predesignated subject, client, redirect, resource, sandbox, scope and live grant.
3. Use verifyRegistration with approved pins plus sanitized discovery and server-side registration records. The test fixture shows the expected shape. Never store raw tokens or copy OAuth return URLs into test evidence. This validator compares metadata only. It cannot authenticate the input source.
4. Pass the returned policy to the signed human assertion verifier in the service. Its verify and accept ports for createRouteCheck must validate the server evidence on every call, atomically consume one-use approval, reject stale assertions and resolve current access for the exact sandbox. Deny replays across restarts. Pass only the verified service context to registerAppTools. Do not forward the manager bearer to the publisher. Use a separate workload identity for private ingress.
5. Keep the established service check for current installation, role, release, grant and collection. The public named profile is the seven reviewed Smart Cards operations. The generic dispatcher, saved agent links, provider credentials and broader registry are excluded.

## Verified context boundary

The browser consent transaction uses milliseconds. The hook must independently verify the signed human assertion and return the earlier of assertion and active grant expiry in epoch seconds. The route gate allows at most 60 seconds remaining. Never use the browser transaction expiry for access. The resolver checks the active grant and places the authorized actor in the request-local context. Application handlers must use that actor and fail closed on missing context.

## Acceptance

From the parent TEST folder with its dependencies available, run `node --test hosted/*.test.mjs`. The registration and policy suites use synthetic evidence. The paired SDK test opens two in-memory clients, verifies zero names before authorization, four before installation and seven after, then proves independent revocation and removal. It exercises no real browser, host or OAuth service.

For hosted proof, capture redacted results from two actual clients. Verify each approval, pending request ownership, separate admin installation, pinned skill readback, before and after order and unchanged draft and published state. Revoke chat while retaining coding access, including a denial for a previously issued assertion. Remove the installation, refresh discovery and deny every cached task and skill. Verify a fresh installation cannot use a stale receipt. Do not mark that run complete from an SDK fixture.
