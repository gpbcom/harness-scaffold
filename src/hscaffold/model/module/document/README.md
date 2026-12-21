<p align="center">
  <h1 align="center">🧱 <code>model/module/document/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The document models</b> hold the shape of the <b>document icon list</b>: one entry is an icon of one meaning with its
  words, and the list is a catalogue in which each name and each icon is used once. They only validate, and they never
  log, so a bad list is refused before any document is written with it.
</p>

> [!NOTE]
> **Status:** built by T5.30, with the icon entry, its group enum, the catalogue and their exceptions. Nothing else is
> planned for this folder.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder is the `document` part of the `model/module/` layer of the `hscaffold` package. It is the bottom of the
layers that the document module of [`module/document/`](../../../module/document/README.md) uses, below the module and
above nothing but [`core/exception`](../../../core/exception/README.md). The layout is set by the
[repository layout](../../../../../docs/specs/03-technical/repository-layout.md), and the icon list is specified in
[REQ-T07-09](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md).

It is used by [`module/document/`](../../../module/document/README.md), which reads the list from `app.yaml` and checks
it through these models. Nothing else imports it, and it imports only `hscaffold.model` and `hscaffold.core.exception`
([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).

| Delivers | Specification |
| --- | --- |
| One entry of the list: a kebab-case name, a group, one icon and its words | [REQ-T07-09](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list), [D53](../../../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) |
| The whole list, with each name and each icon used once | [REQ-T07-09](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list) |

## 💼 Business logic

- **An icon has one meaning.** Each entry names one meaning, and a group says what kind of meaning it is: a state, a
  kind of item, a section or a way of navigating. So the same icon never stands for two things in two documents
  ([D53](../../../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)).
- **An icon is a symbol.** It holds no ASCII letter, no digit and no space, so a reader sees a symbol and its words
  are written beside it, not inside it.
- **Each name and each icon is used once.** Two entries never share a name, and two never share an icon, so a template
  that names one icon gets exactly one meaning.
- **A word is written once per entry.** The words of an entry are distinct and none is empty. The first word is the
  one written by default, so a badge shows a word the reader knows.
- **A bad entry is refused by name.** The error names the field and the value, so the person fixes the list in
  `app.yaml` rather than guessing.

## ⚙️ How it works

```mermaid
classDiagram
    class DocumentIconCatalog {
        +List~DocumentIcon~ icons
    }
    class DocumentIcon {
        +str name
        +DocumentIconGroup group
        +str icon
        +List~str~ words
    }
    class DocumentIconGroup {
        <<enumeration>>
        STATE
        KIND
        SECTION
        NAVIGATION
    }
    DocumentIconCatalog "1" --> "*" DocumentIcon
    DocumentIcon --> DocumentIconGroup
```

1. **An entry is checked field by field.** `DocumentIcon` in [`icon/icon.py`](icon/icon.py) has a validator per field:
   `validate_name` accepts only a kebab-case string that matches `NAME_PATTERN`, `validate_group` accepts a
   [`DocumentIconGroup`](icon/enums.py) or its value, `validate_icon` accepts a non-empty symbol with no ASCII letter,
   no digit and no space, and `validate_words` accepts a non-empty list of distinct, non-empty strings. Each refusal
   raises its own exception from [`icon/exception/`](icon/exception/document_icon_exceptions.py).
2. **The list is checked as a whole.** `DocumentIconCatalog` in [`catalog/catalog.py`](catalog/catalog.py) refuses an
   empty list, then, after the fields, `validate_unique` refuses a name or an icon that an earlier entry already uses,
   through the exceptions of [`catalog/exception/`](catalog/exception/document_icon_catalog_exceptions.py).
3. **The models are frozen.** Both use `extra="forbid"` and `frozen=True`, so an entry read from the file cannot change
   after it is checked, and an unknown key is refused.
4. **Nothing is logged here.** A refusal is raised, and the module that caught it logs it once at `ERROR` before it
   raises its own error ([`module/document/`](../../../module/document/README.md)).

## 🕸️ Code graph

![graphify graph of model/module/document](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `DocumentIcon` (9 edges),
`SEInvalidDocumentIconException` (7), `DocumentIconCatalog` (6), `SEInvalidDocumentIconCatalogException` (6) and
`DocumentIconGroup` (6): the entry and its catalogue, with the two roots of their exceptions.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/document
```

## 📁 Structure

```text
document/
├── __init__.py                       # Package marker, no code
├── icon/
│   ├── icon.py                       # DocumentIcon: one entry, with its four field validators
│   ├── enums.py                      # DocumentIconGroup: state, kind, section, navigation
│   └── exception/
│       └── document_icon_exceptions.py   # SEInvalidDocumentIconException and its field errors
└── catalog/
    ├── catalog.py                    # DocumentIconCatalog: the whole list, unique names and icons
    └── exception/
        └── document_icon_catalog_exceptions.py   # Its root and its duplicate and empty errors
```

## ✅ Testing

```bash
uv run pytest tests/model/module/document -n 2
```

## 📖 Related documentation

- [REQ-T07-09, every generated document takes its icons from one list](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)
- [D53, one rich icon list for every specification and ticket document](../../../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)
- [The document module that uses these models](../../../module/document/README.md)

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
