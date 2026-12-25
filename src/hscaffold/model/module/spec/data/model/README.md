<p align="center">
  <h1 align="center">🧱 <code>model/module/spec/data/model/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  <b>The data model of a project, as data</b>: the <b>Pydantic models</b> of a drafted <b>draft</b>, its <b>entities</b>,
  their <b>fields</b> and <b>relations</b>, and the two <b>enums</b> of the review and the storage gate. Every model
  validates its fields and raises a named exception, and none of them logs.
</p>

> [!NOTE]
> **Status:** the models of the drafted data model are written in this folder. Their steps, which draft, review and
> write the model, are in [`module/spec/data/model/`](../../../../../module/spec/data/model/README.md). Nothing here
> reads or writes a file.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🧩 The models](#-the-models)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder is the `model` layer of the data model drafted from the personas and the entities
([UC-F11-09](../../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)).
The steps of [`module/spec/data/model/`](../../../../../module/spec/data/model/README.md) read and build these
models. They import only the other models of the engine and the exception roots, never a step above them.

| Delivers | Specification |
| --- | --- |
| The entities of a draft, with their fields, relations, states, invariants and questions | [UC-F11-09](../../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) |
| The verdict of the person on one entity | [BR-F11-03](../../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) |
| The state of the storage gate | [BR-F11-09](../../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md) |

## 💼 Business logic

- **A draft is unique by name** ([UC-F11-09](../../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)).
  No two entities of a draft share a name, ignoring case, and no two fields of an entity share a name, ignoring case.
 
- **A proposal stays a proposal until the person chooses** ([BR-F11-03](../../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
  An entity the record does not name is marked `known` as `false`, a proposal to add.
- **The gate has four states** ([BR-F11-09](../../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)).
  `lifted`, `not-applicable`, `open` and `waiting`, as the gate of the steps reads them.

## ⚙️ How it works

```mermaid
classDiagram
    class DataModelDraft {
        entities: List~DataEntity~
    }
    class DataEntity {
        name
        fields: List~DataField~
        relations: List~DataRelation~
        states, invariants, questions
        known
    }
    class DataField {
        name, type
        required = true
        rule = None
    }
    class DataRelation {
        target
        description = None
    }
    DataModelDraft "1" *-- "many" DataEntity
    DataEntity "1" *-- "many" DataField
    DataEntity "1" *-- "many" DataRelation
```

1. **The draft.** [`draft/draft.py`](draft/draft.py) holds the entities of one draft, and refuses two with the same name.
2. **The entity.** [`entity/entity.py`](entity/entity.py) holds one entity. Its lists default to empty, its `known` flag
   defaults to `true`, and its `field` method finds a field by name, ignoring case.
3. **The field.** [`field/field.py`](field/field.py) holds one field, with its type and whether it must hold a value.
4. **The relation.** [`relation/relation.py`](relation/relation.py) holds one relation to another entity, by the name
   of its target.
5. **The page section.** [`section/section.py`](section/section.py) holds one section of an entity page: its heading
   and its body lines, kept as written, a blank line included. `DataModelPages.sections` gives one `PageSection` for each
   section of an entity page, Fields, Relations and Lifecycle.
6. **The enums.** [`enums.py`](enums.py) holds `EntityVerdict` (`approved`, `changed`, `rejected`) and
   `StorageGateState` (`lifted`, `not-applicable`, `open`, `waiting`).
7. **The exceptions.** Each model raises the exceptions of its own folder, under one base class each.

## 🧩 The models

Every model forbids extra keys, is frozen, validates its defaults, and reads and writes its keys in kebab-case (D38).

| Model | Field | Default | Exception raised when invalid |
| --- | --- | --- | --- |
| `DataModelDraft` | `entities` | `[]` | `SEDataModelDraftInvalidEntities`; two entities with one name raise `SEDataModelDraftDuplicateEntity` |
| `DataEntity` | `name` | required | `SEDataEntityInvalidName` |
| `DataEntity` | `fields` | `[]` | `SEDataEntityInvalidFields`; two fields with one name raise `SEDataEntityDuplicateField` |
| `DataEntity` | `relations` | `[]` | `SEDataEntityInvalidRelations` |
| `DataEntity` | `states` | `[]` | `SEDataEntityInvalidStates` |
| `DataEntity` | `invariants` | `[]` | `SEDataEntityInvalidInvariants` |
| `DataEntity` | `questions` | `[]` | `SEDataEntityInvalidQuestions` |
| `DataEntity` | `known` | `true` | `SEDataEntityInvalidKnown` |
| `DataField` | `name` | required | `SEDataFieldInvalidName` |
| `DataField` | `type` | required | `SEDataFieldInvalidType` |
| `DataField` | `required` | `true` | `SEDataFieldInvalidRequired` |
| `DataField` | `rule` | `None` | `SEDataFieldInvalidRule` |
| `DataRelation` | `target` | required | `SEDataRelationInvalidTarget` |
| `DataRelation` | `description` | `None` | `SEDataRelationInvalidDescription` |
| `PageSection` | `heading` | required | `SEPageSectionInvalidHeading` |
| `PageSection` | `lines` | required | `SEPageSectionInvalidLines`; a list that is empty is refused |

Text fields are stripped, and an empty text is refused. A list of text refuses an empty item. The exception base
classes are `SEInvalidDataModelDraftException`, `SEInvalidDataEntityException`, `SEInvalidDataFieldException` and
`SEInvalidDataRelationException` and `SEInvalidPageSectionException`, each a model exception
([`exception`](draft/exception/__init__.py) folders of each model).

## 🕸️ Code graph

![graphify graph of model](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec/data/model
```

## 📁 Structure

```text
model/module/spec/data/model/
├── __init__.py
├── enums.py            # EntityVerdict and StorageGateState
├── draft/              # DataModelDraft and its exceptions
├── entity/             # DataEntity and its exceptions
├── field/              # DataField and its exceptions
├── relation/           # DataRelation and its exceptions
└── section/            # PageSection: one section of an entity page, with its exception/
```

## 📖 Related documentation

- [UC-F11-09 Draft the data model from the personas and the entities](../../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)
- [BR-F11-09 Storage is asked once personas and entities are confirmed](../../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)
- [The steps of the data model](../../../../../module/spec/data/model/README.md)

<p align="center">
  <sub>Part of <a href="../../../../../../../README.md">Harness-Scaffold</a>.</sub>
</p>
