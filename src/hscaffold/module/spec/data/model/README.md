<p align="center">
  <h1 align="center">🧩 <code>module/spec/data/model/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  <b>The data model of a project</b>: the steps that draft the <b>entities, fields, relations, states and invariants</b>
  of a project from its confirmed personas and entities, have the person approve them, and check them against the
  entity pages and the code afterwards. Storage is <b>held back</b> until the personas and the entities are confirmed,
  and the check only <b>asks</b>, never refuses.
</p>

> [!NOTE]
> **Status:** the storage gate, the drafting flow, the review, the record, the pages and the data model check are
> written in this folder. The README of the parent folders is written by ticket T3.11, not here. The models these
> steps use are described in
> [`model/module/spec/data/model/`](../../../../model/module/spec/data/model/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder is the `module` layer of the data model of a project. It is used by the interview of the requirements
([F11](../../../../../../docs/specs/02-functional/f11-requirements-interview/README.md)), which asks the storage topics
only once the personas and the entities are confirmed, and by the specifications check
([F4](../../../../../../docs/specs/02-functional/f04-specifications/README.md)), which asks where the entity pages
disagree with each other or with the code's models. Its Pydantic models and enums are in
`src/hscaffold/model/module/spec/data/model/`, the `model` layer of the same tree.

| Delivers | Specification |
| --- | --- |
| The storage gate, held until the personas and the entities are confirmed | [BR-F11-09](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md) |
| The drafting of the data model, from the personas and the entities | [UC-F11-09](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) |
| The data model check, which asks and never changes the exit code | [BR-F4-12](../../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) |
| The semantic checks never change the behaviour | [BR-F4-08](../../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) |

## 💼 Business logic

- **Storage is asked once the people and the things are known** ([BR-F11-09](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)).
  Storage chosen before the personas and the entities are known is chosen blind. The gate holds the two storage topics,
  `TT-34` and `TT-35`, until the person confirms the personas (`FT-06`) and the entities (`FT-11`) are complete. The
  person can always lift the gate, so the interview never refuses.
- **The person approves every entity** ([UC-F11-09](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)).
  An agent proposes the model, and nothing is written before the person approves, changes or rejects each entity. An
  approved entity is an answer of the person.
- **The data model is checked, but never enforced by refusal** ([BR-F4-12](../../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md),
  [BR-F4-08](../../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
  The check asks where the entity pages disagree with each other or with the code. It never changes the exit code, and
  a project with no entity page is not asked (D47,
  [D47](../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## ⚙️ How it works

```mermaid
flowchart TD
    gate[StorageGate] -->|complete| draft[DataModelDrafting]
    gate -->|ask storage now or wait| stop([Flow stops])
    draft --> agent["DataModelAgent: data-modeller, one-shot call"] --> review[DataModelReview]
    review -->|changed entities| redraft[DataModelDrafting once more]
    redraft --> review
    review --> record[DataModelRecord]
    record --> pages[DataModelPages]
    pages -->|refused| back[Record put back]
    check[DataModelCheck] -.->|asks only| pages
```

1. **The storage gate.** `StorageGate` reads the record. The gate is `WAITING` until both `FT-06` and `FT-11` are
   answered and the person's latest gate answer is `complete`. It is `LIFTED` when the person chose `ask-storage-now`,
   `NOT_APPLICABLE` when the record has no `FT-06` or `FT-11` topic, or when both are not applicable, and `OPEN` once
   both are confirmed. With only one of them not applicable the gate is `WAITING`. The
   confirmation question offers `complete`, `ask-storage-now` and wait, `complete` first, in
   [`gate/gate.py`](gate/gate.py).
2. **The confirmation.** `DataModelFlow._confirmed` asks the question only when the confirmation is the one missing. A
   `complete` answer is recorded with its date, and `ask-storage-now` lifts the gate. Either way the record is written
   back. Waiting writes nothing. See [`model.py`](model.py).
3. **The drafting.** `DataModelDrafting` gives the confirmed record to the agent, which drafts the entities with their
   fields, relations, states and invariants. A draft the person brings is only checked, not redrafted. The agent is
   `DataModelAgent`, built by [`agent/agent.py`](agent/agent.py). The headless implementation,
   [`agent/headless/headless.py`](agent/headless/headless.py), makes one one-shot call
   ([`OneShotAgent`](../../../../engine/orchestrator/run/agent/call/call.py)) per draft, of kind `data-modeller`: no tool, an
   empty throwaway folder, and a typed answer. The class keeps only its brief, its answer model and the guard that maps
   the call's errors to `SEDataModelAgentFailed`, and a changed file is refused (`SEAgentWriteRefused`) in that family.
   The draft is read by [`draft/draft.py`](draft/draft.py).
4. **The review.** `DataModelReview` shows each entity on the terminal and asks the person to approve, change or
   reject it ([`review/review.py`](review/review.py)). The entities marked `changed` are redrafted once; an entity
   already settled is not asked again, and a second change counts as a rejection.
5. **The record.** `DataModelRecord` writes one answer per approved entity into the data model topic of the record,
   before any page is written ([`record/record.py`](record/record.py)).
6. **The pages.** `DataModelPages` creates the page of each approved entity through the page creation of the
   specifications and fills its sections ([`page/page.py`](page/page.py)). `DataModelPages.sections` gives the sections
   of an entity as one `PageSection` each (Fields, Relations and Lifecycle), a heading and its lines, which the page
   is filled with ([`section/section.py`](../../../../model/module/spec/data/model/section/section.py)). If the creation is refused, the record is
   put back to its earlier state and `SEDataModelPageRefused` is raised.
7. **The check.** `DataModelSelection` picks the entity pages a change touches, and `DataModelCheck` compares them with
   each other and with the code's models, read through the language packs by `DataModelCode`. It only asks, and its
   questions are listed apart from the failures ([`check/check.py`](check/check.py), [`selection/selection.py`](selection/selection.py),
   [`code/code.py`](code/code.py)). The entity pages are read by [`table/table.py`](table/table.py).

## 🕸️ Code graph

![graphify graph of model](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec/data/model
```

## 📁 Structure

```text
module/spec/data/model/
├── __init__.py
├── model.py            # DataModelFlow: confirm, draft, review, record and pages
├── agent/              # DataModelAgent and its headless implementation
├── check/              # DataModelCheck: asks where the entity pages disagree
├── code/               # DataModelCode: the data models of the project's code
├── draft/              # DataModelDrafting: the agent's draft of the entities
├── exception/          # SEDataModelError and its families
├── gate/               # StorageGate: holds the storage topics
├── page/               # DataModelPages: the entity pages
├── record/             # DataModelRecord: the answers of the record
├── review/             # DataModelReview: the person's verdicts
├── selection/          # DataModelSelection: the pages a change touches
└── table/              # EntityTable: reads an entity page
```

## 📖 Related documentation

- [UC-F11-09 Draft the data model from the personas and the entities](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)
- [BR-F11-09 Storage is asked once personas and entities are confirmed](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)
- [BR-F4-12 The data model is enforced](../../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md)
- [BR-F4-08 The semantic checks ask, and never change the behaviour](../../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [The models of the data model](../../../../model/module/spec/data/model/README.md)

<p align="center">
  <sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>.</sub>
</p>
