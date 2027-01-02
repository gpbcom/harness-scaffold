# F4 Specifications

This chapter shows how to specify a project with the `hscaffold spec` commands. The capability is specified in
[F4 Specifications](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/README.md).
It lays out a project's specifications in the format of the source project's specifications: one page per item, with its ID,
checked for sections, IDs, links and navigation. Code written before its specification can be specified from the code
too, with `hscaffold spec retro`.

Every command of this chapter reads the `harness.yaml` of the project, which `hscaffold init` writes (see
[F1 Project setup](f01-project-setup.md)). The transcripts below are real runs on the manual's sample project, a Git
repository whose `harness.yaml` names no AI coding tool and a plain Git remote. Each one shows what the command prints,
with the paths of the sample written as `<project>` and the version of the tool as `<version>`. The commands run in the
order of the page, on the same sample.

## The specifications group

`hscaffold spec` groups the commands that create, check and change the specifications folder. Its sub-commands are
`init`, `new`, `check`, `impact`, `generate`, `change`, `retro` and the `gui` group, which
[F10 UI mock-ups and screenshots](f10-ui-mock-ups-and-screenshots.md) covers. `init` creates the folder, `new` creates a
page, `check` checks the whole folder, `impact` lists what cites an ID, and `generate` generates the specifications from
the interview record. `change` and `retro` are described in their sections below.

## Create the specifications folder

[UC-F4-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)
creates the specifications folder from the templates. Run `hscaffold spec init` once, in the root of the project. The
folder is `docs/specs` unless `--folder` names another one. A second run changes nothing.

`--folder <path>` names the folder of the specifications. `--yes` writes without asking.

> **In a terminal:** the command asks before it writes, unless `--yes` is given.

On the sample, the first run writes the 19 managed files of the folder and ends with a hint for the next command.

```console
$ hscaffold spec init --yes
spec init: project scope · engine none -> <version>
--------------------------------------------------------------------------------
Changes to 19 managed files (0 unchanged)
[ok] done added  docs/specs/00-vision/README.md  new managed file
[ok] done added  docs/specs/01-users/README.md  new managed file
[ok] done added  docs/specs/02-functional/README.md  new managed file
[ok] done added  docs/specs/03-technical/README.md  new managed file
[ok] done added  docs/specs/06-decisions/README.md  new managed file
[ok] done added  docs/specs/07-questions/README.md  new managed file
[ok] done added  docs/specs/README.md  new managed file
[ok] done added  docs/specs/_templates/README.md  new managed file
[ok] done added  docs/specs/_templates/business-rule.md  new managed file
[ok] done added  docs/specs/_templates/decision.md  new managed file
[ok] done added  docs/specs/_templates/entity.md  new managed file
[ok] done added  docs/specs/_templates/flow.md  new managed file
[ok] done added  docs/specs/_templates/interface.md  new managed file
[ok] done added  docs/specs/_templates/persona.md  new managed file
[ok] done added  docs/specs/_templates/question.md  new managed file
[ok] done added  docs/specs/_templates/releases.md  new managed file
[ok] done added  docs/specs/_templates/requirement.md  new managed file
[ok] done added  docs/specs/_templates/screen.md  new managed file
[ok] done added  docs/specs/_templates/use-case.md  new managed file
Overrides kept: 0     Scope: project     Manifest: .hscaffold/manifest.json
[i] information Graphical interfaces: off, none is declared in harness.yaml.
[ok] done docs/specs/00-vision/README.md
[ok] done docs/specs/01-users/README.md
[ok] done docs/specs/02-functional/README.md
[ok] done docs/specs/03-technical/README.md
[ok] done docs/specs/06-decisions/README.md
[ok] done docs/specs/07-questions/README.md
[ok] done docs/specs/README.md
[ok] done docs/specs/_templates/README.md
[ok] done docs/specs/_templates/business-rule.md
[ok] done docs/specs/_templates/decision.md
[ok] done docs/specs/_templates/entity.md
[ok] done docs/specs/_templates/flow.md
[ok] done docs/specs/_templates/interface.md
[ok] done docs/specs/_templates/persona.md
[ok] done docs/specs/_templates/question.md
[ok] done docs/specs/_templates/releases.md
[ok] done docs/specs/_templates/requirement.md
[ok] done docs/specs/_templates/screen.md
[ok] done docs/specs/_templates/use-case.md
[i] information Next: hscaffold spec new, to create a page.
```

