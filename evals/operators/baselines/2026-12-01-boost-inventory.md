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

## Retry with the bounded campaign summary

One fresh Qwen 4B conversation used the same history prompt, model, settings, skills, and named tool catalog. The list fixture now includes the backend’s six fields for up to five distinct unattached campaigns matching a saved audience set on the page. In this trial both relevant campaigns fit, `hasMoreAudienceMatchedCampaigns` was false, and the Boost inventory had no further page. The evidence check accepts this complete summary. A separate deterministic test verifies that truncation still requires detail evidence.

| Result | Guidance only | Guidance plus campaign summary |
| --- | --- | --- |
| List / detail calls | 1 / 0 | 1 / 0 |
| Evidence for both independent campaigns | Missing | Present on the first call |
| May 13 email schedule reported | No | Yes |
| Correctly explained what was created last night | No | No |

The assistant identified the stay windows, audiences, expired originals, May 13 email schedule and absence of a send. Its opening still said “you created two scheduled Boosts.” The Boosts were created April 28; only the independent emails were created on the evening of May 11 in New York. The answer attributed UI creation to the emails, asserted that the expired drafts had been updated, and reported May 29 for the originals’ April 29 schedule. Neither the creator nor copy lineage of the independent emails is verified.

The automated evidence and phrase checks passed; the answer failed review. The new response put the required records in context in a single call. This trial does not establish reliable attribution. Preserve the earlier trials for comparison.
