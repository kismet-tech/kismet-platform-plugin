# Vacation rental operations

Use only for an identified vacation rental and the advertised operations below.

## Choose the description

Clarify whether the operator wants the full property listing or a separate Meta catalog description. Keep the edits and approvals separate. For the full listing, read the home and check the dictionary for the `description` field. For Meta, follow [Meta descriptions](meta-descriptions.md) and check the linked catalog. When the connector offers only search and execute, search by exact operation name for its schema before using execute.

If editing is disabled, return a private draft. A collection administrator can review `catalog_edit` under **MCP Endpoints → Platform → Configure tools → Other tools**. It covers more than descriptions. Never change this permission as part of editing copy.

## Start with the inventory

Use `list_my_collections` to resolve the operator, role and exact collection slug. If two match, ask which one. Check `get_guide` topic `operator-catalog`. For a single home also read `publish-a-home`. Use only actions in the connected tool schemas. If a collection has no imported homes, identify the missing inventory connection for the operator. Never manufacture a listing to populate a feed.

1. Use `list_groups` to resolve an existing Line by slug. A dynamic Line reflects its last calculated membership. For a new Line, follow [the group workflow](workflow.md) and keep publication a separate decision.
2. Use `catalog_find` with `action: "list"` and `collection_slug`. Add `group` to limit the roster. Follow `nextCursor` as `cursor` with the same filters until null. Restart a stale search. Count unique product UUIDs. Include unpublished inventory in an audit unless asked otherwise. Search hits identify candidates, never proof of an amenity.
3. Call `catalog_read` with `action: "fields"` and the same collection. Page through the dictionary using offset and limit. Check field types, allowed values, available operations and fieldOwner. For homes use `action: "home"`, product UUID and up to 25 named fields. Compare recordedSource with the field owner. Missing values are unknown. Zero bedrooms can be a studio.
4. Present a table of home, source, missing or conflicting facts and suggested owner action. Separate catalog completeness from distribution rights, price accuracy, availability and booking readiness.

## Correct the source first

If the dictionary permits a change, use `catalog_edit` with a preview. For example, after the operator verifies shared access, substitute the actual collection and UUID in this example.

```json
{"action":"preview","collection_slug":"example","productType":"vacation_rental","edits":[{"productId":"00000000-0000-4000-8000-000000000001","fields":[{"operation":"set","field":"kismet_vacation_rental.pool_access","value":"shared"}]}]}
```

Keep batches within 40 homes and 25 fields each. Use the value type and code from the dictionary. Use the owning app for app-controlled fields, and a separate metafields operation for collection fields. Releasing a held value can allow a future PMS refresh to change it. Never release a hold simply to get a clean audit.

Show the operator the exact changes and effects, obtain explicit approval, then send the identical request with `action: "confirm"` and its `previewHash`. On a stale preview, re-read, preview again and obtain fresh approval. Read back saved values. If writes are disabled, return the proposed edits for the property editor. Keep bookings, rates, locations, permissions and distribution separate. Review [channel copy](meta-descriptions.md) after factual changes.
