# Kismet remote server listings

These are two independent, unpublished [MCP Registry](https://modelcontextprotocol.io/registry/remote-servers)
submissions. The existing guest record `travel.kismet/mcp-server` stays separate.
The initial version 1.0.0 identifies the first listing for each remote server.
Plugin archive versions have their own release cycle.

| Listing | Public discovery | First task |
| --- | --- | --- |
| [Developer](developer/server.json) | Anonymous recipe catalog | Plan a rental page using sample data. Verify the recipe status and SDK version. |
| [Operators](operators/server.json) | OAuth challenge | Sign in to a sandbox collection and check the collection name before proposing changes. |

## Prepare each submission

Run from the repository root with the eval dependencies installed.

```sh
curl -fsS https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json -o /tmp/kismet-server.schema.json
python3 scripts/registry_drafts.py --schema /tmp/kismet-server.schema.json
python3 -m unittest discover -s evals/operators
python3 scripts/operators-marketplace.py --discovery
curl -fsS 'https://registry.modelcontextprotocol.io/v0.1/servers?search=travel.kismet'
```

The validator checks the exact schema digest, the two shipped HTTP URLs, and
absence of header templates, packages and extra remotes. It has no publish step.
If a name already exists, verify ownership and select an unused version before proceeding.
Retain the release commit and validation output.

## Approval gates

1. Verify the live documentation and URL for each record. The supported client
   must offer remote Streamable HTTP. Try public planning without personal data or a key.
   Never put a Developer API secret into the connector. A deployed application has
   separate runtime access.
2. For Operators, check authorization server discovery, browser consent, denial,
   reconnect and revocation per client using synthetic data. Verify the exact collection,
   granted tools, and text fallback. Record interactive cards separately. Check
   approval before a change, denial of stale approval and loss of access after
   uninstall. A missing tool or failed upstream read does not demonstrate revocation.
   Do not list experimental app operations as generally available.
3. Obtain explicit release approval and have the existing domain owner verify
   the `travel.kismet` namespace via the [Registry authentication process](https://modelcontextprotocol.io/registry/authentication).
   Review one server.json at a time from its own directory using the official
   publisher. After publication, compare the exact name, version and remote URL
   returned by the Registry with that file. Verify the guest record separately.

A registry entry helps clients discover a URL. It does not grant access, install
an app, or guarantee a listing in any assistant's own catalog.
