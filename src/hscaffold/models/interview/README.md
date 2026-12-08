<p align="center">
  <h1 align="center">🧩 <code>interview/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The interview models</b> are the Pydantic models of the requirements interview: the <b>question catalogue</b>, the
  <b>fragments</b> that language packs add to it, the <b>technical coverage</b> of SimpleERP and the <b>facts</b> of a
  project that decide which topics are asked. They read and write the files of the interview in kebab-case, and refuse
  every key they do not know. They never log.
</p>

> [!NOTE]
> **Status:** the models are built and tested. The files that fill them are read by the setup module
> ([`modules/setup/`](../../modules/setup/README.md)), which holds the data readers and the topic selection. The
> catalogue ships its topics; the flow that asks them is wired by the later tickets of phase P2 of the
> [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the models of the requirements interview, in the `hscaffold` package of the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md). It sits in the `models` layer, which
imports only `hscaffold.models` and `hscaffold.exceptions` and never logs (D37). The readers of the files are in
[`modules/setup/`](../../modules/setup/README.md), and they return these models.

Each model has its own folder, named after its entity, and its exceptions in a sub-folder of that folder.

| Delivers | Specification |
| --- | --- |
| The question catalogue, functional part first | [E-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md) |
| A topic of the catalogue, with its questions and what they set | [E-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md) |
| The technical coverage of SimpleERP | [E-F11-05](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md) |
| The question catalogue and its technical part, as written for the tool | [question catalogue](../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md) |
| The technical coverage, as written for the tool | [technical coverage](../../../../docs/specs/02-functional/f11-requirements-interview/technical-coverage.md) |
| The interview is a skill of the AI coding tool, not a program | [D30](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md) |

## 💼 Business logic

- **The catalogue is the one list of what is asked.** Its topics come in the order they are asked, the functional
  part first, and each topic names its questions and what they set ([E-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md)).
- **A pack adds, and never removes.** A language pack's fragment adds options and questions to a topic of the
  catalogue. It cannot take one away, so the catalogue of SimpleERP stays whole ([D3](../../../../docs/specs/06-decisions/product/d3-language-packs.md)).
- **The technical catalogue covers every technical topic of SimpleERP.** Each row of the coverage names a SimpleERP
  topic, its group and its source, with the catalogue topics that cover it, or the reason none does
  ([BR-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)).
