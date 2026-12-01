# Guest email draft save, December 1

The live dedicated OAuth client matched the six-collection test portfolio. The account had ADMIN on the tested collections and could read saved audiences. Its production discovery still returned unavailable for the new draft operation before rollout.

The infrastructure branch was exercised through the customer dispatcher in a disposable PostgreSQL database using the sandbox slug and role verified by the live login. The data and principal in that local replay were fixtures. The saved record carried the requested audience, subject and body, one-off kind, DRAFT status and null schedule and send timestamps. The editor URL contained the same collection slug and persisted campaign ID. Concurrent retries returned the same ID.

## Reduced Operators catalog

Qwen3-4B-Instruct-2507 ran fresh synthetic conversations with 24 named product operations, the installed skill reader, temperature 0.2 and a 3,000-token output budget. The draft schema occupied the existing draft slot. Each trial used the same save prompt as the earlier customer-connector control.

| Contract tested | Outcome |
| --- | --- |
| Preview first, audience ID required | The model guessed an audience ID. No draft was saved. |
| Preview first, exact audience name accepted | The model previewed Return A and claimed creation without a saved receipt. |
| Explicit preview/save selector | The model chose preview for the authorized save. No draft was saved. |
| Save-only operation, exact name or ID | One tool call saved one unscheduled Return A draft with the requested copy. The answer included the returned editor link. |
| Copy-only control with the save operation available | The model showed the requested subject and body without calling the draft or delivery operations. |

One run per case measures the known regression. Authenticated persistence through a deployed branch and an installed-host trial remain rollout checks.
