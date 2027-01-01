# F3 Harness lifecycle

This chapter explains how the harness lives with a project after its setup: how the managed files follow a newer
engine, how an installation is diagnosed and removed, and how the workflow packs are kept up to date. The capability is
specified in [F3 Harness lifecycle](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f03-harness-lifecycle/README.md).

Run the commands of this chapter from the root of a project. Use `--dry-run` to see a change and write nothing. The
examples run on a sample project with a `harness.yaml`, no AI coding tool and a plain Git remote, so that the
transcripts are the same on every machine. The options of each command are listed under its transcript.

## Upgrade the managed files

Use `hscaffold upgrade` after you install a newer `hscaffold`, or after you change `harness.yaml`. The command previews
every change to the managed files, then rewrites them from the newer templates, merging the overrides and leaving every
other file alone. See [UC-F3-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).

Preview the changes of both scopes with `--dry-run`, which writes nothing. The sample project configures no AI coding
tool, so there is nothing to upgrade and the command says so:

```console
$ hscaffold upgrade --dry-run
[i] information No AI tool is configured in harness.yaml: nothing to upgrade.
```

> **In a terminal:** the same output, with colour when the terminal supports it.

The options of `hscaffold upgrade` are:

- `--scope <project|global>` upgrades one scope only. Both scopes are upgraded when it is omitted.
- `--dry-run` shows the changes and writes nothing.
- `--yes` applies the changes without asking. Use it only when a person has already read the preview.
- `--help` shows the help of the command and exits.

## Uninstall the harness

Use `hscaffold uninstall` to remove the managed files of one scope and its manifest. Every other file of the project is
left in place. The overrides folder is kept unless you ask for it to be removed. See
[UC-F3-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md).

Show what would be removed, without removing anything, with `--dry-run`. Pass `--scope` to name the scope. On the sample
project nothing is installed yet, so the preview removes nothing:

```console
$ hscaffold uninstall --scope project --dry-run
[i] information Nothing is installed in the project scope.
```

> **In a terminal:** the same output, with colour when the terminal supports it.

The options of `hscaffold uninstall` are:

- `--scope <project|global>` names the scope to uninstall, project or global.
- `--dry-run` shows what would be removed and removes nothing.
- `--yes` removes without asking.
- `--purge-overrides` removes the overrides folder as well. Without it, the team's overrides are kept.
- `--help` shows the help of the command and exits.

## Diagnose an installation

Use `hscaffold doctor` to report what is installed in each scope and whether it is healthy. The report includes the
managed files that were edited by hand, which is the drift that CI also fails on. See
[UC-F3-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)
and the doctor report screen [S-F3-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md).
On the sample project nothing is installed, so the report says so and exits with code 2:

```console
$ hscaffold doctor
doctor: engine <version>
--------------------------------------------------------------------------------
[x] failed Nothing is installed in the project or global scope.
[next] next step Run: hscaffold upgrade
Git host
[i] information info  plain  not read: The hosting feature accounts is off: the Git host is plain Git. Do it by hand: plain Git has no hosting features.
Result: 0 problems, 0 warnings, exit code 2
```

> **In a terminal:** the same report, with colour when the terminal supports it.

The options of `hscaffold doctor` are:

- `--scope <project|global>` diagnoses one scope. Both scopes are diagnosed when it is omitted.
- `--drift-only` reports only the managed files that were edited by hand, so that a person can check them quickly.
- `--help` shows the help of the command and exits.

## Turn on Claude Code's sandbox in your own sessions

Claude Code can run its shell commands in a sandbox, which limits what they write and which hosts they reach. The
engine turns the sandbox on for its own writing agent runs only, and each of those runs gets the sandbox settings for
that run alone. The project's settings file never turns it on, so your own interactive sessions stay as you configured
them: the engine never writes your personal settings into the project, as
[REQ-T13-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)
requires.

`hscaffold doctor` says whether the sandbox is on in your own Claude Code sessions, in its sandbox check. When it is
off, the check names this section.

To turn the sandbox on for yourself, set the `sandbox.enabled` key to `true` in your user settings,
`~/.claude/settings.json`, or in your local settings, `.claude/settings.local.json`, for one project only:

```json
{
  "sandbox": {
    "enabled": true
  }
}
```

The vendor's page on the sandbox describes every option: <https://code.claude.com/docs/en/sandboxing>.

The sandbox needs a system component on each platform:

- **Linux:** install bubblewrap and socat with your distribution's package manager, for example `bubblewrap` and
  `socat` on Debian and Ubuntu.
- **macOS:** the sandbox uses the system's own facilities, so there is nothing to install.
- **Windows:** the sandbox does not run natively. Use WSL2, and install the Linux packages above inside it.

When the sandbox cannot run on the machine, the engine reports it and the writing runs go on under the allowed tools,
the deny list and the hooks. The `orchestrator.sandbox` key of `harness.yaml` changes that: with
`orchestrator.sandbox: required`, the engine refuses every writing run on a machine where the sandbox cannot start,
instead of running it without the sandbox. The default leaves the choice to the run, as described above.

## Keep your own files team-owned

A file that the team writes in the folder of an AI tool can be marked team-owned. The engine never rewrites it, removes
it or reports it as drift. `hscaffold own add <path>` marks a file, and `hscaffold own remove <path>` takes it out of
the manifest while the file itself stays. Both act on the project scope and ask before writing; with no terminal to
confirm them, they write nothing and fail. The options of the command are listed under its transcript.

```console
$ hscaffold own --help
Usage: hscaffold own [OPTIONS] COMMAND [ARGS]...

  Mark a file of an AI tool's folder team-owned, or take it out of the
  manifest.

Options:
  --help  Show this message and exit.

Commands:
  add     Mark a file of an AI tool's folder team-owned, so it is never...
  remove  Take a team-owned file out of the manifest, and keep the file.
```

> **In a terminal:** the same help, with colour when the terminal supports it.

- `add` marks a file team-owned, its only option is `--help`.
- `remove` takes a team-owned file out of the manifest and keeps the file, its only option is `--help`.

## Manage the workflow packs

The workflow packs and the model catalogues are kept in a project through `hscaffold workflow`, which has four
sub-commands: `update`, `new`, `check` and `explain`. Nothing is written without the person's approval, so each
sub-command that writes first shows a preview. See
[UC-F3-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md).

Check the default workflow pack of the project:

```console
$ hscaffold workflow check
[ok] done The workflow pack default is valid.
```

> **In a terminal:** the same output, with colour when the terminal supports it.

Preview an update of the pinned workflow packs with `--dry-run`. The sample project is already up to date:

```console
$ hscaffold workflow update --dry-run
[i] information Already up to date.
```

> **In a terminal:** the same output, with colour when the terminal supports it.

Write an extension of a shipped workflow pack with `new`, which holds only your changes and names the pack it extends.
Pass `--copy` to write the whole copy of the pack instead. Without `--yes` nothing is written, because no terminal is
there to confirm the change, and the command says how to write it:

```console
$ hscaffold workflow new --name x
[!] warning Nothing written: no terminal to confirm. Run hscaffold workflow new --yes to write the changes.
WARNING Nothing written for workflow new: no terminal.
```

> **In a terminal:** the same warning, with the question asked before anything is written.

Draw the steps of the default workflow pack as a Mermaid diagram with `explain`:

```console
$ hscaffold workflow explain
Extends nothing.
flowchart TD
    s1["plan (run-agent, planner, strong, high, 40 turns)"]
    s2["plan-approval (stop-for-person)"]
    s3["start-gate (run-gate)"]
    s4["waves (run-agent)"]
    s5["integrate (integrate-handoffs)"]
    s6["done-check (run-gate)"]
    s7["review (run-agent, reviewer, strong)"]
    s8["explain (run-agent, explainer, mid)"]
    s9["code-review (stop-for-person)"]
    s10["finish (commit-and-publish)"]
    s1 --> s2
    s2 --> s3
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s6 --> s7
    s7 --> s8
    s8 --> s9
    s9 --> s10
```

> **In a terminal:** the same diagram, which a Mermaid renderer draws as ten steps in order. The first line names the
> pack that the one explained extends: `Extends nothing.` for the shipped default pack.

The sub-commands of `hscaffold workflow` are:

