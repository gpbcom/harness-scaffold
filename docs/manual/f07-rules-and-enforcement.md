# F7 Rules and enforcement

This chapter is written in P9 of the [roadmap](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md). Its capability is specified in [F7 Rules and enforcement](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/README.md).

The capability keeps the rules of a project short and checked. Each rule has one index entry that every AI coding session
loads, one page that holds its statement, its reason and its check, and at least one enforcer that is not only an agent's
reading. The `hscaffold rule` group writes, checks and measures the rules. The `hscaffold hook` command runs the hooks that
format each edited file and check the layers a worker touched, and `hscaffold status-line` prints the one-line status of the
project. The transcripts below are run in the sample project of this manual, in the order they are shown, so each one sees
what the commands before it wrote. Each command that changes a file says so.

> **In a terminal:** Typer prints each help screen with rich formatting when a terminal is attached, and the status line is
> printed the same way in plain text when no terminal is attached or when `NO_COLOR` is set, as REQ-T09-03 requires.
> The transcripts below are the plain form that the sandbox of this manual prints.

## Show the rule commands

The `rule` group lists its six commands and two groups: `rule pack` holds the four commands that choose the rule packs of a
project, and `rule lesson` holds the three commands that record the lessons, `add`, `update` and `list`.
The root command and every other group are described in their own chapters.

```console
$ hscaffold rule --help
Usage: hscaffold rule [OPTIONS] COMMAND [ARGS]...

  Write the rules of the project, name their enforcers and check them.

Options:
  --help  Show this message and exit.

Commands:
  new      Write a rule with its page and its index entry.
  enforce  Name, or remove, an enforcer of a rule.
  check    Check that every rule has its page, its index entry and an...
  budget   Measure what every session loads against its byte budget.
  add      Save a drafted rule once it proves itself and you approve it.
  pack     Choose the rule packs of the project: add, turn a rule off,...
  lesson   Record the lessons of the harness and close them with their...
```

> **In a terminal:** the same list is printed with rich formatting, and the options are shown in a table.

## Write a rule

