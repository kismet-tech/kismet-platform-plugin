# Review AI-written Meta descriptions

Use the scoped collection and UUIDs from [the catalog workflow](universal-catalog.md). Check for an active Meta catalog and the advertised `meta_description` and `metaDescriptions` operations. If absent, offer draft copy only. Changing a home's full listing description will not set its ad override.

1. Use `catalog_read` with `action: "meta_description"`, `collection_slug` and the UUID in `product`. Inspect description, source, facts and issues. Look for occupancy, pet rules, actual views, seasonality and shared facilities. Pool heating never establishes indoor access. Correct disputed facts at source before generating.
2. Choose one operation per UUID. Use `regenerate` for missing or machine-written copy. Use `set` with a description of 1 to 300 characters for a specific operator override. Use `release` only when the operator explicitly wants an override replaced with generated copy. Preserve other custom text. Regenerate and release call AI during preview. Start with a small batch.
3. Send only the description category, up to 40 distinct homes. An example preview follows.

```json
{"collection_slug":"example","productType":"vacation_rental","action":"preview","metaDescriptions":[{"productId":"00000000-0000-4000-8000-000000000001","operation":"regenerate"}]}
```

4. Show each home, current text and source, full proposed text, evidence, issues and effects. Independently check the claims, including implied walking distances, seasonal restrictions and access. If the model fails, the preview is blocked or a claim is doubtful, stop and resolve it. Never turn rejected generated text into a manual override to bypass checks.
5. Explain that saving may change Kismet link previews and the next automatic Meta sync. Saving submits no feed and grants no delivery rights. Ask for approval of the exact batch.
6. On approval repeat the same request with `action: "confirm"`, the returned `previewHash` and the entire returned `approvedCopy` array, unchanged and in order. Do not regenerate or retype the prose. If the 15-minute preview expires or anything changes, show a fresh preview and obtain new approval. Read back each saved value and source. Report saved, unchanged and blocked homes separately.
