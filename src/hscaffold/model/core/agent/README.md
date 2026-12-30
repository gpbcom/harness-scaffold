<p align="center">
  <h1 align="center">🧩 <code>model/core/agent/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The neutral agent pack</b>: each agent of the harness described once, by its <b>kind</b>, its <b>tier</b> and its
  <b>tools</b>, as <b>validated Pydantic models</b> that every AI coding tool renders in its own format.
</p>

> [!NOTE]
> **Status:** the definition of one agent, the pack of one agent per kind and their exceptions exist. The reader of the
> pack is [`core/agent/`](../../../core/agent/README.md). The rendering into each AI tool's files comes with the adapters
> of [T5](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the data of the agents, and nothing else: a model never reads a file, never logs and never starts an
agent. It sits in the `model` layer of the [repository layout](../../../../../docs/specs/03-technical/repository-layout.md),
so it imports only `hscaffold.model` and `hscaffold.core.exception`, and the enums of the AI runs it needs
([`model/extension/adapter/ai/run/enums.py`](../../extension/adapter/ai/run/enums.py)). The reader of the pack, which
reads the `agent-pack` section of `app.yaml` and the instructions beside it, is in [`core/agent/`](../../../core/agent/README.md).

| Delivers | Specification |
| --- | --- |
| Every agent is written once, and each AI tool renders it from the same pack | [REQ-T05-15](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md) |
| Each kind of agent runs on its own capability tier | [BR-F5-10](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| The generated files follow each vendor's published practice | [REQ-T13-13](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) |
| The agent templates and their data live in one `conf/` folder | [D56](../../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) |

## 💼 Business logic

- **One definition per kind of agent.** An agent is a planner, a coder, a reviewer and so on. Each kind is described once
  in the pack, so a change to the reviewer reaches every AI tool at the next rendering
  ([REQ-T05-15](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)).
- **A kind is defined once in a pack.** A pack holding two definitions of one kind is refused, so the agent a person gets
  is never chosen by accident.
- **Each kind runs on its tier.** Every definition states its `tier` (`light`, `mid` or `strong`), so mechanical work is
  not paid for at the price of planning, and planning is not done on the cheapest tier
  ([BR-F5-10](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
- **Planners and reviewers only read.** A kind of agent that plans or reviews may only use the reading and searching
  tools, so a review never changes the code it judges.
- **A person knows when to call an agent.** The description says what the agent does, then, in a later sentence, when to
  use it, starting with `Use when`, and it is at most 1536 characters long.

## ⚙️ How it works

```mermaid
classDiagram
    class AgentPack {
        +name str
        +agents List~AgentDefinition~
        +kinds List~AgentKind~
        +agent(kind) AgentDefinition
        +replaced_by(other) AgentPack
    }
    class AgentDefinition {
        +kind AgentKind
        +description str
        +tier AgentTier
        +tools List~AgentTool~
        +handoff str
        +instructions str
        +is_read_only bool
    }
    class AgentKind {
        <<enumeration>>
    }
    AgentPack "1" *-- "many" AgentDefinition
    AgentDefinition --> AgentKind
    AgentDefinition --> AgentTier
    AgentDefinition --> AgentTool
```

1. **Each definition is validated on its own.** [`AgentDefinition`](definition/definition.py) checks its `kind`, its
   `description` (at most `DESCRIPTION_MAX` characters, with a sentence starting with `Use when`), its `tier`, its
   `tools`, its `handoff` and its `instructions`. A `None` for the tools becomes the empty list, and a tool named twice is
   refused.
2. **A reading kind is checked against its tools.** The model validator of `AgentDefinition` refuses a planner or a
   reviewer that lists a tool outside `READING_TOOLS`, with `SEAgentDefinitionWritingTools`.
3. **The pack holds the definitions.** [`AgentPack`](pack/pack.py) checks that its `name` is in kebab-case (`NAME_PATTERN`),
   that `agents` is a list of definitions or mappings, and that each kind appears once.
4. **The pack is read by kind.** `AgentPack.agent(kind)` gives the definition of one kind, or `None`, and `kinds` lists
   the kinds in order. `replaced_by(other)` keeps this pack's name and order, and takes the definitions `other` holds
   for the same kinds, so a pack installed from elsewhere can override the shipped one.
5. **Each error names its field.** The exceptions of [`definition/exception/`](definition/exception/agent_definition_exceptions.py)
   and [`pack/exception/`](pack/exception/agent_pack_exceptions.py) extend `SEInvalidModelException`, so a caller can catch the
   family, or one field.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
src/hscaffold/model/core/agent/
├── __init__.py
├── definition/                           # One agent of the pack
│   ├── definition.py                     # AgentDefinition: kind, description, tier, tools, handoff, instructions
│   └── exception/                        # The definition's exceptions
└── pack/                                 # The set of agents, one per kind
    ├── pack.py                           # AgentPack: name, agents, lookup by kind, replacement
    └── exception/                        # The pack's exceptions
```

## 📖 Related documentation

- [REQ-T05-15, the neutral agent pack is rendered into every adapter](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md).
- [REQ-T13-13, the generated files follow the vendor's published practice](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md).
- [BR-F5-10, each agent kind runs on its tier](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- [D56, the engine's data and templates in one conf folder](../../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).
- [`core/agent/`, the reader of the pack](../../../core/agent/README.md).
- [`model/core/skill/`, the skills of the same pack](../skill/README.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
