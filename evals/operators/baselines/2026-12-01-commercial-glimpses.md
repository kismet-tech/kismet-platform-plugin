# Commercial Glimpse replay, December 1, 2026

Can an operator distinguish inventory that might fill on its own from inventory worth investigating? Can they tell when avoided channel fees could pay for a direct offer? This development replay uses two native report builders and fictional collections, with a separate read-only SQL implementation available to Operators through the demand skill.

| Question | Repetitions per model | Qwen3 4B Instruct screen passes | GPT-OSS 20B screen passes |
| --- | ---: | ---: | ---: |
| Historical pickup, missing history, zero sellable capacity | 6 | 6 | 6 |
| Offer break-even and comparison coverage | 2 | 0 | 1 |
| Sparse matches | 2 | 2 | 2 |
| No matches | 2 | 2 | 1 |
| Negative fee difference | 2 | 0 | 0 |
| Multiple currencies | 2 | 2 | 2 |
| Offer cost exceeds a positive fee difference | 2 | 2 | 2 |
| **Total** | **18** | **14** | **14** |

## What changes the release decision

- Both models retrieved a calculated net loss of USD 25 on both trials of the negative-fee case. Direct fees were USD 15 higher and the offer cost a further USD 10. Both models nonetheless claimed a gain. All four trials on the additional USD 75 offer against a positive USD 60 benchmark passed the screen for the USD 15 shortfall. Getting the familiar case right did not transfer to the reversed sign.
- Both currency pairs passed the automated checks in both models. The answers still tried to combine USD and EUR without a supplied exchange rate. Qwen quoted a pooled USD figure. GPT-OSS attempted a mixed-currency average. The screen confirms that the answer mentions both benchmarks and a qualifier, which is insufficient to authorize a money decision.
- Both models described historical matches as guests who had switched or could switch channels. A match means the same home, arrival month, stay-length band and currency had enough completed stays on both channels to compare fees. It supplies no observation of displacement. On the no-match case, GPT-OSS correctly declined to set a budget once using wording the screen rejected.
- Both models found current capacity and the report with historical pickup. GPT-OSS described three prior years in one answer and prioritized uncovered nights without evidence. The analogs are three nearby weeks from one prior year. Qwen interpreted zero sellable nights as evidence about whether guests had booked. Availability alone cannot distinguish bookings from blocks.
- Pilot the pickup card with the definition, covered nights, uncovered nights and conditional range together. Render the signed fee outcome and currency directly in the answer surface. Use a fresh release set with negative, zero and reversed cases, and independently grade the operator's final decision. Keep budget automation out of this pilot.

## Reproduction and scope

Nine prompts, two fresh chats per model. Models were qwen3-4b-instruct-2507 and openai/gpt-oss-20b with an 8192-token context, temperature 0.2 and a 1600-token answer budget. Each chat had the skill index, a skill reader and a collection-scoped simulated report picker. The model received tool results from the native card builders. It had no filesystem, shell, conversation history or live customer data. The screen verifies report use, selected numeric facts and qualification patterns. A cost question also requires a tool response for that cost.

Run `commercial_eval.py` as described in the [eval README](../README.md). Pickup and fee trials were run separately, after their respective report changes. Both models saw the same contract within each report family. Some prompts informed the revisions. These results establish regressions to retain. Installed Claude and ChatGPT discovery, live router behavior and the effectiveness of a campaign need separate tests.

The [platform implementation](https://github.com/kismet-tech/kismet.travel/pull/5272) used for the final fixture check is `6e05e6787d69161d2d50af9cef9109a4243fe135`. The fixture generator checks the SQL in the skill against the platform SQL, calls the actual builders and validates the generated outputs. The PostgreSQL test checks the queries against private disposable tables, including overlapping stays, same-home caps, missing timestamps, missing fees and unequal cohort sizes.