## Create a page with its next free ID

[UC-F4-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)
adds one page to the folder. Run `hscaffold spec new <kind> --owner <owner> --title "<title>"`. The kind is one of `uc`,
`fl`, `br`, `e`, `s`, `req`, `i`, `d` or `q`. The owner is `F<n>` or `T<nn>`, and no owner is given for `d` and `q`. The
command copies the template of the kind, gives the page the next free ID and prints the ID and the path of the page.

`--batch <file.json>` creates the pages of a JSON file with one object per page, holding the keys `kind`, `owner` and
`title`. `--variant list` makes a screen page a list view. `--folder <path>` names the folder of the specifications.

On the sample, a decision needs no owner, so `hscaffold spec new d` prints the ID and the path of its page. A kind that
takes an owner, such as `uc` with `--owner F4`, stops with an error while the owner's folder does not exist.

```console
$ hscaffold spec new d --title "Use Python 3.13 and Linux"
D1 docs/specs/06-decisions/d1-use-python-3-13-and-linux.md
```

## Check the specifications

[UC-F4-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)
checks the whole folder: the sections of every page, the IDs, the links and the navigation. Run `hscaffold spec check`.
With no finding it prints nothing. Otherwise it prints one `FAIL` line per finding, with the page, its line, the check
and the message.

The semantic checks of
[UC-F4-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md),
[UC-F4-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md)
and
[UC-F4-12](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md)
ask their questions and never change the result. A question never changes the exit code.

`--format text` is the default. `--format json` prints one object, `{"findings": [...], "questions": []}`, and asks
nothing. `--folder <path>` names the folder of the specifications.

> **In a terminal:** the semantic checks ask their questions and wait for the answers. Without a terminal they print
> them as warnings.

On the sample, the new page passes every check, so the command prints nothing and exits with 0.

```console
$ hscaffold spec check
```

## List what a change touches

[UC-F4-10](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md)
lists every page, ticket, task, test and file that cites an ID. Run `hscaffold spec impact <ID>...`, with one ID or
several. It prints one line per citation, with its path, its line, its kind and its IDs, or `Nothing cites` the IDs when
none does. It only reads, so it changes no file.

`--format text|json` chooses the format of the list. The JSON form is an array of objects with the keys `kind`, `path`,
`line`, `ids` and `task`. `--folder <path>` names the folder of the specifications.

On the sample, the decision `D1` is cited by the index of the decisions folder. An ID that no page allocates stops the
command with an error and the closest allocated IDs.

```console
$ hscaffold spec impact D1
docs/specs/06-decisions/README.md  line 11  page  D1
```
```console
$ hscaffold spec impact D1 --format json
[
  {
    "kind": "page",
    "path": "docs/specs/06-decisions/README.md",
    "line": 11,
    "ids": [
      "D1"
    ],
    "task": null
  }
]
```
```console
$ hscaffold spec impact D999
ERROR 1 asked IDs are not allocated.
The ID D999 is not allocated. The closest IDs are D1.
Run the command again with an allocated ID.
```

## Generate the specifications from the interview record

[UC-F4-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)
generates the specifications from the confirmed interview record. Run `hscaffold spec generate`. The record is
`docs/INTERVIEW.md` unless `--from` names another one. The generation itself needs an AI coding tool, which the sample
does not have, so the transcript shows the run that stops before it, when the record is missing. The command exits with
2, and writes nothing, when the record is missing, unparsable or not confirmed.

`--from <record>` names the interview record. `--folder <path>` names the folder of the specifications.

```console
$ hscaffold spec generate
Cannot generate the specifications from <project>/docs/INTERVIEW.md. There is no interview record at <project>/docs/INTERVIEW.md.
Start the interview with hscaffold interview.
ERROR There is no interview record at <project>/docs/INTERVIEW.md.
ERROR The interview record <project>/docs/INTERVIEW.md is refused: SEInterviewRecordMissing.
WARNING The generation stopped on SESpecGenerationRecordRefused.
```

## Propose a change as a delta

