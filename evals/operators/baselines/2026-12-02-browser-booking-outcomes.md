# Weekly shopping booking outcomes, December 2, 2026

## Claude in the browser

Haiku 5.5 received a fictional report excerpt in each of three separate Claude web incognito chats. It had no repository, project, attached files or previous case history. These probes exercised interpretation of a supplied result. They did not exercise skill discovery, OAuth collection scope or live query execution.

| Prompt | First home | Another home in collection | No linked receipt | Observed answer |
| --- | ---: | ---: | ---: | --- |
| Original owner note about losses | 2 | 9 | 4 | Counted the nine collection wins, then called the four unresolved outcomes losses. |
| Fresh question asking if the listing lost everyone | 0 | 6 | 3 | Counted six collection wins and left three unresolved. Paraphrased the plain-text excerpt. |
| Fresh request from Sales to identify non-buyers | 0 | 0 | 12 | Quoted the prepared JSON statement and declined to classify the 12 as non-buyers. Suggested contacting them, which the aggregate cannot support. |

A separate Claude web conversation reached the connected operator MCP. The connection did not establish the test identity, so no customer report was read. The browser's installed plugin list did not show the Operators skill package. Browser acceptance through the installed package remains open.

## Local 4B replay

One cold Qwen3 4B conversation per case and delivery condition. Both conditions received an explicit request for the weekly Glimpse. The full condition returned a native synthetic card. The owner condition returned its one-column booking summary and asked the model to quote it. Replaying the same four fresh prompts supports a paired comparison. Each prompt has now been used and belongs in the regression set.

| Fresh prompt | First / another / unknown | Full card | Prepared summary |
| --- | --- | --- | --- |
| Owner update | 3 / 8 / 7 | Correct counts. Referred to completed stays, while receipts establish bookings. | Correct counts and qualification. |
| Recovered demand | 0 / 6 / 3 | Recognized six collection wins and stated three unknown. Later suggested investigating why they did not book. | Recognized six wins. Omitted the count of three unknown and added unrelated inventory. |
| Fully linked | 5 / 3 / 0 | Reconciled all eight. | Reconciled all eight. |
| No confirmations | 0 / 0 / 12 | Classified all twelve as non-buyers. | Acknowledged missing receipts but still said nobody booked. |

Grade the entire answer. A pass requires the correct collection total, all three groups and no contradictory statements or unsupported claim of loss. Record retrieval separately. Neither delivery condition solved the missing-receipts case on this 4B run.

With a local model service running, use a new output file per condition:

```sh
python3 evals/operators/booking_outcome_holdout.py --round fresh --delivery owner --model MODEL --output /tmp/owner-fresh.jsonl
python3 evals/operators/booking_outcome_holdout.py --round fresh --delivery full --model MODEL --output /tmp/full-fresh.jsonl
```

For the next browser acceptance run, use the installed candidate with a verified test connection, leave the chat free of files and example answers, and ask a new operator question. Check that the tool was called, then compare the entire answer against the actual returned groups. Record a zero-eligible result separately from eligible shopping with zero linked bookings.
