---
name: kismet-cli
description: Run Kismet manager operations from the shell with the kismet CLI. Use for publishing or editing groups and catalog entries, checking who is signed in, finding the right operation for a task, or running collection tasks from a script or CI — sign in, search the operations, read the command help, run it, and confirm writes only after showing the preview.
---

# Kismet CLI

`kismet` is the shell path to the same manager operations the Kismet User MCP
serves. Commands are built from Kismet's published operations list, so a new
platform operation appears in the CLI without a CLI update.

Run it with `npx -y @kismet-tech/sdk kismet …` (or install `@kismet-tech/sdk`
and call `kismet` directly). The manager commands need a release that carries
them; if `kismet auth` is missing from `kismet --help`, upgrade the package.

Follow the shared precedence, handoff, and approval rules in
[../../references/routing-architecture.md](../../references/routing-architecture.md).

## The loop

1. **Sign in once per machine.** `kismet auth login` opens the browser for
   Kismet's device grant and stores the token locally. `kismet auth whoami`
   proves the token works and prints the account and its scope.
2. **Find the operation.** `kismet ops <words>` searches the operations list
   by name or description — `kismet ops publish group` finds the group
   publishing operation and names its command.
3. **Read the command's own help.** `kismet groups update --help` prints the
   path parameters, flags, body schema, and a worked example. Names are
   kebab-case; nested fields use dotted flags.
4. **Run reads directly.** They print a human-readable table in a terminal
   and JSON when stdout is not a TTY.
5. **Run writes in two beats.** Without `--confirm`, a write prints the
   server's preview and changes nothing. Show that preview to the user, then
   run the same command again with `--confirm` only after they approve. In
   unattended runs, `--yes` is the confirm.

## Publishing a group

```sh
kismet ops publish group                              # find the operation
kismet groups update acme mt-hood --publish           # prints the preview
kismet groups update acme mt-hood --publish --confirm # applies it
```

## CI and unattended runs

- Export `KISMET_TOKEN` with a token from `kismet auth login`, or pass
  `--token`. Precedence: `--token`, then `$KISMET_TOKEN`, then the local
  token store.
- Writes refuse to apply without `--yes` when stdout is not a TTY. Add
  `--json` for machine-readable output.

## Never

- Never apply a write without showing the user the preview the command
  printed.
- Never pass `--yes` on behalf of an interactive user.
- Never guess a resource or operation name — search `kismet ops` and read
  `--help`.
- Never call Kismet infrastructure endpoints directly; the CLI talks to
  `https://kismet.travel/user-mcp` with the signed-in token.