[UC-F4-11](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md)
proposes a change to the specifications as a delta: items added, modified and removed against the living pages. The
`change` commands work only when `specs.change-format` is `delta` in `harness.yaml`, and they exit with 1 otherwise.

- `hscaffold spec change new <ticket>` creates the change folder of a ticket, with its proposal.
- `hscaffold spec change check <ticket>` checks the proposal against the living pages.
- `hscaffold spec change merge <ticket>` merges the proposal into the living pages. `--dry-run` shows what it would
  write and writes nothing. `--yes` merges without asking.
- `hscaffold spec change archive <ticket>` archives the merged proposal of the ticket.

`--folder <path>` names the folder of the specifications, for every command but `archive`. The ticket is an ID such as
`T2.13`.

> **In a terminal:** `merge` asks before it writes, unless `--yes` is given.

The sample does not set `specs.change-format`, so `new` stops with its message and exits with 1. `check`, `merge` and
`archive` stop in the same way.

```console
$ hscaffold spec change new T2.13
ERROR The key specs.change-format is not delta.
The key specs.change-format is not delta in harness.yaml.
Set specs.change-format to delta in harness.yaml.
```

## Specify existing code from the code

[UC-F4-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)
brings code written before its specification under the specifications, one owner at a time. The `retro` commands run in
this order:

- `hscaffold spec retro inventory` lists the routes, models, jobs and other items found in the source files, for one
  owner or every owner. `--json` prints the inventory as JSON.
- `hscaffold spec retro skeleton --owner <owner>` writes the coverage page of an owner, with one empty row per inventory
  item.
- `hscaffold spec retro new <kind> --title "<title>"` creates a page drawn from the code, with its next free ID.
  `--owner` names the owner of the code, and `--facts <file>` names the file of the facts the page is drawn from.
- `hscaffold spec retro check` checks that the coverage pages cover every item of the inventory. `--summary` prints one
  line per owner.

Each command takes `--folder <path>` to name the folder of the specifications.

On the sample, the source has no inventory item yet, so `inventory --json` prints an empty array. The owner `F4` has no
folder, so `skeleton` stops with an error. `check` prints nothing with or without `--summary`, and `new` creates the
decision `D2` from the code.

```console
$ hscaffold spec retro inventory --json
[]
```
```console
$ hscaffold spec retro skeleton --owner F4
ERROR The owner F4 has no folder in docs/specs.
The owner 'F4' has no folder in docs/specs. The known owners are unowned.
Use one of the known owners.
```
```console
$ hscaffold spec retro check
```
```console
$ hscaffold spec retro check --summary
```
```console
$ hscaffold spec retro new d --title Greeting
D2 docs/specs/06-decisions/d2-greeting.md
```

## Gate the code a change adds

[UC-F4-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md)
refuses code that a change adds without a specification page. Run `hscaffold spec retro gate`, with the files to gate
after it. With no file, it gates the files the change adds, compared with the Git reference of `--base <ref>`. It never
fails on code the change leaves alone. It exits with 1 when code has no specification, and with 2 when the gate could
not run.

`--base <ref>` names the Git reference the change is compared with. `--folder <path>` names the folder of the
specifications.

On the sample, the gate is compared with `HEAD`. A Python file that no scanner reads is reported as skipped, and the
command exits with 0.

```console
$ hscaffold spec retro gate --base HEAD src/demo/greeting.py
SKIP  src/demo/greeting.py  no scanner for this file
```

## Collect the findings of a retro-spec run

[UC-F4-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)
collects the findings of an agent run that specified the code. Run `hscaffold spec retro findings <journal>...` with the
JSON journals of the agents. It writes one findings page for the run: the probable bugs, the facts that could not be
sourced, the open questions and what the reviewer left.

`--date <date>` names the date of the page, `YYYY-MM-DD`, and today is used when it is omitted. `--out <file>` names the
file to write, and the page of the date is used when it is omitted. `--folder <path>` names the folder of the
specifications.

On the sample, a journal that cannot be read stops the run with exit 2, and no page is written.

```console
$ hscaffold spec retro findings missing.json
Skipped missing.json: it cannot be read as UTF-8 text.
ERROR Cannot read <project>/missing.json: FileNotFoundError.
WARNING A journal cannot be read.
ERROR No journal can be used.
No journal can be used.
Give at least one journal that holds reports.
```
