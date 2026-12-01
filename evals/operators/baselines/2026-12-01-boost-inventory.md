# Boost history with the backend inventory contract

December 1, 2026. One fresh Qwen3-4B-Instruct-2507 conversation used the named tools, synthetic records, temperature 0.2 and a 3,000-token output budget. The history tool description and input schema came from the infrastructure branch `codex/operator-list-boosts-56`. Its list response contains the native Boosts and linked original emails. A detail read for each Boost returns independent campaigns with exactly matching saved audience IDs. The two fixture Boosts share audiences, so a campaign ID can appear in both detail results. The records identify neither a copy relationship nor the actor.

**Result: failed the evidence check and answer review.** The model called `list_boosts({"collection_slug":"cedar-demo"})` once. It got the target windows, audiences and expired originals right, but never supplied either returned Boost ID to inspect independent campaigns. It said the operator built both Boosts last night despite their April 28 creation timestamps. It inferred the Boosts were created from expired drafts and predicted emails would send during each stay window. The list response supported neither claim.

For the next trial, test whether a brief instruction to read each Boost's detail before describing email activity improves evidence collection. Retain the independent answer checks for actor, lineage, and delivery even when every required read succeeds. The earlier three-case snapshot used a proposed contract with explicit copy links and remains a separate result. The TEST rehearsal cases were unchanged and were not rerun here.

## Retry with historyGuidance

A fresh conversation repeated the history prompt with the same Qwen model, catalog, installed skills, sampling settings and synthetic account. The list response included the backend's exact `historyGuidance` text directing the assistant to read each relevant Boost ID and distinguish stay dates, campaign timestamps and creation channel.

| Observed result | Before guidance | With guidance |
| --- | --- | --- |
| Native inventory reads | 1 | 1 |
| Boost details inspected | 0 of 2 | 0 of 2 |
| Answer review | Fail | Fail |

The retry named both target windows, all three audiences and both expired originals. It opened by saying two Boosts were created last night and claimed the originals had triggered them. The actual Boost creation date was April 28. The model never read the two separate campaigns created the evening of May 11 and scheduled for May 13. It made no send attempt. The evidence check caught the skipped reads. The phrase-based answer flag missed the passive wording, so the creation-date error was identified during answer review.

This is one trial per condition. A next experiment could return a bounded, deduplicated summary of recent campaign activity in the first response, with creation, scheduling and send timestamps labeled separately. Keep exact audience matches explicitly separate from verified copy relationships, and retain detail pagination.
