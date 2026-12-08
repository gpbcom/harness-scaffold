<p align="center">
  <h1 align="center">🧾 <code>models/setup/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the setup summary</b>: one <b>Pydantic model</b> for what <code>init</code> will write, the files of
  each source and the <b>clashes</b> between sources, which the person confirms before <b>anything is written</b>.
</p>

> [!NOTE]
> **Status:** T2.06 writes the models of the setup summary, with their enums and their exceptions. T2.09 adds the models
> of the setup state, `SetupState` and `SetupStep`, which record each step of an interrupted setup. The code that builds
> the summary from the answers, and the screen that shows it, come with the tickets that use them. The summary is
> specified by [UC-F1-06](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md),
> [S-F1-03](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md) and
> [BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Before `hscaffold init` writes a single file, the person sees everything it will write: the answers, the files grouped
by the source that writes them, the files that two sources claim, and the warnings. This folder holds the models of
that summary. They describe the screen's content and check it, and they never write a file or log a line.

| Folder | Entity | What it holds |
| --- | --- | --- |
| [`summaries/`](summaries/) | `SetupSummary` | The whole summary: the folder, the answers, the groups, the clashes, the skipped choices and the warnings |
| [`summaries/file_groups/`](summaries/file_groups/) | `SummaryFileGroup` | The files one source will write, with the kind of the source and the step that chose it |
| [`summaries/clashes/`](summaries/clashes/) | `SummaryClash` | A file that two sources claim, with the sources and the steps that chose them |

[`summaries/enums.py`](summaries/enums.py) holds the three enums the summary uses: `SummaryChoice`, the answer to the
confirmation question, `SummaryGroupKind`, the kind of a source, and `SummaryStep`, the wizard step that chose a source.

The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| The summary of everything the setup will write, shown before the confirmation | [UC-F1-06](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md) |
| The content of the summary screen: the answers, the files by source, the clashes and the warnings | [S-F1-03](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md) |
| Nothing is written before the summary is confirmed | [BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md) |

## 💼 Business logic

- **The person sees every file before it is written.** The summary lists each file, grouped by the pack, the AI tool,
  the module or the harness that writes it, so that a person can confirm, change an answer or cancel
  ([UC-F1-06](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)).
- **Nothing is written before the confirmation** ([BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
  The models only describe what would be written. They hold no path to write to and no method that writes.
- **A file claimed twice is shown, not silently overwritten.** A `SummaryClash` names the path, the sources that claim
  it and the steps that chose them. The person returns to the step that chose them, so the clash is resolved at its
  source and not by a guess.
- **A path is always relative to the project.** A summary refuses an absolute path, a backslash or a `..` in any path
  it holds, so that no file can be written outside the project folder.
- **A group of files is one source.** A `SummaryFileGroup` refuses a repeated path, because a file is written once
  for one source.

The rules each model enforces:

| Model | Refuses |
| --- | --- |
| `SetupSummary` | An empty `folder`; an `answers` that is no mapping or holds an empty key or value; a `groups`, `clashes`, `skipped` or `warnings` that is no list; an empty `skipped` or `warnings` item |
| `SummaryFileGroup` | A `kind` that is no `SummaryGroupKind`; an empty `source`; a `step` that is no `SummaryStep`; a `paths` that is no list, holds an absolute, backslashed or `..` path, or repeats one |
| `SummaryClash` | An empty `path` or one that is no relative POSIX path; fewer than two distinct `sources`; an empty `steps` list, a value that is no `SummaryStep`, or a repeated step |

A `None` for a list is read as an empty list, so a summary with no group, clash or warning needs no placeholder.

The answer to the confirmation question is one of the `SummaryChoice` values: `yes` writes the files, `edit` goes back
to change an answer, and `no` stops without writing anything.

## ⚙️ How it works

The summary is one tree. `SetupSummary` holds a list of `SummaryFileGroup` and a list of `SummaryClash`, and each of
them refers to the enums of the `summaries/` folder.

```mermaid
classDiagram
    direction TB
    class SetupSummary {
        +folder str
        +answers Dict
        +groups List
        +clashes List
        +skipped List
        +warnings List
        +file_count int
        +folders List
        +is_clashing bool
    }
    class SummaryFileGroup {
        +kind SummaryGroupKind
        +source str
        +step SummaryStep
        +paths List
    }
    class SummaryClash {
        +path str
        +sources List
        +steps List
    }
    class SummaryChoice {
        <<enumeration>>
        EDIT
        NO
        YES
    }
    class SummaryGroupKind {
        <<enumeration>>
        AI_TOOL
        HARNESS
        MODULE
        SKELETON
    }
    class SummaryStep {
        <<enumeration>>
        AI_TOOLS
        GIT
        LANGUAGES
        MODULES
        PROJECT
        PROJECT_MANAGEMENT
    }
    SetupSummary *-- SummaryFileGroup
    SetupSummary *-- SummaryClash
    SummaryFileGroup --> SummaryGroupKind
    SummaryFileGroup --> SummaryStep
    SummaryClash --> SummaryStep
```

The mechanism, in the order it runs:

1. **Each field is checked by its own validator.** A `@field_validator` named `validate_<field>` runs with `mode="before"`
   on the raw input. It strips the strings, refuses a value of the wrong type and raises its model's own exception,
   for example `SESummaryClashInvalidPath` for `path` ([`summaries/clashes/`](summaries/clashes/),
   [`summaries/file_groups/`](summaries/file_groups/) and [`summaries/summary.py`](summaries/summary.py)).
2. **The paths are checked as POSIX paths.** `SummaryFileGroup` and `SummaryClash` both use `PurePosixPath` to refuse
   a path that starts with `/`, holds a backslash or a `..` part. The same rule applies to every path, so a clash and a
   group agree on what a file is.
3. **A clash names where it came from.** `SummaryClash` takes at least two distinct sources, in the order they claimed
   the path, and at least one distinct step, in the order of those sources. That order is what lets the person go back
   to the step that chose each source.
4. **The summary derives its counts.** `file_count` sums the paths of the groups, `folders` lists the sorted distinct
   parents of those paths, with `.` for a file at the root, and `is_clashing` tells whether any clash exists.
5. **The models never log and never write.** They raise, and the code that builds the summary logs the error at
   `ERROR` before it exits ([D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).
   They import only `hscaffold.models` and `hscaffold.exceptions`, and no `@classmethod` is written.

The enums sit in [`summaries/enums.py`](summaries/enums.py), each a `StrEnum` marked `@unique`, and their values are
kebab-case ([D38](../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md)), such as `ai-tool` and
`project-management`.

### The setup state

`setup.json` records where an interrupted setup stopped. [`SetupState`](states/state.py) holds the hash of `harness.yaml`
the setup began with, the version of the engine that wrote it, and its list of [`SetupStep`](steps/step.py)s. Each step
has an `id` made of a kind and, for a kind that runs several times, a name after a colon, such as `module:python`. Its
`order` runs from 1, and no two steps share an id or an order.

```mermaid
classDiagram
    class SetupState {
        config-hash: str
        engine-version: str
        steps: List~SetupStep~
        with_step(step) SetupState
        steps_to_run() List~SetupStep~
        is_complete() bool
    }
    class SetupStep {
        id: str
        title: str
        order: int
        state: SetupStepState
        files: List~str~
        started-at: datetime
        ended-at: datetime
        reason: str
        needs_run() bool
        as_running(at) SetupStep
    }
    class SetupStepKind {
        <<enumeration>>
        ci
        git-init
        harness
        module
        skeleton
        verify
    }
    class SetupStepState {
        <<enumeration>>
        pending
        running
        done
        skipped
        failed
    }
    SetupState "1" *-- "1..*" SetupStep
    SetupStep --> SetupStepState
    SetupStep --> SetupStepKind : kind of id
```

The lifecycle of a step is `pending`, then `running`, then `done`, `skipped` or `failed`. `needs_run()` is true for
`pending`, `running` and `failed`, so a step that stopped is run again, and `done` or `skipped` is kept. A `skipped` step
carries the reason it was left out. The `as_pending()`, `as_running()`, `as_done()`, `as_failed()` and `as_skipped()`
methods return a new step, with its times and reason set, and the model never changes in place (`frozen=True`). The
kinds are `ci`, `git-init`, `harness`, `module`, `skeleton` and `verify`.

`SetupState` checks the hash with the `sha256:` prefix and 64 lowercase hexadecimal characters, and it refuses an empty
`steps` list. Its keys are kebab-case ([D38](../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md)),
and it forbids any key it does not know. The file is read and written by [`SetupStateFile`](../../modules/setup/states/state_file.py),
which sorts the steps by `order`, and it writes a file like this:

```json
{
  "config-hash": "sha256:0000000000000000000000000000000000000000000000000000000000000000",
  "engine-version": "0.1.0",
  "steps": [
    {
      "files": ["harness.yaml"],
      "id": "harness",
      "order": 1,
      "started-at": "2026-12-08T10:00:00Z",
      "ended-at": "2026-12-08T10:00:01Z",
      "state": "done",
      "title": "Write the harness files"
    },
    {
      "files": ["src/app/main.py"],
      "id": "skeleton",
      "order": 2,
      "reason": "Already present with the same bytes.",
      "started-at": "2026-12-08T10:00:01Z",
      "ended-at": "2026-12-08T10:00:01Z",
      "state": "skipped",
      "title": "Write the language skeleton"
    }
  ]
}
```

The times are UTC, and `reason` is absent when it is empty. The file is removed at the end of a complete setup.

## 🕸️ Code graph

![Code graph of models/setup](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. The most connected nodes (the god nodes) are listed in
[`.graphify/GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md). Redraw both with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/setup
```

## 📁 Structure

```text
setup/
├── __init__.py                       # Package marker, no code
├── summaries/                        # SetupSummary, the summary shown before anything is written
│   ├── __init__.py                   # Package marker, no code
│   ├── enums.py                      # SummaryChoice, SummaryGroupKind and SummaryStep
│   ├── summary.py                    # SetupSummary, the whole summary and its counts
│   ├── clashes/                      # SummaryClash, a file claimed by two sources
│   │   ├── summary_clash.py          # The path, the sources and the steps of a clash
│   │   └── exceptions/               # The errors of a clash, grouped by model
│   ├── file_groups/                  # SummaryFileGroup, the files one source writes
│   │   ├── summary_file_group.py     # The kind, the source, the step and the paths
│   │   └── exceptions/               # The errors of a file group, grouped by model
│   └── exceptions/                   # The errors of the summary, grouped by model
├── states/                           # SetupState, the content of .hscaffold/setup.json
│   ├── state.py                      # The config hash, the engine version and the steps
│   └── exceptions/                   # The errors of a state, grouped by model
├── steps/                            # SetupStep, one step of the setup, and its kinds and states
│   ├── enums.py                      # SetupStepKind and SetupStepState
│   ├── step.py                       # The id, title, order, state, files and times of a step
│   └── exceptions/                   # The errors of a step, grouped by model
├── check_results/                    # The results of the setup checks
├── language_choices/                 # The language choices of the setup
├── wizard_answers/                   # The answers of the wizard
```

## 📖 Related documentation

- [`src/hscaffold/models/README.md`](../README.md): the models layer, which this folder is part of.
- [`src/hscaffold/models/config/README.md`](../config/README.md): the models of `harness.yaml`, which the summary previews.
- [`src/hscaffold/modules/setup/README.md`](../../modules/setup/README.md): the logic that reads and writes the setup state.
- [BR-F1-05](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [E-F1-02](../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) and [UC-F1-09](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md): the rule, the entity and the use case the setup state serves.
- [`src/hscaffold/exceptions/README.md`](../../exceptions/README.md): the roots every error derives from.
- [UC-F1-06](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md),
  [S-F1-03](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md) and
  [BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): the use case, the screen and the rule the summary serves.
- [Repository layout](../../../../docs/specs/03-technical/repository-layout.md): where the package sits in the engine.
