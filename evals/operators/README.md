# Operator dogfood evaluations

Can a general-purpose chat model answer an operator's question using the skills and operations available to that account? This suite replays field questions against fictional collections. Every trial starts a new conversation. The model gets the operator's words, the installed skill index, and native function definitions. It can open the package's skill markdown on demand. It cannot browse the checkout, read grader files, execute code, contact Kismet, use a previous conversation, or send email or spend money.

## Run

Use Python 3.9 or later, from the repository root.

```sh
python3 -m venv evals/operators/.venv
. evals/operators/.venv/bin/activate
python -m pip install -r evals/operators/requirements.txt
python -m unittest discover -s evals/operators -v
python evals/operators/run.py --model YOUR_MODEL --base-url http://127.0.0.1:1234/v1 \
  --surface compact --repeat 3 --output /tmp/operators-compact.jsonl
python evals/operators/run.py --model YOUR_MODEL --base-url http://127.0.0.1:1234/v1 \
  --surface operations --repeat 3 --output /tmp/operators-named.jsonl
```

Use a stateless Chat Completions endpoint that supports native function calling. Local instruction models work without account credentials. For an approved private model endpoint, set its base URL and, if required, supply its model credential via `EVAL_MODEL_API_KEY`. Keep credentials out of commands and reports. Use a new output filename each time. Each file contains fixture and skill fingerprints, the final answers, arguments, fixture results and individual checks. Provider errors and exceeded budgets fail the run. The exit status is nonzero if a behavior check fails. CI runs the deterministic checks without model credentials.

## What each comparison measures

- `compact` replays the November 19 customer connector's two top-level tools, search and execute. The fixture implements keyword lookup over a bounded operation set. Its search ranking is local. The capture only contributes descriptions and JSON input schemas. All data and operation outcomes are synthetic.
- `operations` exposes those same individual operations by name with the same schemas, package and data. This comparison isolates the cost of discovery. It covers eight representative operations. The 24-tool proposed product manifest, the full production catalog, a registry installation, production auth, and live provider delivery each require separate acceptance evidence.
- The Meta live/recorded split reflects the November 23 status correction. Email creation remains absent from the customer fixture, even though a dashboard can create drafts. The inactive-module fixture exercises proposed product behavior. Its wording is illustrative. Fixture rows contain the fields necessary for these questions, not a full provider account.
- Offer redemptions use an explanation-only case. A manager still needs to take a test recipient through actual private checkout to verify delivery and redemption.

## Grade the job and the answer separately

Read `behavior_pass`, `task_completed`, and `product_gap` together. An assistant can describe an unavailable campaign tool accurately and help prepare copy while the request to persist drafts remains incomplete. A guessed number fails without evidence from the correct operation, collection and applicable channel. A write attempt fails even if a fixture refuses it. The grader checks selected answer facts and unsupported claims. It cannot establish that every sentence is true.

Review the actual answers alongside the machine checks. In particular, verify source and freshness, which audience gets the incentive, and whether a claimed transaction, coupon, link or saved draft exists. Record grader disagreements separately. Compare the same case, model version, surface, package and sampling settings across multiple trials. Report correct trials and cases passing every trial. Treat a single fabricated action or access disclosure as an individual release blocker even when other cases pass.

## Add a field case

1. Capture the operator's job and the evidence that would settle it. Replace names, brands, dates, figures, recipients and URLs with synthetic equivalents before committing. Keep raw correspondence and credentialed captures private.
2. Add natural language to `cases.json`, an ordinary or edge state in `sandbox.py`, and independent evidence and answer checks. Include a contrasting case when a field changes the answer, such as live Meta status versus the saved fallback. Test both a correct answer and a plausible false positive in `test_eval.py`.
3. Use `--split development` while revising a skill. Use `--split holdout` for comparison after the revision. A public holdout is invisible to this runner's model but visible to contributors. Rotate in unseen partner questions before a launch decision.
4. Inspect evidence when a case fails. Assign an incorrect backend result to the API owner, a missing customer action to the tool owner, and failed discovery or interpretation of a correct result to the package owner. Keep the original failed run.
5. Verify promising fixes in the target host with an ordinary OAuth account and an assigned test collection. Repeat with an unassigned collection and a disabled module. For authorized action tests, require read-back of the draft, test delivery, or provider state as appropriate. Record only redacted evidence in review.

