<p align="center">
  <h1 align="center">🧩 <code>core/skill/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="YAML" src="https://img.shields.io/badge/data-YAML-CB171E?logo=yaml&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The reader of the harness commands</b>: it reads the <b>harness-commands</b> section of <code>app.yaml</code>, validates
  each command and gives the <b>list of commands</b> with their skill names, so that every AI coding tool gets the same list.
</p>

> [!NOTE]
> **Status:** the reader, its errors and the shipped list of seventeen commands exist, built by ticket T6.13. The
> reader of the skill templates of the neutral agent pack (`SkillPackFile`) exists beside it. The skill files of the AI
> coding tools are written from the list by `engine/`, and checked by [`engine/skill/`](../../engine/skill/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder reads the catalogue of the harness commands from [`conf/app.yaml`](../../conf/app.yaml), the section
`harness-commands`, and turns it into the validated model of [`model/core/skill/`](../../model/core/skill/README.md). It
sits in the `core` layer of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md), beside
[`core/config/`](../config/README.md), which reads `app.yaml` one section at a time. The check of the skill files that
comes after it is in [`engine/skill/`](../../engine/skill/README.md).

| Delivers | Specification |
| --- | --- |
| One list of the commands a person runs, read from one section of the configuration | [REQ-T13-10](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) |
| The commands are skills of each AI coding tool, by decision | [D40](../../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md) |
| The skills of the neutral agent pack are read from their templates and rendered for each AI tool | [REQ-T05-15](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md) |

## 💼 Business logic

- **The list is written once.** The commands and their summaries are read from `conf/app.yaml`, so a command added or renamed
  is changed in one place, and every AI coding tool follows ([D40](../../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)).
- **The skills are read from their templates.** Each skill of the neutral agent pack is a folder of
  `conf/templates/skill/` named after the skill, holding a `SKILL.md` file, so a skill is written once and rendered for
  every AI coding tool ([REQ-T05-15](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)).
- **A skill's name is its folder.** A skill file whose front matter names another skill is refused, so the skill a person
  finds is the one whose folder they open.
- **A broken list stops, with its reason.** A missing section, a section that is not a list, or a command that does not
  validate raises `SESkillCatalogInvalid`, which names the section and the file, so no skill is written from a half-read list
  ([REQ-T13-10](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
- **The shipped list is the default.** Without a file given, the reader reads the `app.yaml` shipped with the engine, so the
  check and the writer see the same commands.

## ⚙️ How it works

```mermaid
flowchart LR
    app[(conf/app.yaml<br/>harness-commands)] -->|section| file[AppConfigFile]
    file -->|list| reader[HarnessCommandCatalogFile]
    reader -->|validate| catalog[HarnessCommandCatalog]
    reader -->|invalid| error[SESkillCatalogInvalid]
    catalog -->|person commands| skills[Skill files of each AI tool]
```

1. **The section is fetched.** [`HarnessCommandCatalogFile`](catalog/catalog.py) asks [`AppConfigFile`](../config/app/file.py)
   for the `harness-commands` section (`SECTION`), one section at a time.
2. **The list is validated.** A section that is a list is passed to `HarnessCommandCatalog`, which validates each command
   and the uniqueness of the names ([`model/core/skill/`](../../model/core/skill/README.md)).
3. **Any failure is one error.** A missing section, a section that is not a list, or an invalid command is re-raised as
   `SESkillCatalogInvalid` from [`exception/skill_errors.py`](exception/skill_errors.py), with the cause kept.
4. **The commands are listed.** The person commands are the ones of kind `person`: each becomes a skill file of each AI
   coding tool, and the terminal commands (`init`, `adopt`, `install`) are only listed for the terminal.

### The skills of the neutral pack

[`SkillPackFile`](pack/pack.py) reads the skills of the neutral agent pack, each from the file `SKILL.md` of its folder in
the skill templates. Its `names()` gives the sorted names of the folders that hold such a file, and `read()` gives the
validated `SkillDefinition` of each, in that order, once. The front matter of a file holds its `name`, its `description`
and an optional `side-effects` flag, and the text after it is the body. A skill whose name is not its folder's name is
refused with `SESkillPackInvalid`, and a file that cannot be read with `SESkillPackUnreadable`.

### The list of commands

The section holds one entry per command, with its `name`, its `words`, its `arguments`, its `kind`, its `confirms` flag
and its `summary`. The seventeen commands it ships are:

| Kind | Commands |
| --- | --- |
| `person` | `tickets-open`, `tickets-plan`, `tickets-approve`, `tickets-run`, `board-show`, `board-create`, `board-publish`, `board-branches`, `board-prune`, `board-release`, `claim-take`, `claim-handover`, `claim-release`, `claim-idle` |
| `terminal` | `init`, `adopt`, `install` |

A `person` command is written as one skill template per command, in
[`conf/templates/adapter/ai/command/`](../../conf/templates/adapter/ai/command/), and the `terminal` commands get none.

## 🕸️ Code graph

![graphify graph of skill](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/core/skill
```

## 📁 Structure

```text
src/hscaffold/core/skill/
├── __init__.py
├── catalog/
│   └── catalog.py          # HarnessCommandCatalogFile: reads and validates the harness-commands section
├── exception/
│   ├── __init__.py         # Re-exports the errors
│   └── skill_errors.py     # SESkillError and SESkillCatalogInvalid
└── pack/
    └── pack.py             # SkillPackFile: reads the skill templates of the neutral agent pack
```

## 📖 Related documentation

- [`model/core/skill/`, the models of the commands and of the skills](../../model/core/skill/README.md).
- [`core/agent/`, the reader of the agents of the same pack](../agent/README.md).
- [REQ-T05-15, the neutral agent pack is rendered into every adapter](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md).
- [`engine/skill/`, the check of the skill files](../../engine/skill/README.md).
- [`core/config/`, the reader of `app.yaml`](../config/README.md).
- [REQ-T13-10, every harness command is a skill of each AI coding tool](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md).
- [D40, every harness command is a skill](../../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
