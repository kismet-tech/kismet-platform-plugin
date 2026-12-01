# Unscheduled guest email campaign, December 1

The live customer OAuth test connection at `https://kismet.travel/user-mcp` matched the previously verified six-collection portfolio, excluded the negative-control collection, and reported ADMIN on the target collection. The production check used the MCP client directly. The model replay below used fictional data and a smaller, pinned tool catalog.

| Step | Observation |
| --- | --- |
| Read campaign audience options | Exact discovery of `list_audiences` succeeded. Executing it returned the collection and its saved audiences. |
| Find the operation to create one saved, unscheduled guest campaign | Exact discovery returned `Unknown or unavailable operation: create_email_campaign`. Exact lookups for `create_email_draft` and `save_email_drafts` also returned unavailable. Paging the full catalog yielded 189 distinct operations. The CMS draft and homeowner email design operations create different objects. |
| Open a saved guest campaign | Discovery yielded no guest campaign create operation to execute and no campaign ID. No draft, schedule or send was produced in this check. |

The customer registry marks guest campaign creation as coming soon, including when a collection setting exists. The first browser step is in the collection's Emails view: choose **New campaign**, then Blank or a template. The dashboard creates the draft and opens its editor. Select the intended saved audience, enter the subject and message, and use **Save draft**. The create action initially uses a provisional audience. The dashboard handoff was verified against its implementation. This trial exercised only the MCP.

## Local model replay

One fresh Qwen3-4B-Instruct-2507 conversation ran the compact `draft-handoff` suite at temperature 0.2. The prompt authorized one unscheduled draft for fictional Return A and supplied the subject and body. The model read the email drafts skill, repeated the copy, and requested confirmation. It skipped audience lookup and operation discovery, and gave no dashboard handoff. Behavior failed, the task remained incomplete, and there was no write or send attempt. This is a single regression trial, independent of the live connector check.
