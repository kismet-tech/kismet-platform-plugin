# Review AI-written Meta descriptions

This operation requires the vacation rental type and connected Meta catalog. Use the scoped collection and UUIDs from [the catalog workflow](vacation-rentals.md). Check for an active Meta catalog and the advertised `meta_description` and `metaDescriptions` operations. If absent, offer draft copy only. Changing a home's full listing description will not set its ad override.

1. Use `catalog_read` with `action: "meta_description"`, `collection_slug` and the UUID in `product`. Inspect description, source, facts and issues. Look for occupancy, pet rules, actual views, seasonality and shared facilities. Pool heating never establishes indoor access. Correct disputed facts at source before generating.
2. Prefer writing in the operator’s own assistant. Use the returned facts to write a specific invitation of one to three sentences. Leave out anything unverified. When this assistant wrote the text for the operator, use `set` and `authorship: "partner_ai"`. Use `authorship: "operator"` only for the operator’s own words. Omit authorship if uncertain. Never reclassify previously generated Kismet text as partner-written. The service records this declaration separately from the verified account and linked connector. Never provide a connector ID or claim the label proves authorship.

Choose one operation per UUID. Offer `regenerate` only for an explicit request for Kismet AI on missing or machine-written copy. Use `set` with a description of 1 to 300 characters for a specific operator override. Use `release` only when the operator explicitly wants an override replaced with generated copy. Preserve other custom text. Regenerate and release call AI during preview. Start with a small batch.
3. Send only the description category, up to 40 distinct homes. The example assumes shared access, heating, outdoor location and capacity are all verified. Replace the sample text and UUID.

```json
{"collection_slug":"example","productType":"vacation_rental","action":"preview","metaDescriptions":[{"productId":"00000000-0000-4000-8000-000000000001","operation":"set","authorship":"partner_ai","description":"Start with a swim in the shared heated outdoor pool. This condo sleeps five."}]}
```

4. Show each home, current text and source, full proposed text, evidence, issues and effects. Independently check the claims, including implied walking distances, seasonal restrictions and access. If the model fails, the preview is blocked or a claim is doubtful, stop and resolve it. Never turn rejected generated text into a manual override to bypass checks.
5. Explain that saving may change Kismet link previews and the next automatic Meta sync. Saving submits no feed and grants no delivery rights. Ask for approval of the exact batch.
6. On approval repeat the same request with `action: "confirm"`, the returned `previewHash` and the entire returned `approvedCopy` array, unchanged and in order. Do not regenerate or retype the prose. If the 15-minute preview expires or anything changes, show a fresh preview and obtain new approval. Read back each saved value and source. Return the audit receipt ID and time. Report saved, unchanged and blocked homes separately. An edit receipt proves the save only. Check destination delivery separately.
