# F5 Tickets

A ticket is one item of the roadmap: a piece of work with its own folder, `docs/tickets/<ID>/`, holding what to deliver,
its plan, its progress and its review. The `hscaffold ticket` group opens a ticket from the roadmap, plans it as a task
graph, has a person approve the plan, and runs the approved plan wave by wave, leaving the files uncommitted for the
person to review. The capability is specified in
[F5 Tickets](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/README.md).

The group has four commands, `open`, `plan`, `approve` and `run`. Planning and running a ticket need the roadmap of the
project, an approved plan and an AI coding tool, and the sample project has none of them, so the transcripts of `plan`,
`approve` and `run` show what each command prints for `--help`. Type each command in the root of the project, the folder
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
  --help  Show this message and exit.
```

> **In a terminal:** the run prints its progress as it goes, and the colours of the terminal show its status lines.

## Work on a group of tickets

The commands take several references at once, so one epic or phase can be planned, approved and run in one go. The
group's use case is [UC-F5-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md).
The group lists its four commands, as its help shows.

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
```

> **In a terminal:** the help is the same plain text, and the status lines of the commands use the colours of the
> terminal, unless `NO_COLOR` is set.
