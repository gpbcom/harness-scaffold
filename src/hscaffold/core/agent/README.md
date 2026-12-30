<p align="center">
  <h1 align="center">🧩 <code>core/agent/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="YAML" src="https://img.shields.io/badge/data-YAML-CB171E?logo=yaml&logoColor=white">
  <img alt="Markdown" src="https://img.shields.io/badge/instructions-Markdown-083FA1?logo=markdown&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The reader of the agent pack</b>: it reads the <b>agent-pack</b> section of <code>app.yaml</code> with the instructions
  beside it, or a pack installed from Git, and gives one validated <b>agent pack</b> that every AI coding tool renders.
</p>

> [!NOTE]
> **Status:** the reader of the shipped pack, the reader of a pack folder installed from Git, the parser of one agent
> from its Markdown file and their errors exist. The adapters that render the pack into each AI tool's files come with
> [T5](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md). The models it fills are in
> [`model/core/agent/`](../../model/core/agent/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder turns the agents of the harness into the validated models of
[`model/core/agent/`](../../model/core/agent/README.md). It sits in the `core` layer of the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md), beside [`core/config/`](../config/README.md),
which reads `app.yaml` one section at a time, and [`core/skill/`](../skill/README.md), which reads the skills of the same
pack. It is used by the engine's adapters, which render the pack for each AI coding tool.

| Delivers | Specification |
| --- | --- |
| The agents are read from one section of the configuration, with their instructions beside it | [REQ-T05-15](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md) |
| The generated files follow each vendor's published practice | [REQ-T13-13](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) |
| The agent templates and their data live in one `conf/` folder | [D56](../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) |

## 💼 Business logic

- **The shipped pack is the default.** Without a file given, the reader reads the `app.yaml` shipped with the engine, so
  the rendering and the checks see the same agents ([REQ-T05-15](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)).
- **The instructions are written once.** An agent's instructions are its Markdown file in the agent templates, not a value of
  the section, so a long text is edited in one file, and the section stays short.
- **A broken pack stops, with its reason.** A missing section, an unknown kind, a missing body file or an invalid
  definition raises an error that names the section or the file, so no AI tool is given a half-read pack
  ([D56](../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
- **A pack from Git is read the same way.** A pack installed from Git is a folder whose name is its pack name, with an
  `agent` folder of Markdown files, each named after a kind. Each file's front matter holds the description, tier, tools
  and handoff, and the text after it holds the instructions. A file named after no kind is left out, with a warning.

## ⚙️ How it works

```mermaid
flowchart LR
    app[(conf/app.yaml<br/>agent-pack)] -->|section| file[AppConfigFile]
    bodies[(conf/templates/agent<br/>one Markdown file per kind)] -->|instructions| reader[AgentPackFile]
    file -->|kinds| reader
    git[(pack folder from Git<br/>agent folder)] -->|read_folder| reader
    reader -->|validate| pack[AgentPack]
    reader -->|invalid| error[SEAgentPackError family]
```

1. **The section is read once.** [`AgentPackFile`](pack/pack.py) asks [`AppConfigFile`](../config/app/file.py) for the
   `agent-pack` section (`SECTION`), and keeps the pack in its cache after the first `read()`.
2. **The section is checked.** It must be a mapping of exactly `name` and `kinds`, and `kinds` a mapping of one entry per
   kind. An entry that already carries `kind` or `instructions` is refused, because those come from the reader.
3. **The instructions are loaded.** For each kind, `_body()` reads the file `<kind>.md` of the agent templates, in UTF-8.
   A missing or unreadable file raises `SEAgentPackBodyMissing`.
4. **The definitions are validated.** Each entry is passed to `AgentDefinition` with its body, and the list is passed to
   `AgentPack`. Any refusal is re-raised as `SEAgentPackSectionInvalid`, with the cause kept.
5. **A pack from Git is parsed.** `read_folder(folder)` reads each `agent/<kind>.md` of the folder, and `parse(kind, text)`
   reads its YAML front matter between two `---` lines, then its instructions. An invalid text raises
   `SEAgentPackFileInvalid`, and an unreadable folder `SEAgentPackFileUnreadable`.
6. **Each error names its field.** The exceptions of [`exception/agent_pack_errors.py`](exception/agent_pack_errors.py)
   share the base `SEAgentPackError`, so a caller can catch the family, or one case.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
src/hscaffold/core/agent/
├── __init__.py
├── exception/
│   ├── __init__.py         # Re-exports the errors
│   └── agent_pack_errors.py # SEAgentPackError and its five families
└── pack/
    └── pack.py             # AgentPackFile: reads the section, the instructions and the packs from Git
```

## 📖 Related documentation

- [REQ-T05-15, the neutral agent pack is rendered into every adapter](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md).
- [REQ-T13-13, the generated files follow the vendor's published practice](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md).
- [D56, the engine's data and templates in one conf folder](../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).
- [`model/core/agent/`, the models of the pack](../../model/core/agent/README.md).
- [`core/skill/`, the reader of the skills of the pack](../skill/README.md).
- [`core/config/`, the reader of `app.yaml`](../config/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
