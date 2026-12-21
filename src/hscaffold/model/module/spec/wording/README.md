<p align="center">
  <h1 align="center">🔤 <code>model/spec/wording/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The wording catalogue of the specification checks</b>: the <b>section</b> <b>spec-wording</b> of <b>app.yaml</b>, read
  into one <b>Pydantic model</b> that <b>refuses</b> a bad field, says <b>which field</b> is wrong and <b>what it must be</b>,
  and holds <b>no default</b>, because every word the checks use is data the project writes.
</p>

> [!NOTE]
> **Status:** T3.33 writes the model `WordingCatalog` and its exceptions, under [`catalog/`](catalog/). The module that reads
> the section for the checks is [`module/spec/`](../).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The wording checks of a change (UC-F4-08) read the words a requirement must use, the words that must not be left in a page,
the vague words, and the quality words that need a measure and a target. None of them is written in Python: they are the
`spec-wording` section of `conf/app.yaml`, so that a project changes its vocabulary without a change to the engine
(D47). This folder holds the model that reads that section, and refuses a section that would make a check meaningless.

The model is a file of the `model/` layer of the engine (D54), so it imports only `hscaffold.model` and
`hscaffold.core.exception`, and never logs. The layout is in
[the repository layout](../../../../../../docs/specs/03-technical/repository-layout.md).

| Delivers | Specification |
| --- | --- |
| Check the wording and terminology of a change, with the words of the project | [UC-F4-08](../../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md) |
| A quality requirement gives its measure and its target, from the quality words | [BR-F4-09](../../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md) |
| The project's answers are data, and the engine asks when in doubt | [D47](../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |

## 💼 Business logic

- **A requirement is written with its own words.** The `requirement-words` must not be empty and must hold no word twice,
  ignoring case, so that a check always has a word to look for and never counts one word twice
  ([UC-F4-08](../../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)).
- **A quality requirement gives a measure and a target.** The `quality-words` are the words that need one. Their list is
  read as data, so a project adds a quality word without a change to the code
  ([BR-F4-09](../../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)).