- `update` updates the pinned workflow packs and model catalogues, after a preview. Its options are `--dry-run`, which
  shows the preview and writes nothing, `--yes`, which writes without asking and is for a person only, and
  `--rollback PACK`, which returns one pack to its previous pin, after a preview.
- `new` writes an extension of a shipped workflow pack into the project, so that you can make your own. Its options are
  `--from`, the name of the shipped pack to extend (`default` when omitted), `--name`, the name of the extension (the name
  of the shipped pack when omitted), `--copy`, which writes the whole copy of the pack instead of an extension of it, and
  `--yes`, which writes without asking.
- `check [NAME]` checks that a workflow pack is valid. `NAME` is the name of the pack, `default` when omitted.
- `explain [NAME]` draws the steps of a workflow pack as a Mermaid diagram. `NAME` is the name of the pack, `default`
  when omitted.

Every sub-command accepts `--help`, which shows its options and exits.

The skill, hook and MCP server packs of a project are chosen with `hscaffold pack`, which has three sub-commands: `add`,
`update` and `remove`. Each one previews its change, scans the pack, and writes only after the person's confirmation,
unless `--yes` is given. See [UC-F3-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)
and [BR-F3-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

Remove a pack without `--yes` and nothing is written. On the sample project the pack `x` is not installed, and the
command refuses to write:

```console
$ hscaffold pack remove skill x
[lock] refused Nothing written. Pass --yes to write without asking.
WARNING No terminal to ask, and --yes was not given.
```

> **In a terminal:** the same refusal, and the question asked before anything is written.

Add a pack from a git URL or a registry name with `hscaffold pack add`. The command previews the pack first. A source
that the Git host cannot reach stops it before anything is written. `hscaffold pack update` updates an installed pack
after a preview, and its `--version` option installs that version of the pack.

The options of `hscaffold pack` are:

- `add KIND SOURCE` adds a pack of the kind `skill`, `hook` or `mcp-server`, from a git URL or a registry name.
  Its options are `--version`, which installs that version of the pack (the latest when omitted), `--yes`, which applies
  without asking and is for a person only, and `--help`, which shows the help of the command and exits.
- `update KIND NAME` updates an installed pack, after a preview. Its options are `--version`, which installs that
  version (the latest when omitted), `--yes`, which applies without asking, and `--help`.
- `remove KIND NAME` removes an installed pack. Its options are `--yes`, which removes without asking, and `--help`.

## Serve the read-only MCP server

Use `hscaffold mcp serve` to let an AI coding tool read the state of the project: the board, the status of a ticket, its
progress and the diagnosis of the installation. The server is read-only: its four tools change no file, board card or
ticket, so an AI tool that reaches it cannot take an action reserved to a person. Each answer moves the text that came
from the board or the Git host into a separate untrusted list, and masks the secrets of its own mask. A secret registered through the logging kit is not yet masked in a served
answer, so keep secrets out of the board, the ticket and the progress files that the tools read. See
[REQ-T06-24](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md).

The server needs the optional library of the extra `harness-scaffold[mcp]`. Without it, the command stops at once with
one message that names the extra, and `hscaffold doctor` reports the missing library as an information line. Install the
extra from the clone of the engine with `uv sync --extra mcp`.

You do not normally run the server yourself: the AI coding tool starts `hscaffold mcp serve` as a child process and
talks to it over standard input and output, and no network port is opened. The help of the group and of the command is:

```console
$ hscaffold mcp --help
Usage: hscaffold mcp [OPTIONS] COMMAND [ARGS]...

  Serve the read-only MCP server of the engine to an AI coding tool.

Options:
  --help  Show this message and exit.

Commands:
  serve  Serve the read-only tools over standard input and output until...
```

> **In a terminal:** the same help, with colour when the terminal supports it.

```console
$ hscaffold mcp serve --help
Usage: hscaffold mcp serve [OPTIONS]

  Serve the read-only tools over standard input and output until the input
  closes.

Options:
  --help  Show this message and exit.
```

> **In a terminal:** the same help, with colour when the terminal supports it.

The sub-commands of `hscaffold mcp` are:

- `serve` serves the four read-only tools, `board-show`, `ticket-status`, `progress-report` and `doctor`, until the input
  closes. Its only option is `--help`, which shows the help of the command and exits.
