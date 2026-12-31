# F6 Board, GitFlow and release

This chapter is written in P9 of the [roadmap](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md). Its capability is specified in [F6 Board, GitFlow and release](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/README.md).

The board is the roadmap on the team's project-management tool: one card per phase, epic and ticket, moved between columns as the tickets progress. The branches of the work follow GitFlow on the Git host, and a branch reaches the development branch through a pull request that the host merges once its checks pass. A release is started from the terminal and then written, merged, tagged and published by the host's release job. Every command of this chapter is in the `hscaffold board` group or is the top-level `hscaffold release`.

Most of these commands call the Git host, the project-management tool or the network, so their results are not shown here from a sample project. For each one, this chapter shows its `--help` and describes what it does and the options it takes.

## Show the board in the terminal

Typing `hscaffold board` with no sub-command shows the board of the project: per phase, what is ready to start, planned, running, in review and done. It reads the local cache of the columns and the tracked board file, and changes nothing anywhere. The screen is described in [UC-F6-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md).

The screen needs a `harness.yaml` in the project folder. The `hscaffold init` command writes it, and it runs only in an interactive terminal (see [F1 Project setup](f01-project-setup.md)). Without that file the command stops and names the missing file.

```console
$ hscaffold board --help
Usage: hscaffold board [OPTIONS] COMMAND [ARGS]...

  Show the board, give each branch its verdict, and delete the ones that are
  done.

Options:
  --sync          Recompute the columns from the project-management tool
                  first, and refresh the local cache.
  --plain         Print plain text, with no colour, icon or box drawing.
  --phase <str>   Show only this phase, such as P6.
  --json          Print the board as JSON for a script.
  --team          Show who works on what: each person, their claims, pull
                  requests and the approvals waiting.
  --person <str>  Show only this person of team.people, such as ana. Implies
                  --team.
  --help          Show this message and exit.

Commands:
  branches  Print the verdict of every branch, local and on the host.
  prune     Delete the branches whose verdict allows it, after a backup...
  create    Create the board of the roadmap on the project-management...
  refresh   Create the new items of the roadmap and update those whose...
  gantt     Draw the parallel plan of the roadmap, check it, calibrate...
  publish   Push the current branch and open its pull request with the...
  sync      Recompute the column of every card from the repository and...
  watch     Show the status of the open pull requests, and change no watch.
  babysit   Run one round that watches the open pull requests, and plan...
  schedule  Show how to create the scheduled babysit task in each app...
```

> **In a terminal:** the board is drawn with its columns, colours and box drawing, and each ticket shows its worktree and pull request. The `--plain` option prints the same content as plain text, with no colour, icon or box drawing.

The options of `hscaffold board` are:

- `--sync` recomputes the columns from the project-management tool first, and refreshes the local cache.
- `--plain` prints plain text, with no colour, icon or box drawing, for a CI job or a pipe.
- `--phase <str>` shows only one phase, such as `P6`.
- `--json` prints the board as JSON for a script.
- `--team` shows who works on what: each person, their claims, pull requests and the approvals waiting.
- `--person <str>` shows only one person of `team.people`, such as `ana`. It implies `--team`.

## Create the board from the roadmap

`hscaffold board create` creates the board of the roadmap on the project-management tool, one item per phase, epic and ticket, each once. The specification is [UC-F6-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md).

```console
$ hscaffold board create --help
Usage: hscaffold board create [OPTIONS]

  Create the board of the roadmap on the project-management tool, each item
  once.

Options:
  --dry-run  Print how many items would be created, and write nothing.
  --help     Show this message and exit.
```

The only option is `--dry-run`. It prints how many items would be created and writes nothing. Without it, the command creates the items on the tool, and a run that stops half way keeps what it created, so the next run continues from there.

When the roadmap changes after the board was created, `hscaffold board refresh` brings the board up to date. It creates the new items, updates every item whose title or body differs from the roadmap pages, and keeps the labels and assignees a person added to an item. The specification is the alternative flow 3a of [UC-F6-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md). Its option `--dry-run` prints how many items would be created or updated, and writes nothing.

```console
$ hscaffold board refresh --help
Usage: hscaffold board refresh [OPTIONS]

  Create the new items of the roadmap and update those whose pages changed,
  keeping what a person added.

Options:
  --dry-run  Print how many items would be created, and write nothing.
  --help     Show this message and exit.
```

## Move the cards as the tickets progress

The ticket commands move a ticket's card as the ticket progresses. `hscaffold board sync` recomputes the column of every card from the repository and the tool, and repairs the cards that differ. It is the command to run when a move was missed. The specification is [UC-F6-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md).

```console
$ hscaffold board sync --help
Usage: hscaffold board sync [OPTIONS]

  Recompute the column of every card from the repository and the tool, and
  repair those that differ.

Options:
  --dry-run  Print the moves it would make, and make none.
  --help     Show this message and exit.
```

The only option is `--dry-run`. It prints the moves the command would make, and makes none.

## Draw the parallel plan of the roadmap

`hscaffold board gantt` builds the parallel plan of the roadmap from the phase pages, the ticket graph and the merged tickets. It writes the plan page `docs/specs/00-vision/roadmap/phases/parallel-plan.md` and the interactive chart `docs/specs/00-vision/roadmap/phases/gantt/parallel-plan.html`, only those that are missing or differ. The specification is [REQ-T04-12](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md).

```console
$ hscaffold board gantt --help
Usage: hscaffold board gantt [OPTIONS]

  Draw the parallel plan of the roadmap, check it, calibrate it, or list the
  pilots of a phase.

Options:
  --check            Write nothing, and fail when the plan page or the chart
                     is out of date.
  --calibrate <str>  Print the agent hours of each size, calibrated from the
                     phase P<n>.
  --pilots <str>     List the pilot tickets of the phase P<n>.
  --write            With --calibrate, write the calibration into the ticket
                     graph.
  --help             Show this message and exit.
```

