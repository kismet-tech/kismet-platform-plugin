# Guest email handoff

Exercise an installed Operators skill with a local chat model that has no filesystem, coding tools or chat history. Each suite runs four separate conversations sharing one disposable PostgreSQL database. The first saves an email. The next retrieves it by name without seeing the earlier receipt. The third asks for paste-only wording. The fourth checks for a nonexistent campaign.

Use a Node 24 infrastructure checkout that contains both the customer create action and campaign readback changes. Install its Hotels API dependencies, generate its Prisma client, install the parent eval requirements, and start a local OpenAI-compatible model on port 1234. The default model is Qwen3 4B Instruct 2507. Select another with `OPERATOR_EVAL_MODEL`.

```sh
bash evals/operators/email_handoff/run.sh /path/to/infra \
  evals/operators/email_handoff/autumn-market.json /tmp/market-pilot.jsonl pilot
```

Run again with a new output filename and `compact` for the two-tool control. Use the same prompts, model, context and generation budget on both arms. By default the model sees the installed skill index and may open the skill. Set `OPERATOR_ACTIVE_SKILL=1` only when testing an explicitly selected skill. Record that choice. Keep fresh prompts separate from known regressions and retain the first failed attempt.

The harness obtains the compact catalog from the real User MCP route with a synthetic human principal. It executes email writes and reads using the customer dispatcher. Collection and audience listings are fixture responses. It enables saving for one synthetic collection. No live account, emails or sends are involved. A host installed through OAuth and an editor opening in a browser are separate acceptance checks.

The default database comes from the infrastructure repository's ephemeral PostgreSQL helper. To reuse a local test cluster, set `KISMET_EVAL_PG_SOCKET` to its absolute Unix socket directory and optionally set `KISMET_EVAL_PG_PORT` and `KISMET_EVAL_PG_USER`. The script creates a new random database per run and drops only that database when it exits.

The grader checks the stored audience, name, subject, body, draft state and null delivery timestamps. The save needs an actual receipt and a separately printed ID and editor link. Readback requires a successful scoped lookup of the same row. Copy-only fails on a write, a save claim or an invented URL. A missing campaign needs a scoped lookup using the requested name. Review prose quality separately. Exit status is nonzero for any failed case. To rescore a captured trace, run `python3 evals/operators/email_handoff/score.py PROMPTS.json TRANSCRIPT.jsonl`.
