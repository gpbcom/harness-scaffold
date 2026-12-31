# F5 Tickets

A ticket is one item of the roadmap: a piece of work with its own folder, `docs/tickets/<ID>/`, holding what to deliver,
its plan, its progress and its review. The `hscaffold ticket` group opens a ticket from the roadmap, plans it as a task
graph, has a person approve the plan, and runs the approved plan wave by wave, leaving the files uncommitted for the
person to review. The capability is specified in
[F5 Tickets](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/README.md).

The group has nine commands, `open`, `plan`, `approve`, `run`, `fixup`, `diff`, `review`, `status` and `setup`. Planning and running a ticket need the
roadmap of the project, an approved plan and an AI coding tool, and the sample project has none of them, so the
transcripts of `plan`, `approve` and `run` show what each command prints for `--help`. Type each command in the root of the project, the folder
that holds `harness.yaml`.

## Open a ticket

`hscaffold ticket open ID` writes the `TICKET.md` of a ticket of the roadmap, from its template, the roadmap and the
specifications only. Each item of the page is linked by its ID, and the page is checked before it is kept. Running it
again on an opened ticket changes nothing. The use case is
[UC-F5-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md).

Open it with `hscaffold ticket open T1.01`.

The command takes one argument, `ID`, the id of the ticket, such as `T1.01`. It has no option of its own.

The sample project has no roadmap, so the command stops on it and prints why:

```console
$ hscaffold ticket open T1.01
ERROR No phase page in docs/specs/00-vision/roadmap/phases.
No phase page in docs/specs/00-vision/roadmap/phases.
Run the command at the root of a project that holds the roadmap.
```

```console
$ hscaffold ticket open --help
Usage: hscaffold ticket open [OPTIONS] {ID}

  Write the TICKET.md of a ticket of the roadmap.

Arguments:
  ID <str>  Id of the ticket, such as T1.01.  [required]

Options:
  --help  Show this message and exit.
```

> **In a terminal:** the status lines of `open` use the colours of the terminal, and they go when `NO_COLOR` is set. The
> error is printed on the standard error stream, and the command stops with an error code.

## Plan a ticket

