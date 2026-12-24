<p align="center">
  <h1 align="center">🧭 <code>model/engine/orchestrator/pack/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of a workflow pack</b>: a versioned, provider-neutral list of <b>steps</b> that says how a ticket runs.
  A pack names no provider, tool or model, and <b>refuses</b> any order of steps that would take a control away from
  the person.
</p>

> [!NOTE]
> **Status:** T5.15 adds the models of a workflow pack: `WorkflowPack`, its `WorkflowStep` and the `StepKind` values the
> engine knows, with their exceptions. The shipped `default` pack is in `conf/app.yaml` (`workflow-pack`), and the run
> that executes a pack is in [`engine/orchestrator/pack/`](../../../../engine/orchestrator/pack/). The
> `orchestrator.workflow` key of `harness.yaml` names the pack a project's tickets run.
> T5.17 adds `PackWordFinding` (`finding/`), one occurrence of a provider, AI coding tool or model word found in a pack,
> with its exceptions. The check that finds them is in [`engine/orchestrator/pack/check/`](../../../../engine/orchestrator/pack/check/).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

A workflow pack is the data that tells the engine which steps a ticket goes through: run an agent, run a fixed command,
run a gate, stop for the person, integrate the hand-offs, commit and publish. The pack is data, so a team can choose
or write one without touching the engine's code ([D43](../../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)).
This folder holds the models that read and check a pack. It sits in the `model` layer, the bottom of the layers, below
`engine`, `extension`, `core` and the rest. It imports only the models of `model/extension/` (the agent, tier, tool and
capability enums, the engine range and the reasoning levels) and `core/exception`, and never logs. The run of a pack,
which reads these models, is in `engine/orchestrator/pack/`.

| Delivers | Specification |
| --- | --- |
| A versioned workflow pack that the engine runs | [REQ-T06-14](../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md) |
| Choosing the workflow pack of a ticket | [UC-F5-12](../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) |

## 💼 Business logic

- **No pack removes a control of the person (BR-F5-12).** Whatever pack a team writes, the ticket still stops for the
  approval of its plan, waits for the start rule, runs the project's checks, stops for the person's code review and
  makes one commit. `WorkflowPack` refuses an order of steps that would drop one of these, and names the step to add.
  See [`pack.py`](pack.py).
- **A pack names no provider, tool or model (BR-F5-13).** A step asks for an agent kind, a tier, a reasoning level and
  the capabilities its AI tool must offer, never for a named product. Which AI tool runs a step is the `routing` of the
  project's configuration, read by the adapters ([`core/config/`](../../../../core/config/README.md)). The check of the packs
  refuses a word of that kind, and each word it finds is a `PackWordFinding`, with its pack, line and word.
- **Unknown keys are refused.** A typo in a pack is an error, not a silent default, so a pack says exactly what it does.
- **A step that runs no agent sets no agent field.** A `run-gate` step holding a `tier` or a list of `tools` is refused,
  because such a field would do nothing and would suggest that it does.

## ⚙️ How it works

```mermaid
classDiagram
    direction LR
    class WorkflowPack {
        +name str
        +version str
        +engine str
        +steps List~WorkflowStep~
        +engine_range() EngineRange
        +kinds() List~StepKind~
    }
    class WorkflowStep {
        +name str
        +kind StepKind
        +agent_kind AgentKind
        +tier AgentTier
        +reasoning ReasoningLevel
        +tools List~AgentTool~
        +capabilities List~AdapterCapability~
        +lenses List~ReviewLens~
        +review_lenses() List~ReviewLens~
    }
    class ReviewLens {
        <<enumeration>>
        specifications
        tests
        security
        performance
        readability
    }
    class StepKind {
        <<enumeration>>
        run-agent
        run-command
        integrate-handoffs
        run-gate
        stop-for-person
        commit-and-publish
    }
    class PackWordFinding {
        +pack str
        +line int
        +word str
    }
    class SEInvalidWorkflowPackException
    class SEInvalidWorkflowStepException
    class SEWorkflowStepInvalidLenses
    class SEWorkflowStepFieldMisplaced
    WorkflowPack *-- WorkflowStep
    WorkflowStep --> StepKind
    WorkflowStep --> ReviewLens
    WorkflowPack ..> SEInvalidWorkflowPackException : raises
    WorkflowStep ..> SEInvalidWorkflowStepException : raises
    WorkflowStep ..> SEWorkflowStepInvalidLenses : raises
    WorkflowStep ..> SEWorkflowStepFieldMisplaced : raises
```

1. **The kinds of step are fixed.** [`enums.py`](enums.py) lists the six `StepKind` values the engine knows, each
   kebab-case, and the five `ReviewLens` values a review looks through (specifications, tests, security, performance
   and readability). A step of any other kind is refused before the pack is built.
2. **A step is checked field by field.** `WorkflowStep` ([`step/step.py`](step/step.py)) reads its name in kebab-case,
   its kind, and each optional field: the agent kind, tier, reasoning, turn, agent and round limits, the timeout, the
   tests-first mark, the tools, the capabilities and the lenses. Each limit is an integer of at least its minimum, a boolean is
   refused for a number, and `None` takes the default. Each failure raises its own `SEWorkflowStepInvalid...` exception.
