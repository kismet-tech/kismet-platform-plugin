# Set up and manage Universal Catalog in For Operators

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

## Carry approvals across destinations safely

Keep the exact wording, its declared author and the source facts together. If the operator’s assistant drafted it, say so. Attribute supplied text to the operator only when the operator wrote it. Record unknown authorship when uncertain. A verified submitter may be different from the author.

For each requested destination, check the connected tools for the specific field, target account, purpose and available permissions. An operator’s approval to save an edit does not authorize a second use. Show the final wording after destination formatting. Request approval for any changed copy or new destination. If the facts change, the authorization expires or the operator withdraws it, stop and review again.

Report the edit receipt separately from destination approval and delivery. Only report delivery with an acknowledgment from the destination. If the host has no such operation or evidence, state what is missing and leave that destination pending. Never substitute a Meta operation for a different channel.