- **A vague word is named, not guessed.** The `vague-words` are listed in the project's own section, so that a check
  reports only the words the project calls vague, and changes no sentence on its own
  ([D47](../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- **No placeholder is left in a page.** The `placeholders` are the words that must not survive in a finished page.
- **A word list never repeats a word.** A list that names a word twice is refused, so that a report never flags one breach
  twice and a project sees its own duplicate at once (UC-F4-08, E2).
- **The engine ships no vocabulary.** No field has a default. The values are data of `app.yaml`, written by the project
  (D47), so a missing field is refused rather than filled in silently.

## ⚙️ How it works

```mermaid
flowchart LR
    yaml[spec-wording section of app.yaml] --> model[WordingCatalog]
    model --> kinds{requirement-kinds: distinct letters a to z?}
    model --> words{word lists: distinct, one line each?}
    model --> heads{statement and scenario headings on one line?}
    model --> length{statement-length-words at least 1?}
    kinds -- no --> err[SE exception naming the field]
    words -- no --> err
    heads -- no --> err
    length -- no --> err
    kinds -- yes --> ok[Frozen WordingCatalog]
    words -- yes --> ok
    heads -- yes --> ok
    length -- yes --> ok
```

1. **The section is read.** [`WordingCatalog`](catalog/catalog.py) takes the nine keys of the section, written in kebab-case
   (D38). The model forbids any other key, and freezes once every field is valid. Each key is read by its alias, so
   `requirement-words` in the file is the field `requirement_words` in the code.
2. **The kinds are checked.** `requirement-kinds` is a non-empty list of distinct kind codes, each made only of the letters
   `a` to `z` (`KIND_PATTERN`). The codes are stripped and kept in the order given. A refusal raises
   `SEWordingCatalogInvalidKinds`.
3. **The headings are checked.** `statement-heading` is a non-empty string on a single line, stripped. `scenario-headings`
   is a non-empty list of distinct non-empty strings, each on one line. A refusal raises
   `SEWordingCatalogInvalidStatementHeading` or `SEWordingCatalogInvalidScenarioHeadings`.
4. **The bodies are checked.** `empty-bodies` is a list of distinct non-empty single lines, and it may be empty. A refusal
   raises `SEWordingCatalogInvalidEmptyBodies`.
5. **The word lists are checked.** One validator serves `requirement-words`, `placeholders`, `vague-words` and
   `quality-words`. Each is a list of single lines, stripped, and no word may appear twice when case is ignored.
   `requirement-words` must also be non-empty. A refusal raises `SEWordingCatalogInvalidWords`, which names the field.
6. **The length is checked.** `statement-length-words` is an integer of at least `STATEMENT_LENGTH_WORDS_MIN`, which is
   `1`. A boolean is refused, because Python reads it as an integer, with `SEWordingCatalogInvalidLength`.

### The fields

Every field has a rule, and none has a default: a section that leaves one out is refused with the exception of that field.

| Key | Field | Rule |
| --- | --- | --- |
| `requirement-kinds` | `requirement_kinds` | A non-empty list of distinct kind codes, made only of the letters `a` to `z` |
| `statement-heading` | `statement_heading` | A non-empty level-two heading on one line, stripped |
| `scenario-headings` | `scenario_headings` | A non-empty list of distinct non-empty headings, each on one line |
| `empty-bodies` | `empty_bodies` | A list of distinct non-empty single lines, which may be empty |
| `requirement-words` | `requirement_words` | A non-empty list of single lines, with no word twice, ignoring case |
| `placeholders` | `placeholders` | A list of single lines, with no word twice, ignoring case |
| `vague-words` | `vague_words` | A list of single lines, with no word twice, ignoring case |
| `quality-words` | `quality_words` | A list of single lines, with no word twice, ignoring case |
| `statement-length-words` | `statement_length_words` | An integer of at least `1`, not a boolean |

The model forbids extra keys, and `validate_default` is on, so a default would be checked too. The class constants are
`STATEMENT_LENGTH_WORDS_MIN`, `1`, and `KIND_PATTERN`, the letters `a` to `z`.

### The exceptions

[`wording_catalog_exceptions.py`](catalog/exception/wording_catalog_exceptions.py) holds the base
`SEInvalidWordingCatalogException`, which derives from `SEInvalidModelException`, and one exception per field, each named
after it: `SEWordingCatalogInvalidEmptyBodies`, `SEWordingCatalogInvalidKinds`, `SEWordingCatalogInvalidLength`,
`SEWordingCatalogInvalidScenarioHeadings`, `SEWordingCatalogInvalidStatementHeading` and `SEWordingCatalogInvalidWords`.
Each message names the field, the value it got, and what it must be. The `exception/__init__.py` file re-exports them.

## 🕸️ Code graph

![graphify graph of wording](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left out:
each node is a module, a class, a function or a method, each colour a community of code that works together, and a dashed
edge a link graphify inferred rather than read. Its most connected nodes are `WordingCatalog` (9 edges) and
`SEInvalidWordingCatalogException` (9), the model and the base of its exceptions, then the six field exceptions (3 each).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec/wording
```

## 📁 Structure

```text
wording/
├── __init__.py                              # The package of the wording catalogue model
└── catalog/
    ├── __init__.py                          # The package of the catalogue model
    ├── catalog.py                           # WordingCatalog: the spec-wording section of app.yaml, validated field by field
    └── exception/
        ├── __init__.py                      # Re-exports the exceptions, sorted
        └── wording_catalog_exceptions.py    # The base and one exception per field
```

## 🧪 Testing

```bash
uv run pytest tests/model/module/spec/wording -n 2
```

## 📖 Related documentation

- [UC-F4-08, check the wording and terminology of a change](../../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)
- [BR-F4-09, a quality requirement gives its measure and its target](../../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)
- [D47, v2 keeps today's behaviour and asks when in doubt](../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [The repository layout](../../../../../../docs/specs/03-technical/repository-layout.md)
- [`model/module/spec/`](../), the README of the folder above, which lists its other sub-folders
