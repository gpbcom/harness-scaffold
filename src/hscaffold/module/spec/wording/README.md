<p align="center">
  <h1 align="center">🔤 <code>spec/wording/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  <b>The wording and measure checks</b> of the specifications: they read the pages and <b>ask</b> about the requirement
  words, the scenarios, the placeholders, the length of a statement, the vague words and the measure of a quality. They
  never change a page, and they never change the exit code.
</p>

> [!NOTE]
> **Status:** the checks, their settings and their selection are written and covered by their tests. They are not run by
> `hscaffold spec check` yet: the command does not read the wording settings of `harness.yaml` (`specs.wording` and
> `specs.checks`, both **Proposed**) nor the selection of the checks. Both wait for `SpecsConfig` and
> `command/spec/spec.py`, which the ticket `T3.37` holds. Until then, the checks run only where their classes are called.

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

This folder holds the two semantic checks of the specifications that concern wording. Both are subclasses of
`SemanticCheck` ([`semantic.py`](../check/semantic/semantic.py)): they propose clarification questions to the person,
and nothing else. The clarification flow of [`spec/clarification/`](../clarification/clarification.py) runs them, numbers their
findings and asks the person one question at a time.

- [`WordingCheck`](wording.py) applies [UC-F4-08](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md),
  the check of the wording and terminology of a change.
- [`MeasureCheck`](measure/measure.py) applies [BR-F4-09](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md),
  the measure of a quality requirement.
- [`WordingSelection`](selection/selection.py) gives the checks that a project switched on (UC-F4-08, A2).