The options of `hscaffold board gantt` are:

- `--check` writes nothing. It names each output that is out of date and then fails.
- `--calibrate <str>` prints the agent hours of each size, calibrated from the time measured on the merged tickets of a phase, such as `P5`.
- `--write` writes that calibration into the ticket graph. It is accepted only with `--calibrate`.
- `--pilots <str>` lists the pilot tickets of a phase, such as `P5`: one for each kind of new area in that phase that no merged ticket has rehearsed yet.

Give only one of `--check`, `--calibrate` and `--pilots`. The settings of the plan are the `board-gantt` section of the engine's configuration.

## Give each branch its verdict and prune

`hscaffold board branches` prints the verdict of every branch, local and on the host. `hscaffold board prune` deletes the branches whose verdict allows it, after writing a backup bundle of them. The specification is [UC-F6-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md).

```console
$ hscaffold board branches --help
Usage: hscaffold board branches [OPTIONS]

  Print the verdict of every branch, local and on the host.

Options:
  --help  Show this message and exit.
$ hscaffold board prune --help
Usage: hscaffold board prune [OPTIONS]

  Delete the branches whose verdict allows it, after a backup bundle.

Options:
  --dry-run      Show what would be deleted, write no bundle and delete
                 nothing.
  --rebase-live  Rebase the live branches onto the base branch afterwards.
  --force        Changes no verdict: the main and the development branches are
                 always refused.
  --help         Show this message and exit.
```

The options of `hscaffold board prune` are:

- `--dry-run` shows what would be deleted, writes no bundle and deletes nothing.
- `--rebase-live` rebases the live branches onto the base branch afterwards.
- `--force` changes no verdict: the main and the development branches are always refused.

## Publish a branch with its automerge pull request

`hscaffold board publish` pushes the current branch and opens its pull request with the `automerge` label, so that the host merges it once CI passes. The developer does not merge it by hand. The specification is [UC-F6-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md).

```console
$ hscaffold board publish --help
Usage: hscaffold board publish [OPTIONS]

  Push the current branch and open its pull request with the automerge label.

Options:
  --title <str>       Title of the pull request, the branch name when left
                      out.
  --body-file <path>  File that holds the body of the pull request, in UTF-8.
  --help              Show this message and exit.
```

The options of `hscaffold board publish` are:

- `--title <str>` is the title of the pull request. The branch name is used when it is left out.
- `--body-file <path>` is a file that holds the body of the pull request, in UTF-8.

The command refuses a long-lived or non-GitFlow branch, so only `feature/`, `bugfix/` and `hotfix/` branches go through it. When the push works but the pull request does not, the branch stays pushed and the message says so.

## Watch the open pull requests

`hscaffold board watch` shows where each open pull request stands: its CI, review and merge status, and its comments by outcome. `hscaffold board babysit` runs one round: it reads the open pull requests, sorts their new comments, and plans the answers to them. The specification is [UC-F6-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md), and the rule on which comments are acted on is [BR-F6-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md).

```console
$ hscaffold board watch --help
Usage: hscaffold board watch [OPTIONS]

  Show the status of the open pull requests, and change no watch.

Options:
  --json  Print the table as JSON.
  --help  Show this message and exit.
$ hscaffold board babysit --help
Usage: hscaffold board babysit [OPTIONS]

  Run one round that watches the open pull requests, and plan the answers to
  their comments.

Options:
  --help  Show this message and exit.
$ hscaffold board schedule --help
Usage: hscaffold board schedule [OPTIONS]

  Show how to create the scheduled babysit task in each app that has a
  scheduler.

Options:
  --tool <str>  Show the guide of this AI coding tool only, by its id.
  --cloud       Ask for a task that runs in the cloud, which is refused with
                the reason.
  --help        Show this message and exit.
```

The only option of `hscaffold board watch` is `--json`, which prints the table as JSON. When the Git host cannot be read, both commands end with a failure. With plain Git there is no pull request, so both say so and succeed.

`hscaffold board schedule` shows, for each AI coding tool whose app has a scheduler, how to create the scheduled babysit task there; `--tool` shows the guide of one tool only, by its id; `--cloud` asks for a task that runs in the cloud, which is refused with the reason.

## Release a version

`hscaffold release` starts the release job on the Git host, which runs every suite, writes the changelog, the release notes and the test reports on a release branch, and merges it into the main branch, tags it and publishes it. The specification is [UC-F6-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md).

```console
$ hscaffold release --help
Usage: hscaffold release [OPTIONS] [version]

  Release a version: start the release job on the host, which writes and
  merges the release.

Arguments:
  version <str>  Version to release, computed from the history when left out.

Options:
  --dry-run  Show what would be released and change nothing.
  --list     List the releases the roadmap defines, with their state, and
             start nothing.
  --help     Show this message and exit.
```

The version is the optional argument `version`. It is computed from the history when it is left out. The option `--dry-run` shows what would be released and changes nothing. A failing suite creates no tag and no merge. The option `--list` lists the releases the roadmap defines, with their state, and starts nothing.

## Report a customer issue

Customers report a bug or ask for a feature through an issue form of the Git host. The form is a managed file, and it warns against secrets. An issue that an agent creates carries an approval label, and it waits in the first column of the board until a maintainer removes that label. The specification is [UC-F6-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md). No command of this group opens an issue.

## The Git host token

The commands that reach the Git host or the project-management tool read their tokens from the operating system's keyring, or from an environment variable such as `HSCAFFOLD_GITHUB_TOKEN` for GitHub. The rules are in [T8 Credentials and safety](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/README.md). A chapter never shows a token, and neither does this one.
