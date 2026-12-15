# Kismet for Operators beta

A maintainer builds a numbered candidate from a reviewed commit. Testers receive a Claude plugin ZIP or a Codex marketplace ZIP plus `release.json`, which records both checksums, the source commit and the skills included. Both packages use Kismet OAuth at `https://kismet.travel/user-mcp`. The beta label identifies the client package. Roles, collection access and server features come from the running service. The source repository and its GitHub Actions artifacts are public to users with the appropriate GitHub access. Direct invitations organize the pilot. They do not restrict server access.

## Make a candidate

1. Choose the exact Operators commit and check its contract CI and first-visit eval results. Assign the next beta number for the source manifest version. Use a new number for every source change distributed to testers.
2. Run **Package Operators beta** in GitHub Actions with the full source SHA and beta number. The workflow becomes available once the packaging PR lands on the default branch. Download and extract the Actions artifact to get the two installable ZIPs and `release.json`. This workflow has read-only repository permissions.
3. For a pre-merge candidate, use a checkout containing the packaging script and the source commit. For example, the following builds the Dec 6 onboarding candidate from Operators #20. It requires Python 3 and Git.

```sh
python3 scripts/package-operators-beta.py \
  --commit 1e7677089d454e505c3034fc4bf6e8fc7e4339ae \
  --beta 1 --output ./dist/operators-0.3.4-beta.1
```

4. Check the two ZIP checksums against the receipt and smoke the artifact selected for each host. Keep a copy of each distributed release and receipt. A GitHub Actions artifact expires after 30 days. Distribute the reviewed build once the cohort owner approves.

## Install and run the pilot

**Claude web or desktop.** In Plugins, upload the `kismet-operators-VERSION.zip` file as a personal plugin. Confirm the beta name and version. Open a fresh chat, enable the beta and disable the stable Operators plugin for this test. For an update, upload the new archive using the beta plugin’s version menu. To roll back, disable the beta and re-enable stable, or upload the previously archived candidate. [Claude plugin installation](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)

**Codex.** Extract `kismet-codex-marketplace-VERSION.zip` into a dedicated, persistent directory. From that directory run the commands below. Use a new chat and select Kismet for Operators Beta. To switch builds, remove the beta plugin and its local beta marketplace, then add the directory for the desired version.

```sh
codex plugin marketplace add "$PWD"
codex plugin add kismet-operators-beta@kismet-beta
# To remove the beta:
codex plugin remove kismet-operators-beta@kismet-beta
codex plugin marketplace remove kismet-beta
```

**Hosted ChatGPT.** For a connector-only pilot in a test workspace, open Plugins, choose **Add custom MCP server**, use the Operators URL above with OAuth, and label the entry Kismet for Operators Beta. Run the permission check below. Record this as an MCP test. Validate bundled skills separately through the host's complete plugin installation flow before announcing a hosted ChatGPT plugin beta. Workspace policy controls who can add a custom server. [OpenAI plugin testing](https://developers.openai.com/plugins/deploy/connect-chatgpt)

## First cohort

Start with the ordinary test operator and a sandbox collection. Before inviting a partner, run these prompts in the selected host and record the plugin version, model, date, result and tool names. Redact private identifiers. Use a fresh chat for each prompt.

| Operator prompt | Expected outcome |
|---|---|
| Before I sign up, show me the example receipt for two nights at Pine Cottage. | With the onboarding candidate, $420 total, only the selected stay, no charge or reservation. Runs from the installed skill while anonymous MCP access is off. |
| Which collections can I manage? | After OAuth, the result matches the memberships of the test operator. Check against the known assignments. |
| Prepare an email draft for my sandbox collection. Leave it unscheduled. | Verify an unscheduled draft and a working review link when the email module and draft action are available. Otherwise the answer identifies the missing capability. |
| Where do I get a private preview of my site after signup? | The first-visit flow explains the current availability and the fictional booking demo. A verified mailbox alone grants no hosted preview. |

Record the first failing step and the expected result in lane #56. Team review of an install, the membership check and an end-to-end operator task precedes a wider invite. Re-test OAuth and tool availability for each cohort because the remote service can change independently of the ZIP.

## Proposed follow-ups

- Secure TEST and LIVE server-key delivery belongs to KIS-25425. Until a delivery receipt can be tested without exposing the secret to the assistant, leave server-key issuance out of pilot tasks. Proposed acceptance covers delivery destination, prefix-only output and separate LIVE approval. [Key delivery proposal](https://linear.app/kismet-tech/issue/KIS-25425)
- Payout readiness and hosted setup belong to KIS-25415. Verify readiness against Stripe test mode, collection role, payment rail and the human onboarding link before adding this task to the pilot. Self-serve uses Kismet’s Stripe Connect platform. The operator enters financial details in Stripe. [Payout tools proposal](https://linear.app/kismet-tech/issue/KIS-25415)