The questions they raise are stored as [E-F4-06](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
clarification questions. The settings are read from the section `spec-wording` of [`conf/app.yaml`](../../../conf/app.yaml).

## 💼 Business logic

- **Requirement words.** A requirement must say what is required with a requirement word, `SHALL` or `MUST`. A
  requirement that uses neither is asked about, and the person may write one of the words or link an open question
  instead. The words are data, so a project may change them.
- **Scenario.** A requirement must have a scenario under one of its headings, `Acceptance criteria` by default. The
  person may add a scenario or link the test that proves the requirement.
- **Placeholders.** A word left as a marker on a line, `TBD` by default, is asked about. The person replaces it with
  the missing fact.
- **Length.** A statement longer than 60 words is asked about, and the person splits or shortens it.
- **Vague words.** A word such as `quickly`, `user-friendly`, `etc.` or `as appropriate` is asked about. The person
  replaces it with a measure, or adds the term to the glossary.
- **Measure.** A quality word such as `fast`, `secure` or `reliable` needs a measure and a target
  ([BR-F4-09](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)).
  When the page holds other numbers, up to three are proposed as targets, the recommended one first.

Every one of these findings is a question, and never a decision. The person answers it, and nothing is written without
their approval ([BR-F4-08](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md),
[D47](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). A finding
never changes the exit code of a command, and it never blocks a page.

## ⚙️ How it works

```mermaid
flowchart TD
    sel[WordingSelection.checks] --> pick{Which checks are switched on?}
    pick -- wording --> wording[WordingCheck.questions]
    pick -- measure --> measure[MeasureCheck.questions]
    cat[WordingCatalogSection: spec-wording in app.yaml] --> wording
    cat --> measure
    wording --> reader[SpecStatementReader: statements with their lines]
    measure --> reader
    wording --> findings[ClarificationFinding list]
    measure --> findings
    findings --> flow[SpecClarification: numbers and asks the questions]
```

1. **Choose the checks.** [`WordingSelection.checks`](selection/selection.py) gives a `WordingCheck` and a
   `MeasureCheck`, in that order, when no list is given. Any other check name is passed over with a debug line.
2. **Read the settings.** [`WordingCatalogSection`](catalog/catalog.py) reads the section `spec-wording` of
   `app.yaml` and validates it as a `WordingCatalog`. A missing or invalid section raises
   `SEWordingCatalogUnreadable`. When no catalogue is given, the shipped settings are read on first use.
3. **Split the pages into statements.** [`SpecStatementReader`](statement/statement.py) splits each page into its prose
   statements, each with the line it starts on, and leaves out the code blocks and the comments.
4. **Ask about the wording.** [`WordingCheck`](wording.py) runs its five finding families on each requirement page
   (the requirement words and the scenario) and on each page (the placeholders, the vague words and the length).
   Each finding carries its options, such as `Write it with SHALL`, `Add a scenario` or `Split it into shorter statements`.
5. **Ask about the measures.** [`MeasureCheck`](measure/measure.py) finds the first quality word of each statement
   that has no number, and proposes the targets found on the other statements of the page.
6. **Hand the findings back.** Both checks return `ClarificationFinding`s. The flow of `spec/clarification/` sorts and
   numbers them.

### The five findings of WordingCheck

| Finding | Applies to | Asked when | Options |
| --- | --- | --- | --- |
| Requirement words | A requirement page | A requirement uses none of `SHALL` or `MUST` | Write it with one of the words, or link an open question |
| Scenario | A requirement page | No line under a scenario heading | Add a scenario, or link the test that proves it |
| Placeholder | Every page | A placeholder such as `TBD` is left on a line | Replace it with the missing fact |
| Length | Every page | A statement has more words than the limit | Split it, or shorten it |
| Vague word | Every page | A vague word is written | Replace it with a measure, or add it to the glossary |

The measure finding of [`MeasureCheck`](measure/measure.py) is the sixth question: a quality word without a measure
and a target, with the targets proposed from the page.

## 🕸️ Code graph

![graphify graph of spec/wording](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and
a dashed edge a link graphify inferred rather than read. Its most connected nodes are `WordingCheck` (15 edges), the
wording check, `MeasureCheck` (12), the measure check, `SpecStatementReader` (11), the split of a page into its
statements, `WordingCatalogSection` (6), the reader of the settings, and `WordingSelection` (6), the choice of the checks.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec/wording
```

## 📁 Structure

```text
wording/
├── README.md                  # This page
├── __init__.py
├── wording.py                 # WordingCheck: the requirement words, the scenario, the placeholders, the length and the vague words
├── catalog/
│   ├── __init__.py
│   └── catalog.py             # WordingCatalogSection: reads and validates the spec-wording section of app.yaml
├── exception/
│   ├── __init__.py
│   └── wording_errors.py      # SEWordingError and SEWordingCatalogUnreadable
├── measure/
│   ├── __init__.py
│   └── measure.py             # MeasureCheck: a quality word without a measure and a target
├── selection/
│   ├── __init__.py
│   └── selection.py           # WordingSelection: the checks a project switched on
└── statement/
    ├── __init__.py
    └── statement.py           # SpecStatementReader: splits a page into its statements, each with its line
```

## ⚙️ Configuration

The settings are data, in the section `spec-wording` of [`conf/app.yaml`](../../../conf/app.yaml), never in code:

| Key | Default | Meaning |
| --- | --- | --- |
| `requirement-kinds` | `[req]` | The page kinds that are requirements |
| `statement-heading` | `Statement` | The heading of the statement of a requirement |
| `scenario-headings` | `[Acceptance criteria]` | The headings under which a scenario is written |
| `empty-bodies` | `["None", "None."]` | Bodies that count as no content |
| `requirement-words` | `[SHALL, MUST]` | The requirement words |
| `placeholders` | `[TBD]` | The markers left on a line |
| `vague-words` | `[quickly, user-friendly, etc., as appropriate]` | The vague words |
| `quality-words` | `[fast, secure, reliable]` | The quality words that need a measure |
| `statement-length-words` | `60` | The most words a statement may hold |

The harness settings `specs.wording` and `specs.checks` of `harness.yaml` are **Proposed**: they are not read yet, as
noted above.

## ✅ Testing

The tests of this folder are in `tests/` at the root of the repository, mirroring this folder. They run with the other
tests of the engine, through `uv run pytest tests/module/spec/wording -n 2`.

## 📖 Related documentation

- [UC-F4-08, the wording and terminology of a change](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)
- [BR-F4-08, the semantic checks ask and never change the behaviour](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [BR-F4-09, a quality requirement gives its measure and its target](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)
- [E-F4-06, the clarification question](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [D47, v2 keeps today's behaviour and asks when in doubt](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [`SpecClarification`, the clarification flow](../clarification/clarification.py)

<p align="center">
  <sub>Part of the <a href="../../../../../README.md">Harness-Scaffold</a> engine.</sub>
</p>