3. **A step of another kind holds no agent field.** `validate_step` refuses a field of `AGENT_FIELDS` set on a step
   whose kind is not `run-agent`, with `SEWorkflowStepFieldMisplaced`.
4. **Lenses belong to a reviewer only.** The optional `lenses` key lists the `ReviewLens` values a review runs, each
   given once, or `SEWorkflowStepInvalidLenses` names the list to write. It is allowed only on a `run-agent` step whose
   agent kind is `reviewer`; any other step that sets it is refused by `validate_step` with
   `SEWorkflowStepFieldMisplaced`. An absent or empty `lenses` means the specifications lens alone, which is the single
   review of the shipped `default` pack. `review_lenses()` returns the lenses a review runs, that default included, so
   the engine never reads an empty list. An empty `lenses` is left out of a dump, so a pack written without lenses
   stays unchanged (D47).
5. **A pack is checked as a whole.** `WorkflowPack` ([`pack.py`](pack.py)) reads its name, its version and its engine
   range (through `EngineRange` of [`extension/registry/`](../../../extension/registry/)), then its steps, which must be
   a non-empty list.
6. **The names are unique.** No two steps share a name, or `SEWorkflowPackDuplicateStep` names the one that repeats.
7. **The controls are kept by the order of the steps and by the tools.** `validate_pack` checks, in this order:
   - **Read-only controls:** a step of an agent in `READ_ONLY_CONTROLS` (the planner and the reviewer) takes none of
     the `WRITE_TOOLS` (edit, write and shell), or the pack would remove the plan's approval or the project's checks;
   - the last step is the one and only `commit-and-publish`, so a ticket makes one commit;
   - the step before the last is `stop-for-person`, the person's code review;
   - a `stop-for-person` step comes after the last planner step and before the first work step, the approval of the
     plan;
   - a `run-gate` step comes before the first work step, the start rule;
   - a `run-gate` step comes between the last work step that changes the project and the code review, the project's
     checks.

   A work step is an `integrate-handoffs` or `run-command` step, or a `run-agent` step of any agent but the planner.
   A `run-agent` step of an agent in `UNGATED_KINDS` (planner, reviewer, explainer) needs no gate after it only when it
   takes no write tool, so the shipped `default` pack reviews and explains the work after its last gate. Each refusal
   raises `SEWorkflowPackRemovesControl`, which names the step to add.
8. **The engine range is read, never run.** `engine_range()` returns the `EngineRange` of the pack, so that the engine can
   refuse a pack built for another engine version.
9. **A finding names one word of a pack.** `PackWordFinding` ([`finding/finding.py`](finding/finding.py)) is a frozen
   model of three fields: the name of the pack (`pack`), the line the word is on, counted from 1 (`line`, at least
   `LINE_MIN`), and the word (`word`), stored in lower case. A blank pack name or word, and a line that is a boolean, not
   an integer or below 1, is refused with `SEPackWordFindingInvalidPack`, `SEPackWordFindingInvalidWord` or
   `SEPackWordFindingInvalidLine`. The check of [`engine/orchestrator/pack/check/`](../../../../engine/orchestrator/pack/check/)
   builds one for each occurrence it finds. The model never logs.

## 🕸️ Code graph

![graphify graph of pack](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/engine/orchestrator/pack
```

## 📁 Structure

```text
pack/
├── __init__.py             # Empty: the package holds no re-export
├── enums.py                # StepKind, the kinds of step the engine knows, and ReviewLens, the review lenses
├── pack.py                 # WorkflowPack, a versioned pack and its order checks
├── exception/              # The errors of a workflow pack
│   ├── __init__.py         # Re-exports the pack's exceptions in a sorted __all__
│   └── workflow_pack_exceptions.py  # SEInvalidWorkflowPackException and its family
├── finding/                # One word of a provider, AI coding tool or model found in a pack
│   ├── finding.py          # PackWordFinding: the pack, the line and the word of one occurrence
│   └── exception/          # The errors of a finding
│       ├── __init__.py     # Re-exports the finding's exceptions in a sorted __all__
│       └── pack_word_finding_exceptions.py  # SEInvalidPackWordFindingException and its family
└── step/                   # One step of a pack
    ├── __init__.py         # Empty: the package holds no re-export
    ├── step.py             # WorkflowStep, one step and its agent fields
    └── exception/          # The errors of a workflow step
        ├── __init__.py     # Re-exports the step's exceptions in a sorted __all__
        └── workflow_step_exceptions.py  # SEInvalidWorkflowStepException and its family
```

## ✅ Testing

The tests of this folder mirror it under `tests/model/engine/orchestrator/pack/`. Run them with:

```bash
uv run pytest tests/model/engine/orchestrator/pack -n 2
```

## 📖 Related documentation

- [REQ-T06-14](../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md),
  the requirement these models deliver.
- [BR-F5-12](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md),
  no pack removes a control of the person.
- [BR-F5-13](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md),
  a pack names no provider, tool or model.
- [UC-F5-12](../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md),
  choosing the pack of a ticket.
- [D43](../../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), workflows as
  provider-neutral data, and [D47](../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md),
  v2 keeps today's behaviour and asks when in doubt.
- [`core/config/`](../../../../core/config/README.md), the `orchestrator` section whose `workflow` key names a pack.
- [REQ-T05-09, packs and agent instructions are provider-neutral](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md),
  the requirement the finding serves.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
