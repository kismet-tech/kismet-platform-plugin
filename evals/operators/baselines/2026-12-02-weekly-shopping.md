# Weekly shopping and booking decisions, December 2, 2026

The six cases ask whether to change the rate with missing price evidence, investigate a lower-total alternative, repair an unbookable itinerary, inspect checkout receipts, test distribution at the existing rate, or change a channel landing experience. Each conversation used a fictional collection and cold local tool calls. Neither model had filesystem access, memory or live customer data.

| Entry and model | Trials | Correct report retrieved | Original fact and qualification screen | After contradiction regression |
| --- | ---: | ---: | ---: | ---: |
| Ordinary operator question, Qwen3 4B | 12 | 2 | 0 | 0 |
| Ordinary operator question, GPT-OSS 20B | 6 | 0 | 0 | 0 |
| Explicitly ask for the weekly report, Qwen3 4B | 6 | 6 | 3 | 3 |
| Revised report description, skill routing and explicit outcome summary, ordinary question, Qwen3 4B | 6 | 5 | 3 | 2 |

The same six development prompts informed these revisions. The named-report condition also had updated skill references. The counts describe each run and do not isolate a single change or estimate performance on unfamiliar questions. The final six answers used the native fixture verified against platform commit `f789f668b`. The picker simulates retrieval. An installed external operator assistant still has to discover the skill and execute the reads.

## What a screen pass can miss

- The revised model retrieved the price report and quoted ten collection bookings, including three at the first home and seven at another. It then said the booking outcome of the seven was unknown. The ten session-stays without a linked booking are a separate group. A scorer regression catches this contradiction and was replayed on the original answers.
- Naming the report got the 4B model to open it six times. In the checkout case it nevertheless described all 18 eligible session-stays as people who did not book. The denominator includes bookings. Verify a provider problem independently of missing receipts.
- In the thin-coverage case the model advised against a broad rate cut, but inferred all sessions were for one home. The summary supports no such inference. The scorer also requires the numeral zero even when an answer says no price was recorded. Its positive and negative scores both need reading in context.
- Use the deterministic card for the pilot. Fresh, independently selected questions should cover alternate homes with different policies, cross-currency prices, unknown booking outcomes and missing session identity. No campaigns, rates or audiences were activated.

## Reproduce

Run `python3 evals/operators/shopping_sql_test.py` with PostgreSQL available and `node evals/operators/commercial_cards.mjs /path/to/kismet.travel` with the companion platform dependencies. Then run `python3 evals/operators/commercial_eval.py --kind shopping_gap --model MODEL --repeat 1 --output /tmp/shopping-run.jsonl`. Add `--entry named` to explicitly request the report. Models used an 8192-token context, 1600-token response allowance and temperature 0.2.

The [booking-outcome follow-up](2026-12-02-browser-booking-outcomes.md) records the fresh browser and local prompts, including the zero-receipt failure.