- **One question at a time, the recommended option first.** A question holds its options in the order they are shown
  ([BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
- **Graphical interface topics are asked only of a project that has one.** A condition names `gui`, and the facts say
  whether the project declares a graphical interface ([BR-F11-05](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md)).
- **Each file is known exactly.** Every model refuses an unknown key, so a misspelt key in a catalogue or a pack is
  refused, not ignored.

## ⚙️ How it works

```mermaid
classDiagram
    class InterviewModel {
        <<BaseModel>>
        +extra forbidden, frozen
        +kebab-case keys
    }
    class Catalog {
        +version
        +topics
    }
    class Topic {
        +id
        +questions
        +becomes
    }
    class TopicQuestion
    class TopicOption
    class TopicCondition {
        +terms and or
    }
    class Fragment
    class FragmentTopic
    class Coverage
    class CoverageRow
    class ProjectFacts
    InterviewModel <|-- Catalog
    InterviewModel <|-- Topic
    InterviewModel <|-- TopicQuestion
    InterviewModel <|-- TopicOption
    InterviewModel <|-- Fragment
    InterviewModel <|-- FragmentTopic
    InterviewModel <|-- Coverage
    InterviewModel <|-- CoverageRow
    InterviewModel <|-- ProjectFacts
    Catalog o-- Topic
    Topic o-- TopicQuestion
    TopicQuestion o-- TopicOption
    Fragment o-- FragmentTopic
    FragmentTopic o-- TopicQuestion
    FragmentTopic o-- TopicOption
    Coverage o-- CoverageRow
```

The models, in the order the setup module reads them:

1. **The base.** [`InterviewModel`](interview_model.py) is the base of every model of the interview. It forbids extra
   keys, freezes the model, and reads and writes the keys of the files in kebab-case (D38), while the fields keep
   their snake_case names.
2. **The catalogue.** [`Catalog`](catalogs/catalog.py) holds the version and the topics, at least one, in the order
   they are asked. It refuses, with its errors of the [catalogue exceptions](catalogs/exceptions/catalog_exceptions.py),
   two topics of one ID or of one title, functional topics after technical ones, a condition that names an answer not
   yet asked (`SECatalogLateAnswer`), an empty version and empty topics. It holds one version, not one per part: the
   check that the functional and the technical parts carry the same version is made when they are read, by
   `CatalogFile.load` in [`modules/setup/`](../../modules/setup/README.md), which raises
   `SEInterviewVersionMismatch` from [its exceptions](../../modules/setup/exceptions/interview_errors.py).
3. **A topic.** [`Topic`](topics/topic.py) holds its questions, what they set and the pages they become. Its kind is a
   [`TopicGroup`](topics/enums.py), the kind of page it becomes is a [`PageKind`](topics/enums.py), and the part it
   belongs to is a [`TopicPart`](topics/enums.py). All three are enums of the folder's `enums.py`.
4. **Its questions and options.** [`TopicQuestion`](topics/questions/topic_question.py) is one question, asked with its
   options, the recommended one first. [`TopicOption`](topics/options/topic_option.py) is one of its options. An
   option or a question may name who added it, which is checked against its own `added-by` error.
5. **Its condition.** [`TopicCondition`](topics/conditions/topic_condition.py) is the condition language of a topic or
   a question: terms joined by `and` or `or`, with no parentheses. It validates the terms: `always`, `gui`, `existing`,
   `module:<name>`, `language:<name>` and `answer:<topic-id>`. The setup module evaluates them.
6. **A pack's fragment.** [`Fragment`](fragments/fragment.py) is a language pack's `interview.yaml`: at least one
   [`FragmentTopic`](fragments/topics/fragment_topic.py), each naming a topic of the catalogue once. A fragment topic
   holds the options it adds to existing questions, by question ID, and the questions it adds.
7. **The technical coverage.** [`Coverage`](coverages/coverage.py) holds what the coverage was checked against, and its
   rows, at least one. Each [`CoverageRow`](coverages/rows/coverage_row.py) names a SimpleERP topic, its group, which
   must lie between `GROUP_MIN` and `GROUP_MAX`, its source, the catalogue topics that cover it, and the gap when none
   does.
8. **The facts of the project.** [`ProjectFacts`](project_facts/project_facts.py) holds what decides which topics are
   asked: whether the project declares a graphical interface and whether it is an existing one, the modules on, the
   language packs chosen, and the topic IDs whose answer opens other topics.

Every model that refuses a value raises its own exception from the folder's `exceptions/` package, which inherits from
`SEInvalidModelException`, with a base exception first in each file.

## 🕸️ Code graph

![graphify graph of interview](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a model, an exception or a method, each colour a community of code that works together, and a dashed
edge a link graphify inferred rather than read. The [graph report](.graphify/GRAPH_REPORT.md) lists its communities and
its most connected nodes.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/interview
```

## 📁 Structure

```text
interview/
├── README.md                       # This page
├── __init__.py
├── interview_model.py              # InterviewModel: the base of the interview models
├── catalogs/
│   ├── catalog.py                  # Catalog: the version and the topics
│   └── exceptions/                 # The catalogue's exceptions
├── coverages/
│   ├── coverage.py                 # Coverage: what the technical coverage was checked against, and its rows
│   ├── exceptions/                 # The coverage's exceptions
│   └── rows/
│       ├── coverage_row.py         # CoverageRow: one SimpleERP topic and the topics that cover it
│       └── exceptions/             # The coverage row's exceptions
├── fragments/
│   ├── fragment.py                 # Fragment: a language pack's interview.yaml
│   ├── exceptions/                 # The fragment's exceptions
│   └── topics/
│       ├── fragment_topic.py       # FragmentTopic: what a pack adds to one topic
│       └── exceptions/             # The fragment topic's exceptions
├── project_facts/
│   ├── project_facts.py            # ProjectFacts: what decides which topics are asked
│   └── exceptions/                 # The project facts' exceptions
├── topics/
│   ├── topic.py                    # Topic: one topic of the catalogue
│   ├── enums.py                    # PageKind, TopicGroup and TopicPart
│   ├── conditions/
│   │   └── topic_condition.py      # TopicCondition: the terms of a condition
│   ├── exceptions/                 # The topic's exceptions
│   ├── options/
│   │   ├── topic_option.py         # TopicOption: one option of a question
│   │   └── exceptions/             # The option's exceptions
│   └── questions/
│       ├── topic_question.py       # TopicQuestion: one question, its options first
│       └── exceptions/             # The question's exceptions
└── .graphify/                      # The code graph and its report
```

## ✅ Testing

```bash
uv run pytest tests/models/interview -n 2
```

Every model has its tests in the folder that mirrors it. Each model is checked for its defaults, a full valid
construction, the default of a `None` value, its bad values, its unknown keys and its round trip through the kebab-case
keys.

## 📖 Related documentation

- [F11, the requirements interview](../../../../docs/specs/02-functional/f11-requirements-interview/README.md), with its data and business rules.
- [The setup module, which reads these models](../../modules/setup/README.md).
- [D37, the models layer](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) and [D38, the names of the data](../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
