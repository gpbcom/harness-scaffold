<p align="center">
  <h1 align="center">🧩 <code>model/core/skill/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The catalogue of the harness commands</b>: each command a person runs, as a <b>skill</b> of every AI coding tool
  they use, and each command that runs in a terminal only, described as <b>validated Pydantic models</b>.
</p>

> [!NOTE]
> **Status:** the models of the catalogue, its commands, their kinds and their exceptions exist, built by ticket T6.13.
> The skill definitions of the neutral agent pack (`SkillDefinition`) exist beside them.
> The catalogue is read by [`core/skill/`](../../../core/skill/README.md),
> and checked against the skill files by [`engine/skill/`](../../../engine/skill/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the data of the harness commands, and nothing else: a model never reads a file, never logs and never
runs a command. It sits in the `model` layer of the [repository layout](../../../../../docs/specs/03-technical/repository-layout.md),
so it imports only `hscaffold.model` and `hscaffold.core.exception`. The reader of the section that holds the catalogue
is in [`core/skill/`](../../../core/skill/README.md), and the check of the skill files in [`engine/skill/`](../../../engine/skill/README.md).

| Delivers | Specification |
| --- | --- |
| Every harness command a person runs is a skill of each AI coding tool, from one catalogue | [REQ-T13-10](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) |
| The decision behind it: a person's command is a skill, a terminal command is not | [D40](../../../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md) |
| Each skill of the neutral agent pack is rendered for every AI tool, with its side effects stated | [REQ-T05-15](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md) |

## 💼 Business logic

- **One catalogue of the commands.** A person types `/tickets-run` in the chat of their AI coding tool, or
  `hscaffold ticket run` in a terminal: both come from one list, so the two never drift apart
  ([D40](../../../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)).
- **A command is named once.** Each command has a kebab-case skill name, such as `tickets-approve`, and no two commands share
  one ([REQ-T13-10](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
- **Only the commands a person runs become skills.** A `terminal` command, such as `init` or `install`, runs before any skill
  exists, so it is listed for the terminal and never written as a skill.
- **A person command always has its words.** It must name the words that follow `hscaffold`, so that its skill can run
  the right command line.
- **A skill says whether it has side effects.** The `side-effects` flag, false by default, tells a person and an AI tool
  whether the skill changes anything outside the working copy, such as a push or a board card. A flag that is not a
  boolean is refused.
- **A skill is named and described for its tool.** Its kebab-case name is the name of its folder, and its description says
  what it does, then, in a later sentence, when to use it, starting with `Use when`, in at most 1536 characters
  ([REQ-T05-15](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)).

## ⚙️ How it works

```mermaid
classDiagram
    class HarnessCommandCatalog {
        +commands List~HarnessCommand~
        +person_commands() List~HarnessCommand~
        +terminal_commands() List~HarnessCommand~
        +find(name) HarnessCommand
    }
    class HarnessCommand {
        +name str
        +words List~str~
        +arguments str
        +kind CommandKind
        +confirms bool
        +needs_scheduler bool
        +summary str
        +line() str
    }
    class CommandKind {
        <<enumeration>>
        PERSON
        TERMINAL
    }
    class SkillDefinition {
        +name str
        +description str
        +side_effects bool
        +body str
    }
    HarnessCommandCatalog "1" *-- "many" HarnessCommand
    HarnessCommand --> CommandKind
```

1. **Each command is validated on its own.** [`HarnessCommand`](command/command.py) checks its kebab-case `name`, its lower-case
   `words`, its `kind`, its `confirms` flag and its one-sentence `summary`, and refuses a person command that has no words.
2. **The kind says who runs it.** [`CommandKind`](command/enums.py) is `person` or `terminal`, and only a `person` command
   gets a skill.
3. **The catalogue holds the list.** [`HarnessCommandCatalog`](catalog/catalog.py) validates the list, refuses two commands
   of one name, and gives the person commands or the terminal ones, in catalogue order.
4. **The line of a command is built, not written.** `HarnessCommand.line()` joins the console script name `hscaffold` to its
   words, so every skill runs the same command line that the terminal runs.
5. **The skill of the neutral pack is validated.** [`SkillDefinition`](definition/definition.py) checks its kebab-case
   `name`, its `description` with its `Use when` sentence, its `side_effects` flag and its non-empty `body`, the
   instructions read after the front matter of the skill file.
6. **Each error names its field.** The exceptions of [`command/exception/`](command/exception/harness_command_exceptions.py),
   [`catalog/exception/`](catalog/exception/harness_command_catalog_exceptions.py) and
   [`definition/exception/`](definition/exception/skill_definition_exceptions.py) all extend `SEInvalidModelException`,
   so a caller can catch the family, or one field.
7. **A command that needs a scheduler is marked.** The `needs-scheduler` key of a command, false by default, says that its
   skill is rendered only for a tool whose desktop profile names a scheduler (REQ-T13-10). The `board-schedule` skill of
   REQ-T13-12 is the one that carries it. [`HarnessCommand`](command/command.py) checks that the value is a boolean and
   refuses any other, as `SEHarnessCommandInvalidNeedsScheduler`. The adapter decides the rest: it leaves such a command out
   of its rendered commands when it names no scheduler, so a tool without a desktop scheduler gets no `board-schedule`
   file.

## 🕸️ Code graph

![graphify graph of skill](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/core/skill
```

## 📁 Structure

```text
src/hscaffold/model/core/skill/
├── __init__.py
├── catalog/                              # The catalogue of the commands
│   ├── catalog.py                        # HarnessCommandCatalog: the list, its names, person and terminal commands
│   └── exception/                        # The catalogue's exceptions
├── command/                              # One command of the harness
│   ├── command.py                        # HarnessCommand: its name, words, kind, confirmation, side effects and summary
│   ├── enums.py                          # CommandKind: person or terminal
│   └── exception/                        # The command's exceptions
└── definition/                           # One skill of the neutral agent pack
    ├── definition.py                     # SkillDefinition: name, description, side effects and body
    └── exception/                        # The definition's exceptions
```

## 📖 Related documentation

- [REQ-T05-15, the neutral agent pack is rendered into every adapter](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md).
- [REQ-T13-10, every harness command is a skill of each AI coding tool](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md).
- [D40, every harness command is a skill](../../../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md).
- [`core/skill/`, the reader of the catalogue](../../../core/skill/README.md).
- [`engine/skill/`, the check of the skill files](../../../engine/skill/README.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
