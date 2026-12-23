<p align="center">
  <h1 align="center">🖼️ <code>module/document/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The document module</b> gives every specification and ticket document the <b>same icons</b>, read from one list in
  <code>app.yaml</code>, so that a state, a kind of item or a section looks the same in every file the engine writes.
  It fills the placeholders of a template, matches a heading by its words whatever its icon, and writes the legend of
  the list.
</p>

> [!NOTE]
> **Status:** built by T5.30, with the icon list, its legend, the placeholders and the heading comparison. The module has no command of its own: the document writers call it. The specification pages and indexes, the ticket documents (`TICKET.md`, `PLAN.md`, `PROGRESS.md`) and the rule pages are already wired to it. Still to come: the review notes, the timings and the efficiency report, with T5.09 and T5.12.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [⚙️ Configuration](#️-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder is the `document` module of the `hscaffold` package, the engine of Harness-Scaffold. It sits in the
[`module/`](../README.md) layer, below [`command/`](../../command/README.md) and above
[`engine/`](../../engine/README.md), [`extension/`](../../extension/README.md), [`core/`](../../core/README.md) and
[`model/`](../../model/README.md) ([D54](../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
It reads the list through [`AppConfigFile`](../../core/config/app/file.py) and uses the Pydantic models of
[`model/module/document/`](../../model/module/document/README.md), which hold the shape of an entry and of the list.

It is used by every module that writes a Markdown document for a person or an agent: the specification pages, the
ticket documents and the rule pages. Those modules call its classes; no command calls it directly.

| Delivers | Specification |
| --- | --- |
| One icon list for every document the engine writes: one icon per kind of item, section and state, with one meaning each | [REQ-T07-09](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md), [D53](../../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) |
| The legend of the list, written where a template asks for it | [REQ-T07-09](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list) |
| A heading found by its words, not by its icon | [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |
| The files an AI coding tool loads stay plain text under their byte budget | [BR-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) |

## 💼 Business logic

- **One icon, one meaning, everywhere.** A state such as `done` or `running`, a kind of item or a section has one icon
  in the list, and every document shows that icon for it. A reader learns the list once and reads every document
  ([REQ-T07-09](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md),
  [D53](../../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)).
- **The list is read from one place.** The entries live in the `document-icons` section of
  [`conf/app.yaml`](../../conf/app.yaml) that the engine ships, so the icons are changed in that one file. A project does
  not edit it. The terminal's personal `icons` setting is never read, so two people with different settings get the
  same documents.
- **A refused list stops the writer.** A missing section, an entry that is not kebab-case, an icon with a letter, a
  digit or a space, a word repeated in one entry, or an icon or name used twice, raises an error that names the entry,
  so a document is never written with a wrong icon.
- **A heading is compared by its words.** Two headings are the same when their words are the same, whatever their icons,
  so a heading whose icon changed is still found. This is what D47 asks: the behaviour of today is kept, and a doubtful
  case is asked rather than guessed.
- **Files that an AI coding tool loads stay plain.** The icons are written in the specification and ticket documents,
  not in the instruction and rule files every session loads. Those files stay plain text, so they stay under the byte
  budget of [BR-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).

## ⚙️ How it works

```mermaid
flowchart LR
    writer[Document writer] --> icons[DocumentIcons]
    icons --> config[(app.yaml, document-icons)]
    icons --> catalog[DocumentIconCatalog]
    icons --> legend[DocumentIconLegend]
    writer --> heading[DocumentHeading]
    icons -. refused .-> errors[SEDocumentError family]
```

1. **The list is read once.** `DocumentIcons.catalog()` reads the `icons` list of the `document-icons` section through
   [`AppConfigFile`](../../core/config/app/file.py), validates each entry as a
   [`DocumentIcon`](../../model/module/document/icon/icon.py) and the whole list as a
   [`DocumentIconCatalog`](../../model/module/document/catalog/catalog.py), then keeps it for the rest of the run, in
   [`icon/icon.py`](icon/icon.py).
2. **A name gives its icon and its words.** `icon(name)`, `word(name)` and `badge(name, word)` look the entry up by its
   name. `badge` refuses a word that the entry does not have, and `heading(level, name, text)` writes a Markdown
   heading with the icon in front.
3. **A template is filled.** `fill(text)` replaces three kinds of placeholder in one pass: `{{icon:<name>}}` by the
   icon, `{{badge:<name>}}` or `{{badge:<name>:<word>}}` by the icon and a word, and `{{legend:icon}}` by the legend.
   Any other text is left as it is.
4. **The legend is written from the list.** [`DocumentIconLegend`](legend/legend.py) writes one table per group that has
   entries, in the order States, Kinds of item, Sections and Navigation, each row giving the icon and its words.
5. **A heading is matched by its words.** [`DocumentHeading`](heading/heading.py) first drops every HTML anchor tag
   (`<a ...>` and `</a>`), then drops the leading tokens that hold no letter or digit, which are the icons, and keeps the
   `#` run. Two headings with the same words are the same, so
   `same(left, right)` is true whatever their icons.
6. **A refusal is one of the errors.** Every error of [`exception/document_errors.py`](exception/document_errors.py)
   derives from `SEDocumentError`. A list that cannot be read raises `SEDocumentIconListUnreadable`, an entry or the
   whole list that is refused raises `SEDocumentIconListInvalid`, and a name or a word that is unknown raises
   `SEDocumentIconUnknown` or `SEDocumentIconWordUnknown`. Each is logged at `ERROR` before it is raised.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `DocumentIcons` (16 edges),
`SEDocumentError` (7), `DocumentHeading` (5) and `DocumentIconLegend` (5), the icon list being the centre of the module.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/document
```

## 📁 Structure

```text
document/
├── __init__.py                 # Package marker, no code
├── icon/
│   └── icon.py                 # DocumentIcons: read the list, give icons, words, badges and filled texts
├── legend/
│   └── legend.py               # DocumentIconLegend: the legend tables of the list
├── heading/
│   └── heading.py              # DocumentHeading: compare headings by their words
└── exception/
    └── document_errors.py      # SEDocumentError and its four families
```

## ⚙️ Configuration

The list is the `document-icons` section of [`conf/app.yaml`](../../conf/app.yaml), with one `icons` list. Each entry
has four keys:

| Key | Holds |
| --- | --- |
| `name` | A kebab-case name of one meaning, such as `in-review` |
| `group` | One of `state`, `kind`, `section` or `navigation` |
| `icon` | One symbol, with no ASCII letter, no digit and no space |
| `words` | The words that go with the icon, the first one written by default |

## ✅ Testing

```bash
uv run pytest tests/module/document -n 2
```

## 📖 Related documentation

- [REQ-T07-09, every generated document takes its icons from one list](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)
- [D53, one rich icon list for every specification and ticket document](../../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)
- [D47, v2 keeps today's behaviour and asks when in doubt](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [BR-F7-02, what every session loads stays under its byte budget](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
- [The model of the document module](../../model/module/document/README.md)

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
