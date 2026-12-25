<p align="center">
  <h1 align="center">🧩 <code>engine/skill/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The check of the command skills</b>: it finds each <b>person command</b> of the harness that is missing as a skill of an
  AI coding tool, or whose skill does not run it, and reports one sentence per problem. It <b>writes nothing</b>.
</p>

> [!NOTE]
> **Status:** `CommandSkillCheck` exists, built by ticket T6.13. It is **not yet called by `hscaffold doctor`**: the doctor
> report does not show these problems until that is wired.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds one class, `CommandSkillCheck`, of the `engine` layer of the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md). It uses the lookup of the adapters, the
catalogue read by [`core/skill/`](../../core/skill/README.md) and the models of [`model/core/skill/`](../../model/core/skill/README.md),
and it is the check that REQ-T13-10 asks for: every person command is a skill of each AI coding tool that the project
chose.

| Delivers | Specification |
| --- | --- |
| Each command a person runs is a skill of each chosen AI coding tool, and the skill runs the command | [REQ-T13-10](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) |
| The settings and skills of the tools are checked, not only written | [REQ-T13-07](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md) |
| A person's command is a skill, a terminal command is not | [D40](../../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md) |

## 💼 Business logic

- **No command is missing from a tool.** A person who runs `/board-publish` in a tool the project uses finds it there, because
  the check names each missing skill ([REQ-T13-10](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
- **A skill must run its command.** A skill file that exists but does not contain the command line of its command, such as
  `hscaffold ticket run`, is reported too, since it would run nothing ([D40](../../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)).
- **A tool with no form for the commands is a gap, not an error.** A tool that offers neither skills nor custom commands has
  nothing to check. Its gap is stated once, by the tool's `lacks()`, which says that the person runs the commands in a terminal
  instead, so the check does not report it twice.
- **The check never changes a file.** It reads the project and the person's home folder, and reports what it finds.

## ⚙️ How it works

```mermaid
flowchart LR
    config[HarnessConfig] -->|scopes and tools| lookup[AdapterLookup]
    lookup -->|each tool with a form| tool[AiToolAdapter]
    catalog[HarnessCommandCatalogFile] -->|person commands| check[CommandSkillCheck]
    tool -->|command_paths| check
    check -->|read each skill file| files[(skill files)]
    check -->|one sentence per problem| report[sorted problems]
```

1. **The commands are read once.** [`CommandSkillCheck`](check.py) reads the person commands from the shipped catalogue on
   first use, through [`HarnessCommandCatalogFile`](../../core/skill/catalog/catalog.py), or uses the catalogue it was given.
2. **The tools are walked.** For each scope and each AI coding tool of the configuration, found by
   [`AdapterLookup`](../../extension/adapter/lookup/lookup.py), a tool with no command form is skipped with a debug line.
3. **The folder is found.** `_root` starts from the project folder, or from the tool's global root below the home folder for the
   global scope.
4. **Each skill file is read.** For each command, every path of [`command_paths`](../../extension/adapter/ai/tool.py) must be
   a file that contains the command line `hscaffold <words>`. A missing file, or a file that cannot be read as UTF-8, is a problem.
5. **The problems are reported.** The problems are sorted and logged as warnings, and returned as a list of sentences. An empty
   list means a clean folder.

## 🕸️ Code graph

![graphify graph of skill](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/engine/skill
```

## 📁 Structure

```text
src/hscaffold/engine/skill/
├── __init__.py          # The package
└── check.py             # CommandSkillCheck: the problems of the command skills of each AI coding tool
```

## 📖 Related documentation

- [`core/skill/`, the reader of the catalogue](../../core/skill/README.md).
- [`model/core/skill/`, the models of the commands](../../model/core/skill/README.md).
- [`extension/adapter/ai/`, the AI coding tools and their skill paths](../../extension/adapter/ai/tool.py).
- [REQ-T13-10, every harness command is a skill of each AI coding tool](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md).
- [REQ-T13-07, the settings and hooks are checked](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md).
- [D40, every harness command is a skill](../../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