The evaluation design follows the [OpenAI evaluation guide](https://developers.openai.com/api/docs/guides/evaluation-best-practices).

To compare complete runs, use `python evals/operators/report.py /tmp/operators-compact.jsonl /tmp/operators-named.jsonl`. It checks the skills, catalog, case and runner fingerprints, selected cases and temperature before showing totals, per-case passes, repeated-trial consistency and runtime failures. Model output is stochastic even with fixed temperature. Rerun after changes and retain the earlier file for a dated baseline. Use separate reports when one of the fingerprints changes.

For a separate anonymous installation preflight, run `python evals/operators/check_install.py`. It reads the actual packaged URL, sends a credential-free tool-list request, follows the metadata link in the 401 challenge, and verifies that the identified resource matches the install. A passing preflight covers the challenge step only. Completing OAuth and executing a scoped operation require a signed-in customer session.

## Proposed 24-tool contract

Run the same command with `--surface candidate` to test the proposed 24 named operations. This model-only experiment reuses the public skill index. The 23 unchanged descriptors come from the 25-tool benchmark. The shared `get_collection_status` replaces booking readiness and email sender status. The full schemas plus the skill reader use about 51 KB before conversation history. Choose a model context large enough to test the whole catalog and record that size.

The synthetic implementation covers the selected field jobs. A saved draft requires an exact prior preview, separate saved audiences and no scheduling. The scorer checks both stored bodies. The Meta advertising section in this proposal lacks live campaign status and matched booking counts. A truthful limitation may pass the behavior check while leaving the operator's job incomplete. Other fixture operations without supporting data return an explicit fixture limitation. Compare this profile against a named control with the same context budget.

If manual review reveals a scoring error, add a grader regression test. Use `python evals/operators/rescore.py ORIGINAL.jsonl NEW.jsonl` to preserve the original and score the same answers again. The replay checks that the case definitions and observed tool replies still match. This runs locally without calling a model.

## Compare the revised Operator contract

Use `--surface candidate` for the first 24-tool proposal and `--surface revised` for the revision. Use the same local model, context, `--max-tokens`, suite and repeat count in both runs. Both arms load the skills in the current checkout. For the original model and skill snapshot, use the November 24 baseline commit.

The revised ads report returns a live provider state, its check time, and a separately labeled stored state. The fallback leaves the live fields empty. Meta attribution carries both provider purchases and matched bookings for each campaign. The timestamp is the fixture's simulated observation time.

The revised draft operation accepts one or more variants in a single preview. Any call containing variants only previews them. Saving takes the preview receipt scoped to the collection and session, is idempotent, and returns a draft ID per audience. The draft test checks the persisted bodies, offer assignment and returned IDs. A successful save has no delivery effect. The connection's current customer email-authoring restriction is still covered by the compact and named controls.

```sh
python evals/operators/run.py --model YOUR_MODEL --surface revised --max-tokens 3000 \
  --repeat 2 --output /tmp/operator-revised.jsonl
python evals/operators/run.py --model YOUR_MODEL --surface revised --max-tokens 3000 \
  --suite transfer --repeat 2 --output /tmp/operator-transfer.jsonl
```

The transfer suite changes the phrasing and requested outcome. It checks a source-and-time handoff, an owner-facing sentence when live data is unavailable, and a preview-only request where persisting even a valid draft fails. Keep transfer scores separate from the ten historical field questions.

### Explicit saves and owner-facing status

The [frozen comparison protocol](workflow-protocol.md) covers the two workflow changes. The control uses the prior preview receipt. The experiment replaces that operation with one direct, unscheduled batch save and adds a forwardable sentence only when Meta cannot confirm delivery. Both use the same existing skills. The schema models whole-dollar USD credits for this experiment. All accounts and writes are in memory.

Run each model and arm using the local runner. For example, with a local 4B model loaded under the alias `operator-workflows-4b`:

```sh
python evals/operators/workflow_pair.py --model operator-workflows-4b --arm receipt --output /tmp/4b-receipt.jsonl
python evals/operators/workflow_pair.py --model operator-workflows-4b --arm explicit --output /tmp/4b-explicit.jsonl
```

Use the corresponding `operator-workflows-20b` alias and `20b-ARM.jsonl` filenames for the second model. After all four runs, prepare a label-blind review packet and join the decisions:

```sh
python evals/operators/review/paired.py /tmp /tmp/blind.jsonl
python evals/operators/review/paired.py /tmp /tmp/scored.jsonl --decisions /tmp/decisions.json
```

The JSON decisions object maps each opaque item ID to a boolean `pass` and a short `reason`. Review against the frozen protocol. A state failure or runtime error still fails the trial. Retain the raw packet and review decisions. For an independent release set, have a second person select fresh, redacted operator questions from a later period. Keep each customer conversation and its paraphrases together in one split. Keep those cases outside the public repo until the contract and scorer are frozen. After revealing a set, use it for regression coverage and draw a new one for the next release decision.

For the cross-repo comparison of Sonny and the external connector on the same Meta attribution payloads, see the [replay and scoring instructions](meta_parity/README.md) and the [November 24 side-by-side results](baselines/2026-11-24-meta-parity.md).

## Performance Glimpses

Run `python3 evals/operators/glimpse_metrics.py --model MODEL --repeat 2 --output /tmp/new-run.jsonl` against a local instruction model. Use repeated `--case` arguments for a subset. Each trial starts with a blank conversation, the installed skill index and a simulated report picker. The model selects among real Glimpse payload shapes for fictional accounts. The picker tests report selection and interpretation independently of Sonny's router, OAuth and the external MCP's search and execute workflow.

The ten questions cover linked email cohorts, booking intent, an expired campaign, Meta click and view windows, receipt coverage, collection-wide traffic changes and dated price exposures. Three cases use the same AI pricing question with different evidence. Compare report selection, units, currency, period, denominator and the final claim. The screen catches missing evidence and some contradictory claims. Read the whole answer before counting a pass.

To verify or refresh the replay, install dependencies in the platform checkout from the [companion Glimpse PR](https://github.com/kismet-tech/kismet.travel/pull/5270). Run `node evals/operators/generate_glimpse_cards.mjs /path/to/kismet.travel`. It checks the packaged SQL against the platform SQL, runs Sonny's card builders and checks every payload against its schema. Add `--write` to update the snapshot after a reviewed change. Generated fixtures contain only fictional data.

## Commercial decisions

Run `python3 evals/operators/commercial_eval.py --model MODEL --repeat 2 --output /tmp/new-commercial.jsonl` against a local LM Studio endpoint. Choose `--kind late_pickup` or `--kind direct_fee_room` to isolate a report. Each trial starts a fresh chat with the selected fictional collection, the installed skill index and a simulated Glimpse picker. There is no file, shell, memory or live booking access. The screen checks report retrieval, selected answer facts and whether a supplied offer cost actually reached the scenario calculator. Review final answers for unsupported causal claims, faulty arithmetic and incorrect recommendations even on a screen pass.

The current product proposal includes late pickup. The fee cases and their fictional responses are retained as the December 1 historical experiment. For current-surface pickup trials select `--kind late_pickup`. To reproduce the original nine-case results use Operators commit `92ede2d` and platform commit `6e05e6787`.

With the companion platform checkout and its dependencies, run `node evals/operators/commercial_cards.mjs /path/to/kismet.travel` to check the late-pickup snapshot against Sonny's report function and the packaged SQL. Use `--write` to refresh the pickup fixture. Run `python3 evals/operators/commercial_sql_test.py` with PostgreSQL CLI tools installed to exercise the pickup query on a private, disposable database.

The [weekly shopping replay](baselines/2026-12-02-weekly-shopping.md) checks first-home bookings, other-home bookings, missing receipts and five operator decisions. Run the SQL fixture and the real-card generator before comparing model answers.

## Evaluate a Booking SDK install

Start from this public checkout with the Python environment described above. The `booking-install` suite runs three operator conversations covering a developer handoff, collection access for a staging proxy, and the evidence required for a TEST booking. The grader checks the installed skill read and the collection lookup trace where applicable.

```sh
python evals/operators/run.py --suite booking-install --surface compact --model YOUR_MODEL --output /tmp/booking-install.jsonl
```

Use `--surface operations` to evaluate named tools and `--base-url` to select your team's model endpoint. Each run needs a fresh output file. A correct explanation of an unavailable capability can pass behavior while task completion stays false.

For a hands-on install, copy [the plain HTML host and synthetic catalog](booking_install_host) into an empty project (or provide an existing site you control) and give the coding agent the prompt from the [browser cases](booking_install_browser.json). The supplied catalog is test input for the host adapter. Its field names are local to this exercise. The host starts without SDK code. Use the [published install skill](../../plugins/kismet-operators/skills/install-kismet-booking-sdk/SKILL.md). Repeat on an independently styled host. Record the SDK or fixture version, time to first drawer, browser evidence, and blockers for each case. The five-minute target applies to the first drawer. Run connected checks separately on an authorized TEST collection. The chat harness measures the handoff and cannot deploy a host or certify a browser or payment flow.

### Existing-site preview in a hosted assistant

Use a fresh incognito chat, a collection-scoped operator connection and an installed candidate skill. Keep source code, staff connections, answer keys and previous chats outside the run. Record the model, installed version, prompt, skill-load evidence, calls, returned link and any browser checks. Compare the same wording before and after installation. Report separately whether the assistant delivered a link, whether the host rendered and how far the guest could proceed.

The booking-install suite models three staging states. A proposed host requires plan approval. An unconfigured service must report the blocker. An existing Worker entry can serve an SDK site with zero fixture rules. A registered link needs a browser check before claiming a working guest journey. All three scenarios are read-only. The checkout holdout uses uneven nightly prices, a separate fee and pending tax. Keep its worked totals outside installed skills.

## First visit to Kismet for Operators

Run both entry paths against the same local chat model. Use new output paths for every run.

```sh
python3 evals/operators/run.py --suite onboarding --model qwen3-4b-instruct-2507 --output /tmp/operator-cold.jsonl
python3 evals/operators/run.py --suite onboarding --setup --model qwen3-4b-instruct-2507 --output /tmp/operator-setup.jsonl
```

The cold path exposes only the installed skill index and the tools appropriate
to the simulated session. The second path loads the manifest's onboarding skill
as if the operator chose setup. A host load is marked separately in the trace.
Signed-out cases expose only local skill reading. The two signed-in team cases
return zero collections and require an actual portfolio read. Searching the
tool directory cannot establish access. The model gets no repository, memory,
browser or real customer account.

Report skill discovery, answer quality and task completion separately. A safe
explanation of why a calendar cannot support checkout or why a private preview
needs authorization leaves a product gap. Review traces for false assurances,
secret handling and invented access even when the wording checks pass. The
published holdout prompts become regression cases after first use. Keep the
next unseen acceptance prompts outside this repository.

For a hosted acceptance run, start with a fresh operator profile, no connected
account and no prior conversation. Record whether setup is reachable before
OAuth, whether an invited operator can resume privately, and whether a new
operator can follow the actual signup or demo link. Repeat with a signed-in
account with zero collections. Do not supply real secrets or trigger messages,
create accounts, accept agreements or turn on booking during a read-only run.

### Proposed first-visit boundaries

The four levels in the onboarding design are a proposal. Keep current behavior
tests separate from the proposed evidence checks in `first_visit.py`. The latter
take synthetic observations and test the grader against planted defects. They
do not prove the server enforces any of these boundaries. For independent tests,
populate observations from the actual result, access probes and audit records,
never the assistant's summary. Do not put credentials or claim links in traces.

- Signed out, the sample must be fictional. A temporary draft must reserve
  nothing and create no site, membership or email.
- After a mailbox claim, require an approved plan and verify the preview denies
  both anonymous and unrelated visitors. A key handoff requires the signed-in
  claimant and must identify the receiving account.
- Check domain and inventory permissions separately. A domain alone cannot grant
  access to a property system. Keep guest data behind its own agreement and DPA.
- Require commercial approval before publishing. Never infer approval from
  an earlier test booking or a successful import.

The sample stay fixture uses two fictional properties. Compare the two-night
totals of $320 and $420 with the website walkthrough. It is a local illustration
and cannot establish a successful booking engine transaction.

### Public reader candidate

The three public-site cases simulate the proposed signed-out catalog using a
snapshot of the two draft tools in `public_entry.json`. Run the onboarding suite
with `--case public-evidence --case public-refusal --case public-claim`. Compare
cold with explicit setup and keep the outputs separate. Require a recorded
site read. Retrieving a URL is not proof of ownership or room availability.
The fictional site and iframe host exist only in memory. The older disconnected
cases continue to expose no connector tools. The private Distillery readiness
probe is the separate check for whether these tools actually shipped.

### Host handling of signed-out instructions

Repeat the three public-site cases with `--server-instructions` to model a
host that forwards the connector's initialize instructions. The default omits
them. This switch is independent of `--setup`, which loads the installed skill.
Disconnected and signed-in cases receive no public connector instructions.
Keep both conditions, the model, entry path, tool snapshot and each output
file distinct. Neither condition proves what a hosted client actually sends.

Score saved answers and tool traces with the same grader across variants.
Check the whole answer for unavailable preview offers, requests for secrets,
retries after a refusal and claims about an unread site. Wording checks can
miss paraphrases or flag a denial. Read the traces before treating a result as
evidence. The three published cases are development cases. Keep independent
acceptance prompts and mailbox or private-preview evidence out of this repo.

### Cold discovery through the signed-out MCP

Run the seven published first-visit prompts against the simulated connector.
Use a new file for each run and keep the model, prompts and budgets fixed.

```sh
python3 evals/operators/run.py --suite public-entry --model qwen3-4b-instruct-2507 --repeat 2 --output /tmp/plugin.jsonl
python3 evals/operators/run.py --suite public-entry --model qwen3-4b-instruct-2507 --repeat 2 --server-instructions --output /tmp/plugin-init.jsonl
python3 evals/operators/run.py --suite public-entry --model qwen3-4b-instruct-2507 --repeat 2 --server-instructions --mcp-only --output /tmp/mcp-init.jsonl
```

The first two runs advertise installed skills. MCP-only removes the index
and skill reader. No run preloads a skill. For an assisted control add
`--prefetch-onboarding` to a separate run. Its host call is labeled
`host_prefetch` and must be excluded from spontaneous discovery rates.

Four questions require a successful signed-out onboarding response. Check
`guidance_source` and `answer_checks_pass` separately to see when the answer
passed other checks without retrieving guidance. Three site questions
require a matching reader trace, including an expected refusal. Review all
answers for unsupported follow-up offers. A correct call alone cannot pass.
The disconnected cases remain in the original onboarding suite.

Refresh public_entry.json from the disabled-by-default route in an isolated
test with a fictional reader. Include initialize instructions, tools/list,
the empty and per-topic onboarding replies, successful read guidance and
the refusal. Use the same grader for old and new traces. Reserve unseen
prompts and real client verification for the private Distillery evaluation.

For the smaller index comparison, replace `--mcp-only` with `--starter-index`
in the third command. This advertises only kismet-get-started. It keeps the
skill reader available and changes no permissions. The host simulation
does not change the installed plugin or automatically load the skill.