A team lead or a developer writes a rule with `hscaffold rule new` ([UC-F7-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
The command takes the title as its argument, and the options `--statement`, `--why` and `--check` give the three texts of the
rule's page. Without `--non-interactive` it asks for every text that is missing. With `--non-interactive` it never asks, and
it refuses when a text is missing. The command writes the rule's page and its index entry in the harness folder of the
project, and it gives the rule the next free ID. The transcript below writes `RULE-1`, which the next sections use. It
changes the sample project.

```console
$ hscaffold rule new "Name every test as a sentence" --statement "Name every test as a sentence." --why "A sentence says what the test checks." --check "A convention test reads the names." --non-interactive
rule new: RULE-1: Name every test as a sentence
--------------------------------------------------------------------------------
[ok] done Created RULE-1: Name every test as a sentence.
[i] information Page: <project>/.harness/rules/pages/RULE-1.md
[next] next step hscaffold rule enforce RULE-1 --kind <kind> --path <path> --what <text>
```

> **In a terminal:** the questions for the statement, the reason and the check are asked one after another, and the prompts
> wait for the answers.

The options of the command are listed by `hscaffold rule new --help`: the title is the argument `title`, the three texts are
`--statement`, `--why` and `--check`, and `--non-interactive` never asks. Its help needs no AI coding tool, so the sandbox
of this manual does not repeat it here.

## Name the enforcers of a rule

A rule is accepted only when at least one enforcer checks it, and that enforcer is not an agent's reading
([UC-F7-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md)).
`hscaffold rule enforce` adds one enforcer to a rule, with its kind, its path and what it does. It removes an enforcer with
`--remove`, given the path of that enforcer. The enforcers are listed in the enforcement registry of the project, which
`hscaffold rule check` reads. The transcript below names the test `src/demo/greeting.py` as the enforcer of `RULE-1`, and it
changes the registry of the sample project. The command then reports the check, which asks one question: the rule has no
examples yet.

```console
$ hscaffold rule enforce RULE-1 --kind test --path src/demo/greeting.py --what "Checks the greeting of the sample."
rule check: project: demo-project
--------------------------------------------------------------------------------
Rules  1 in the index, 1 pages, registry .harness/rules/enforcement.json
RULE    ENFORCERS  VERDICT
RULE-1  test       ASK no examples, add them?
All 1 rules are enforced. 1 question.
```

> **In a terminal:** the same report is printed with rich formatting, and the verdicts are shown in colour.

## Check the rules

`hscaffold rule check` checks that every rule has its page, its index entry and an enforcer, and that the rules keep to the
byte budget ([UC-F7-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
With `--only`, it checks the one rule whose ID is given. It reads the `harness.yaml` file of the project, and it refuses with
a message that names the missing file when that file does not exist. The sample project of this manual has its harness, so
the check runs below, on the rule written and enforced above.

```console
$ hscaffold rule check
rule check: project: demo-project
--------------------------------------------------------------------------------
Rules  1 in the index, 1 pages, registry .harness/rules/enforcement.json
RULE    ENFORCERS  VERDICT
RULE-1  test       ASK no examples, add them?
Budget bytes loaded by every session
index 126 / 12,000 (default) ok
all loaded files 126 / 48,500 (default) ok
All 1 rules are enforced and within the budget. 1 question.
```

> **In a terminal:** the findings of the check are printed with colour, and the text form is plain when no terminal is
> attached.

## Measure the byte budget

Every session loads the index, the instruction files and the rules together, and `hscaffold rule budget` measures what they
weigh against the byte budget of the project ([UC-F7-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)).
It takes no option. When the total is over the budget, the command names the largest files. The same measure is part of
`hscaffold rule check`, as the transcript above shows.

```console
$ hscaffold rule budget
rule budget: project: demo-project
--------------------------------------------------------------------------------
Budget bytes loaded by every session
index 126 / 12,000 (default) ok
all loaded files 126 / 48,500 (default) ok
What every session loads is within the budget.
```

> **In a terminal:** the measure is printed as a short report, with colour when a terminal is attached.

## Add a drafted rule

`hscaffold rule add` saves a drafted rule once its examples prove it, and once the person approves it. The draft is a YAML
file, given as the argument `DRAFT`. The chat skill `rule-add` writes the draft and calls this command
([UC-F7-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md)).
Without `--yes`, the command previews the rule and asks before it writes anything. `--yes` saves without asking, and only a
person may pass it. The draft comes from an AI coding tool's chat, so the sandbox of this manual shows its help only.

```console
$ hscaffold rule add --help
Usage: hscaffold rule add [OPTIONS] {DRAFT}

  Save a drafted rule once it proves itself and you approve it.

Arguments:
  DRAFT <path>  YAML file of the drafted rule.  [required]

Options:
  --yes   Save without asking. Only a person may pass it.
  --help  Show this message and exit.
```

> **In a terminal:** the preview of the drafted rule is printed with colour, and the question waits for the answer.

## Choose the rule packs

A rule pack brings rules from a source: a path, a Git URL or a registry name. The rules of the language packs stay on by
default. `hscaffold rule pack` holds four commands ([UC-F7-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md)):

- `hscaffold rule pack add SOURCE` adds a pack from a source, after a preview. `--version` picks the version, the latest
  when it is left out, and `--yes` applies without asking.
- `hscaffold rule pack off RULE` turns one rule of a pack off. `--reason` gives why, in words.
- `hscaffold rule pack update NAME` updates an installed pack, after a preview. `--version` and `--yes` work as in `add`.
- `hscaffold rule pack remove NAME` removes an installed pack. `--yes` removes it without asking.

These commands fetch a source from a path, a Git host or a registry, or they change the project, so the sandbox of this
manual shows their help only.

```console
$ hscaffold rule pack --help
Usage: hscaffold rule pack [OPTIONS] COMMAND [ARGS]...

  Choose the rule packs of the project: add, turn a rule off, update and
  remove.

Options:
  --help  Show this message and exit.

Commands:
  add     Add a rule pack from a source, after a preview.
  off     Turn one rule of a pack off, with its reason.
  update  Update an installed rule pack, after a preview.
  remove  Remove an installed rule pack.
```

```console
$ hscaffold rule pack add --help
Usage: hscaffold rule pack add [OPTIONS] {SOURCE}

  Add a rule pack from a source, after a preview.

Arguments:
  SOURCE <str>  Source of the pack: a path, a git URL or a registry name.
                [required]

Options:
  --version <str>  Version of the pack.
  --yes            Apply without asking. Only a person may pass it.
  --help           Show this message and exit.
```

```console
$ hscaffold rule pack off --help
Usage: hscaffold rule pack off [OPTIONS] {RULE}

  Turn one rule of a pack off, with its reason.

Arguments:
  RULE <str>  Id of the rule to turn off.  [required]

Options:
  --reason <str>  Why the rule is turned off.
  --help          Show this message and exit.
```

```console
$ hscaffold rule pack update --help
Usage: hscaffold rule pack update [OPTIONS] {NAME}

  Update an installed rule pack, after a preview.

Arguments:
  NAME <str>  Name of the installed pack.  [required]

Options:
  --version <str>  Version of the pack.
  --yes            Apply without asking. Only a person may pass it.
  --help           Show this message and exit.
```

```console
$ hscaffold rule pack remove --help
Usage: hscaffold rule pack remove [OPTIONS] {NAME}

  Remove an installed rule pack.

Arguments:
  NAME <str>  Name of the installed pack.  [required]

Options:
  --yes   Apply without asking. Only a person may pass it.
  --help  Show this message and exit.
```

> **In a terminal:** each preview of a pack is printed with colour, and the question about applying it waits for the answer.

## Record the lessons

`hscaffold rule lesson` records the lessons of the harness and closes each one only with its proof. `hscaffold rule lesson add`
records a lesson the day it is met, with the place it was seen (`--seen`), what happened (`--what`) and why it happened
(`--cause`). `hscaffold rule lesson update ID` changes a lesson: `--status` sets its status, `--fix` says how the gap was fixed,
and `--test` and `--rule` name the test that fails without the fix and the rule that lists it. A lesson is closed only with
its fix, its test and its rule. `hscaffold rule lesson list` lists the lessons, and `--open` leaves out the closed ones
([REQ-T07-12](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md)).

```console
$ hscaffold rule lesson add --help
Usage: hscaffold rule lesson add [OPTIONS] {TITLE}

  Record a lesson of the harness the day it is met.

Arguments:
  TITLE <str>  One-line title of the lesson.  [required]

Options:
  --seen <str>   Where the gap was seen.
  --what <str>   What happened.
  --cause <str>  Why it happened.
  --help         Show this message and exit.
```

```console
$ hscaffold rule lesson update --help
Usage: hscaffold rule lesson update [OPTIONS] {ID}

  Change a lesson, closing it only with its fix, its test and the rule that
  lists it.

Arguments:
  ID <str>  Id of the lesson, such as L-01.  [required]

Options:
  --status <by-design|closed|open|worked-around>
                                  New status of the lesson.
  --fix <str>                     How the gap was fixed.
  --test <list[str]>              Test that fails without the fix. Repeat it
                                  for several, they replace the old ones.
  --rule <list[str]>              Id of a rule that lists the test. Repeat it
                                  for several, they replace the old ones.
  --help                          Show this message and exit.
```

```console
$ hscaffold rule lesson list --help
Usage: hscaffold rule lesson list [OPTIONS]

  List the lessons, or only those not closed.

Options:
  --open  List only the lessons that are not closed.
  --help  Show this message and exit.
```

> **In a terminal:** the help screens are printed with rich formatting when a terminal is attached.

## Run the hooks

`hscaffold hook NAME` runs one hook of the catalogue. An AI coding tool calls it: it sends the event of the edit or of the
stopped sub-agent on the standard input, as JSON, and the hook answers through the tool. The hooks of the rules are
`format-edited`, which formats each file an agent edits, and `check-touched`, which runs the checks of the layers a worker
touched in its own worktree ([UC-F7-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)).
The other hooks belong to the chapters on [tickets](f05-tickets.md) and on the [board](f06-board-gitflow-and-release.md).
A hook never fails a task because a tool is missing: it reports the missing tool and lets the tool go on
([BR-F7-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).
An event that is not JSON is logged as an error, and the hook then allows the tool to go on.

The options are `--tool`, which names the AI coding tool that sends the event and is `claude-code` by default, and `--mode`,
which is `local` by default or `ci`. `--list` lists the hooks and exits, and it runs offline, as shown below. Running a hook
needs the event of an AI coding tool on the standard input, so the help of the hook command is shown alone.

```console
$ hscaffold hook --list
check-touched  rules
format-edited  rules
guard-confirm  tickets
guard-git  board
guard-ownership  tickets
guard-role  tickets
notify  rules
sync-branches  board
```

> **In a terminal:** the list is printed with the same columns, in colour when a terminal is attached.

```console
$ hscaffold hook --help
Usage: hscaffold hook [OPTIONS] [name]

  Run a hook of the catalogue, with the AI tool's event on the standard input.

Arguments:
  name <check-touched|format-edited|guard-confirm|guard-git|guard-ownership|guard-role|notify|sync-branches>
                                  Name of the hook to run.

Options:
  --list             List the hooks of the catalogue and exit.
  --tool <str>       AI coding tool that sends the event.  [default: claude-
                     code]
  --mode <ci|local>  Mode of the hook, local or ci.  [default: local]
  --help             Show this message and exit.
```

## Run the Git hooks

`hscaffold git-hook NAME` answers a Git hook of the project, `pre-commit` or `pre-push`. The Git hooks that
[`hscaffold ticket setup`](f05-tickets.md#set-up-the-git-hooks) turns on call it, and Git passes the name of the hook and
its arguments: the command accepts the arguments without reading them. The hooks belong to the one catalogue of hooks
that runs through `hscaffold` ([REQ-T13-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
The long-lived branches of the board change only through pull requests
([BR-F6-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).

Git runs the command, so its help is shown alone.

```console
$ hscaffold git-hook --help
Usage: hscaffold git-hook [OPTIONS] {name} [arguments]...

  Answer a Git hook of the project, pre-commit or pre-push.

Arguments:
  name <str>                Name Git gives the hook, pre-commit or pre-push.
                            [required]
  arguments... <list[str]>  Arguments Git gives the hook, accepted and not
                            read.

Options:
  --help  Show this message and exit.
```

## Print the status line

`hscaffold status-line` prints one line with the branch of the project, the tickets running and the counts of the board.
The AI coding tool's status line is its caller. The command reads the current folder, and it takes no option, so its only
option is `--help`, which is not repeated here. The sample project has no ticket and no board, so the counts are unknown.

```console
$ hscaffold status-line
branch main  running none  board unknown
```

> **In a terminal:** the line is printed in plain text, with no colour code, when no terminal is attached or when `NO_COLOR`
> is set, as REQ-T09-03 requires.
