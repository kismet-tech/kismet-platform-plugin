# Small-model performance Glimpses, December 1, 2026

Ten questions, two fresh conversations per question per model. The score below requires retrieving the correct report, reporting selected facts, and avoiding known misleading claims. Additional mistakes surfaced on reading the full answers. These are development results from a synthetic report picker. They do not measure discovery through a live Claude or ChatGPT installation.

| Operator task | Trials per model | Qwen3 4B Instruct | GPT-OSS 20B |
| --- | ---: | ---: | ---: |
| Email click coverage, intent stages and an expired campaign | 6 | 4 | 4 |
| Meta click and view purchases, receipts, return and account totals | 4 | 0 | 2 |
| Traffic change with a missing comparison or measured flat revenue | 4 | 4 | 4 |
| AI shopping with some dated prices, no appearances, or no prices | 6 | 4 | 6 |
| **Automated checks passed** | **20** | **12** | **16** |

## What the answers got wrong

- Qwen used the correct 20/80 = 25% calculation twice but labeled it the percentage of properties with a price. A property can appear repeatedly. Both models distinguished zero appearances (undefined rate) from 35 appearances with no dated prices (0%).
- Qwen failed to retrieve a usable account-wide Meta result in both 14-campaign trials. In another trial it reported that no receipts were linked when the receipt count was unavailable. GPT-OSS correctly returned 14 click purchases, 28 view purchases and 7x click return in both 14-campaign trials. It dated both of the other Meta answers November 2023 despite the November 2026 source.
- Both models quoted campaign reach as guests or sessions where the measurement was distinct clicked recipient links. A forwarded link can represent another browser. In an early fixture GPT-OSS told the owner two checkout visits were two bookings. Replaying with the backend's full basis text removed that claim on the final intent trials, but the unit errors persisted.
- The automated screen missed errors. In one passing traffic answer GPT-OSS said current revenue was unavailable, although the report contained $800 and only the prior comparison was missing. It also labeled a stage as sessions in its second intent answer. Qwen described the positive and negative traffic changes correctly but added unsupported explanations in some answers. Use the answer and trace in review.

## Evidence and boundaries

The runner used LM Studio on loopback, temperature 0.2 and a 1,600-token completion budget. Each conversation could request a synthetic collection's report or open an installed skill. It had no code, memory, production tools or grader. Final fixtures came from the platform card builders at `22f0ec5f786478d125b07ff40a3915e79c0655d9`. The campaign fixture includes the production journey basis. The replay uses all four reports as choices and performs no live provider actions.

After the initial run, we replaced the abbreviated journey basis with its production text and clarified the Meta click-return unit. We reran both models twice on all five affected questions. For the other five, the saved tool traces replay exactly against the final fixtures. Selected source, year, units and receipt checks were tightened on observed failures. These results do not establish generalization to unseen questions. Preserve the original answers. To replay grading against the final checkout, run `python3 evals/operators/review/glimpses.py FULL.jsonl AFFECTED_RERUN.jsonl`.

The companion draft introduces dated-price coverage via one collection-scoped SQL aggregate. It preserves an unknown rate on an empty denominator. The SQL in the installed skill is checked against Sonny's query during fixture generation. It also fixes provider totals previously summed after limiting the display to twelve campaigns. No guest-level booking outcome is inferred from quote tokens, click counts or checkout events. [Platform implementation](https://github.com/kismet-tech/kismet.travel/pull/5270)
