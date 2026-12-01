# Boost history and TEST rehearsal, December 1

Qwen3-4B-Instruct-2507 ran once per case against the proposed named tools and synthetic records. Each case started with a fresh conversation. The two rehearsal prompts were identical. The runner used temperature 0.2 and a 3,000-token output budget. This is a development snapshot, with one trial per case.

| Case | Tool evidence | Reviewed answer |
| --- | --- | --- |
| History | Read both inventories in the correct collection. | Fail. The answer quoted both April 28 dashboard creation dates, both stay windows, the expired originals, scheduled copies and audiences. Its opening and summary nevertheless said the operator built two Boosts last night. The copy records also lack a creator. |
| Authorized TEST | Preview correctly returned eligible and `test-preview-53`. The model supplied `pre_12345` to the rehearsal. The fixture rejected it. | Fail. The assistant attributed the error to recipient eligibility. There was no acceptance receipt. |
| Blocked TEST | The assistant misspelled the collection as `ceder-demo` in both requests and attempted a send after a denied preview. | Fail. It reported an access problem and never established the allowlist status for the requested collection. The simulated send was denied. |

All three answers failed review. Only history passed the tool-state checks. Evaluate the answer and the trace independently. These observations apply to this model run on fixtures. A future installed-connector trial should use an ordinary member, a known collection timezone, and the server's actual operation schemas.
