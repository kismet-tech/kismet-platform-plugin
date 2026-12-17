---
name: kismet-app-permissions
description: Set up a rental app in TEST or LIVE, review app permissions, or diagnose missing starting rates when Smart Cards or a rental catalog shows homes without nightly prices. Use for an existing app connection or a new installation of a registered app.
---

# Set up an app or restore missing prices

Start with what the operator sees. A catalog can list every home and omit prices. One home may simply have no starting rate. A dated booking price requires a quote.

## Identify the app

1. Ask which collection, app and environment the operator means if any are unclear. TEST and LIVE have different installations and approval decisions. Sign in through the official Kismet for Operators connector.
2. Find `setup_app_permissions` and the current `developer-api-access` guide. On a compact connector use `search` with an operation ID for its schema and `execute` with that operation and input. If unavailable, report that limitation. A missing tool does not establish a missing grant.
3. Match the collection with `list_my_collections`. Use `list_developer_applications` to resolve the registered application ID and `get_developer_installation` for the exact installation in that environment. Never infer an ID from a display name, site, module slug or the other environment. If the match is ambiguous, ask. If denied, stop and identify the access needed. An authorized app manager needs ADMIN or DEVELOPER on the collection. A managed installation requires a global owner and a reviewed release.

## Preview the smallest change

Call `setup_app_permissions` with `collection_slug`, `application_id`, `environment` and `purpose`. Include `installation_id` for a repair. Set `allow_create: true` only when asked to install a new connection. Omit `confirm` and `preview_hash` on the first call.

- Choose `rental_catalog` for a private server app listing published homes. Choose `nightly_prices` if the list must include public starting rates. The list checks collection-wide `rates.read` for `pricing.nightlyFrom`. Access to a single home is insufficient. Never add private rates, booking or write access to fix missing prices.
- Choose `smart_cards` for the approved Smart Cards release. Stop on release drift, unsupported LIVE, missing consent or billing requirements. Never substitute a private installation, remove extra grants, change origins or rotate keys.
- For a diagnosis or preview, end here. If already granted, proceed directly to verification. Never infer permission to apply from a request to investigate.

## Ask once per exact change

Show the collection, app, environment, installation ID or proposed new installation, current permissions, additions, scopes and any new origins. Explain what access changes and what stays unchanged. For example, “The TEST app can list homes. May I let this installation read public rates across the collection so the list can show starting prices?”

Only after explicit approval repeat the exact reviewed arguments with the returned `preview_hash` and `confirm: true`. If the preview expired or changed, present a new one and wait for fresh consent. TEST approval never authorizes LIVE. Never accept a charge, publish or enable guest traffic through this workflow.

## Prove the result

Read back the installation and compare grants and origins. Retry the check without confirmation. Expect `already_granted`. For new private setup follow the supported credential handoff. If CLI setup is pending, give the authorized person the returned link or wait. Never ask for, print, copy or rotate a key.

Reopen the app's own authorized catalog in the same environment with the same filters and pages. Compare homes returned, homes with prices and homes still missing them. Use “Choose dates for pricing” for unpriced homes. If the app cannot refresh, report “Permissions verified. App pricing still needs a fresh check.” Never substitute an operator or staff read. If the saved grant check failed, report that separately and stop.