`hscaffold ticket plan REFS` writes the `PLAN.md` of each ticket of a group that has no plan yet. A plan is a task
graph in a json block, with its waves, and it waits for approval: nothing is built at this step. `REFS` is a list of
references, such as `T2.04` for one ticket, `E2.1` for an epic or `P2` for a phase. Several tickets are planned at
once, and a ticket with a plan is kept as it is. Before a plan is written, the ticket is claimed for the person whose
account is verified (BR-F5-11, see the chapter on [F9 Team collaboration](f09-team-collaboration.md)). The use cases are [UC-F5-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
and [UC-F5-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md).

Plan one ticket with `hscaffold ticket plan T2.07`, or several at once with `hscaffold ticket plan T2.04 E2.1 P2`.

The option `--workflow` names the workflow pack to plan with, such as `quick` or `thorough`. When it is not given, the
pack is proposed from the size of the ticket, and the person confirms it (see
[UC-F5-12](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)).

```console
$ hscaffold ticket plan --help
Usage: hscaffold ticket plan [OPTIONS] {REFS}...

  Write the PLAN.md of a ticket as a task graph, awaiting approval.

Arguments:
  REFS <list[str]>  References of the group: tickets, epics or phases, such as
                    T2.04 E2.1 P2.  [required]

Options:
  --workflow <str>  Workflow pack to plan with, such as quick or thorough,
                    proposed from the ticket's size when not given.
  --help            Show this message and exit.
```

> **In a terminal:** a plan prints one status line for each ticket: the plan being written, a plan kept because it
> exists, a done ticket left out, or a plan that could not be written. The colours of the terminal show these lines.

## Approve a plan

`hscaffold ticket approve REFS` approves the plans of a group of tickets once the person has answered one question.
Only the answer of the person approves a plan: no agent approves a group (BR-F9-02, see the chapter on
[F9 Team collaboration](f09-team-collaboration.md)). A plan that has no plan file, or whose view is not the one of its
json block, is refused and the reason is printed. The use case is
[UC-F5-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md).

Approve them with `hscaffold ticket approve T2.04 E2.1`.

```console
$ hscaffold ticket approve --help
Usage: hscaffold ticket approve [OPTIONS] {REFS}...

  Approve the plans of a group of tickets after one question, so that they can
  run.

Arguments:
  REFS <list[str]>  References of the group: tickets, epics or phases, such as
                    T2.04 E2.1 P2.  [required]

Options:
  --help  Show this message and exit.
```

> **In a terminal:** the question is asked once for the whole group, and the answers `y` and `yes` approve it. Any
> other answer approves nothing.

## Run a ticket

`hscaffold ticket run REFS` runs the approved plan of each ticket, wave by wave. Each worker agent works in its own
worktree, and its hand-off is integrated in task order. The files of the ticket stay in the working tree, uncommitted,
for the person to review: the run never commits, and it needs an approved plan. The use case is
[UC-F5-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).

The option `--force` starts the held tickets on the person's word, the problems logged in their PROGRESS.md, but never a
done ticket or one whose verified assignee is not the person; the start rule is
[BR-F5-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).
The option `--no-pilots` starts the largest set of tickets that can run together at once, with no pilot ticket first; the
rule is
[BR-F5-17](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md).

Run one ticket with `hscaffold ticket run T2.04`.

```console
$ hscaffold ticket run --help
Usage: hscaffold ticket run [OPTIONS] {REFS}...

  Run the approved plan of a ticket wave by wave and leave its files
  uncommitted.

Arguments:
  REFS <list[str]>  References of the group: tickets, epics or phases, such as
                    T2.04 E2.1 P2.  [required]

Options:
  --force      Start the held tickets on your word, the problems logged in
               their PROGRESS.md, never a done ticket or one you are not the
               verified assignee of.
  --no-pilots  Start the largest set of tickets at once, with no pilot ticket
               first.
  --help       Show this message and exit.
```

> **In a terminal:** the run prints its progress as it goes, and the colours of the terminal show its status lines.

## Fix a finished ticket

`hscaffold ticket fixup ID PATHS` fixes a finished ticket whose pull request went red: a check fails on the host, or the
development branch moved and the pull request no longer merges. It commits only the paths named, as a second commit of
the ticket, `<ID>: <subject>`, after the checks pass, and pushes it to the same pull request, without rewriting its
commits. The fix is made in the ticket's checkout first. The command refuses a ticket that is merged or not finished, a
path that has no change or that another open ticket holds, and a fix that fails the checks; a run that pushes nothing
says so. The use case is
[UC-F5-13](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md).

Fix a ticket with `hscaffold ticket fixup T5.10 --subject "Pin the clock in the timing test" tests/module/ticket/timing/test_timing.py`.

The command takes two arguments, `ID`, the id of the ticket, and `PATHS`, the paths to commit relative to the root of the
project. The option `--subject` is required and names what the fix fixes, in the subject of its commit. The option
`--dry-run` shows what would be done, without committing or pushing anything.

```console
$ hscaffold ticket fixup --help
Usage: hscaffold ticket fixup [OPTIONS] {ID} {PATHS}...

  Commit a fix of a finished ticket and push it to its open pull request.

Arguments:
  ID <str>           Id of the ticket, such as T1.01.  [required]
  PATHS <list[str]>  Paths to commit, relative to the root of the project.
                     [required]

Options:
  --subject <str>  What the fix-up fixes, written in the subject of its
                   commit.  [required]
  --dry-run        Show what would be done, without committing or pushing
                   anything.
  --help           Show this message and exit.
```

> **In a terminal:** the command prints the checks it ran and what it pushed: the old and new head and the pull request.
> The colours of the terminal show its status lines.

## Review the diff of a ticket

`hscaffold ticket diff ID` prints the diff of the files of a ticket, so that the person can review its code before
approving the push. Only the files of this ticket are shown, and the review is local: nothing is committed, pushed or
sent to a Git host. The person reads it with the guide of `EXPLAIN.md`, may change the code, and then sets the push line
to approved. The use case is
[UC-F5-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md).

Print the diff of a ticket with `hscaffold ticket diff T2.04`.

The command takes one argument, `ID`, the id of the ticket, such as `T1.01`. It has no option of its own.

```console
$ hscaffold ticket diff --help
Usage: hscaffold ticket diff [OPTIONS] {ID}

  Print the diff of the files of a ticket, to review before approving its
  push.

Arguments:
  ID <str>  Id of the ticket, such as T1.01.  [required]

Options:
  --help  Show this message and exit.
```

> **In a terminal:** the diff is printed as plain text on the standard output stream, so it can be paged or redirected.

## Work on a group of tickets

The commands take several references at once, so one epic or phase can be planned, approved and run in one go. The
group's use case is [UC-F5-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md).
The group lists its nine commands, as its help shows.

```console
$ hscaffold ticket --help
Usage: hscaffold ticket [OPTIONS] COMMAND [ARGS]...

  Open a ticket of the roadmap, plan it and run its approved plan.

Options:
  --help  Show this message and exit.

Commands:
  open     Write the TICKET.md of a ticket of the roadmap.
  plan     Write the PLAN.md of a ticket as a task graph, awaiting approval.
  approve  Approve the plans of a group of tickets after one question, so...
  run      Run the approved plan of a ticket wave by wave and leave its...
  fixup    Commit a fix of a finished ticket and push it to its open pull...
  diff     Print the diff of the files of a ticket, to review before...
  review   Time the person's code review of a ticket, with --start then...
  status   Print the progress report of the runs once, or watch them...
  setup    Turn on the Git hooks of this clone.
```

## Set up the Git hooks

`hscaffold ticket setup` turns on the Git hooks of the clone it runs in. The hooks it installs call
[`hscaffold git-hook`](f07-rules-and-enforcement.md#run-the-git-hooks), the entry that answers each Git hook of the project.
The command takes no argument and no option of its own, so its help is shown alone.

```console
$ hscaffold ticket setup --help
Usage: hscaffold ticket setup [OPTIONS]

  Turn on the Git hooks of this clone.

Options:
  --help  Show this message and exit.
```

## Time a code review

`hscaffold ticket review ID` times the code review of a ticket by the person. Start the timer with `--start` when the
review begins, and stop it with `--end` when the review is done: the command then writes the review time in the
`PROGRESS.md` of the ticket.

Start the timer with `hscaffold ticket review T2.04 --start`, and stop it with `hscaffold ticket review T2.04 --end`.

The command takes one argument, `ID`, the id of the ticket, such as `T1.01`. Its options are `--start`, which starts
the review timer, and `--end`, which stops it and writes the review time in `PROGRESS.md`.

```console
$ hscaffold ticket review --help
Usage: hscaffold ticket review [OPTIONS] {ID}

  Time the person's code review of a ticket, with --start then --end.

Arguments:
  ID <str>  Id of the ticket, such as T1.01.  [required]

Options:
  --start  Start the review timer.
  --end    Stop the review timer and write the review time in PROGRESS.md.
  --help   Show this message and exit.
```

## Show the status of a ticket's runs

`hscaffold ticket status REFS` prints the progress report of the runs of the tickets once. Each ticket with a
journal is reported, and `REFS` narrows the report to the tickets named by their ids, such as `T2.04`. Unlike `plan`,
`approve` and `run`, it takes no epic or phase. Its options also let the person follow the runs, and record a run stopped by hand.

- `--watch` prints the report every interval until every run has ended, been stopped or been merged.
- `--stopped` records that the run given by `--run` was stopped by hand. It needs `--run`, and `--run` is used only with
  `--stopped`.
- `--run ID` names the ticket whose run was stopped by hand.
- `--reason TEXT` gives why the run was stopped by hand. When it is not given, the reason is written as `no reason given`.

Print the report with `hscaffold ticket status T2.04 T2.07`, follow the runs with `hscaffold ticket status --watch`, and
record a run stopped by hand with `hscaffold ticket status --stopped --run T2.04 --reason "Stopped for the night"`.

```console
$ hscaffold ticket status --help
Usage: hscaffold ticket status [OPTIONS] [REFS]...

  Print the progress report of the runs once, or watch them until they end.

Arguments:
  REFS <list[str]>  Ids of the tickets, such as T2.04, every ticket with a
                    journal when none is given.

Options:
  --watch         Print the report every interval until every run has ended,
                  been stopped or been merged.
  --stopped       Record that the run given by --run was stopped by hand.
  --run <str>     Id of the ticket whose run was stopped by hand.
  --reason <str>  Why the run was stopped by hand.
  --help          Show this message and exit.
```

> **In a terminal:** the help is the same plain text, and the status lines of the commands use the colours of the
> terminal, unless `NO_COLOR` is set.
