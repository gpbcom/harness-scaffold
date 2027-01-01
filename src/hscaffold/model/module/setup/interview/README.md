<p align="center">
  <h1 align="center">🧩 <code>interview/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The interview models</b> are the Pydantic models of the requirements interview, in two parts. The <b>catalogue</b>:
  the <b>question catalogue</b>, the <b>fragments</b> that language packs add to it, the <b>technical coverage</b> of
  SimpleERP and the <b>facts</b> of a project that decide which topics are asked. The <b>run</b>: one <b>record</b> of a
  project, its <b>topics</b>, their <b>answers</b>, the <b>questions</b> the screen asks, and the <b>findings</b> and
  <b>markers</b> of the scan of an existing folder. They read and write the files of the interview in kebab-case, refuse
  every key they do not know, validate on construction, and never log.
</p>

> [!NOTE]
> **Status:** the models are built and tested. The catalogue ships its topics, and the setup module
> ([`module/setup/`](../../../../module/setup/README.md)) reads the files that fill it, runs the interview and builds the run
> models, which the tests of [`tests/contract/`](../../../../../../tests/contract/README.md) check through the interview
> skill. The flow that asks the topics is wired by the later tickets of phase P2 of the
> [roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the models of the requirements interview, in the `hscaffold` package of the
[repository layout](../../../../../../docs/specs/03-technical/repository-layout.md). It sits in the `model` layer, which
imports only `hscaffold.model` and `hscaffold.core.exception` and never logs (D37), so the models hold the rules and the
modules hold the work. The readers of the files and the interview itself are in
[`module/setup/`](../../../../module/setup/README.md), and they build and return these models.

Each model has its own folder, named after its entity, and its exceptions in an `exception/` sub-folder of that folder.
The two parts sit side by side, and two names are told apart by their folder: `topic/` holds `Topic`, a topic of the
catalogue, and [`record/topic/`](record/topic/topic.py) holds `InterviewTopic`, a topic of one record; `topic/question/`
holds `TopicQuestion`, a question of the catalogue, and `question/` holds `InterviewQuestion`, the question as the screen
asks it.

| Part | Folders | Models |
| --- | --- | --- |
| The catalogue | `catalog/`, `coverage/` (with `row/`), `fragment/` (with `topic/`), `project/fact/`, `topic/` (with `condition/`, `option/`, `question/`) | `Catalog`, `Coverage`, `CoverageRow`, `Fragment`, `FragmentTopic`, `ProjectFacts`, `Topic`, `TopicCondition`, `TopicOption`, `TopicQuestion` |
| The run | `answer/`, `finding/`, `marker/`, `question/` (with `option/`), `record/` (with `topic/`) | `InterviewAnswer`, `ScanFinding`, `ScanMarker`, `InterviewQuestion`, `QuestionOption`, `InterviewRecord`, `InterviewTopic`. The options of a question are the `QuestionOptions` list of its catalogue entry, not a dictionary |
| The answers carried to `harness.yaml` and the coverage counts | `answer/carry/`, `count/` | `AnswerCarry`, `PartCount` |
| The panel and the objectives | `panel/` (with `ask/`, `brief/`, `proposal/`, and the enums of the panel), `objective/` (with the enum `ObjectiveBand`) | `PanelAsk`, `PanelBriefs`, `PanelProposal`, `PanelRole`, `FacilitationTechnique`, `InterviewObjective`, `ObjectiveBand` |

| Delivers | Specification |
| --- | --- |
| The question catalogue, functional part first | [E-F11-02](../../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md) |
| A topic of the catalogue, with its questions and what they set | [E-F11-03](../../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md) |
| The technical coverage of SimpleERP | [E-F11-05](../../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md) |
| The question catalogue and its technical part, as written for the tool | [question catalogue](../../../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md) |
| The technical coverage, as written for the tool | [technical coverage](../../../../../../docs/specs/02-functional/f11-requirements-interview/technical-coverage.md) |
| The interview is a skill of the AI coding tool, not a program | [D30](../../../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md) |
| The answer of the interview, with its state and its history | [E-F11-04](../../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md) |
| The interview record of a project, with its confirmation | [E-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md) |
| Every topic is answered, left open or not applicable, with its reason | [BR-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md) |
| A proposal stays a proposal until the person chooses it | [BR-F11-03](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) |
| One question at a time, with the recommended option first | [BR-F11-04](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) |
| Objectives are stated in three bands, and never refused for one value | [BR-F11-08](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md) |
| The interview is facilitated by a panel and by objectives | [UC-F11-08](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md) |
| The question on the screen | [S-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) |
| The interview is a skill of the AI coding tool | [D30](../../../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md) |

## 💼 Business logic

**The catalogue**

- **The catalogue is the one list of what is asked.** Its topics come in the order they are asked, the functional
  part first, and each topic names its questions and what they set ([E-F11-02](../../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md)).
- **A pack adds, and never removes.** A language pack's fragment adds options and questions to a topic of the
  catalogue. It cannot take one away, so the catalogue of SimpleERP stays whole ([D3](../../../../../../docs/specs/06-decisions/product/d3-language-packs.md)).
- **The technical catalogue covers every technical topic of SimpleERP.** Each row of the coverage names a SimpleERP
  topic, its group and its source, with the catalogue topics that cover it, or the reason none does
  ([BR-F11-02](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)).
- **One question at a time, the recommended option first.** A question holds its options in the order they are shown
  ([BR-F11-04](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
- **Graphical interface topics are asked only of a project that has one.** A condition names `gui`, and the facts say
  whether the project declares a graphical interface ([BR-F11-05](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md)).
- **Each file is known exactly.** Every model refuses an unknown key, so a misspelt key in a catalogue or a pack is
  refused, not ignored.

**The run of an interview**

- **An answer says who gave it, or where it came from.** An answered answer names its author (`given_by`), a proposed
  one names who proposed it (`proposed_by`) and the file it comes from (`source`), and an open or not-applicable one
  carries its reason
  ([BR-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md),
  [BR-F11-03](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- **A topic that is open or not applicable says why.** `InterviewTopic` refuses the state without a reason
  ([BR-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **A changed answer keeps its past.** When a topic is revisited, the earlier answer moves into the `history` of the
  new one, oldest first, so that no answer is ever deleted
  ([E-F11-04](../../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md),
  [UC-F11-06](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).
  A history entry must have the same `id` as its answer and an empty history of its own.
- **A record is confirmed by a named person, once.** A `confirmed` record holds both `confirmed_by` and `confirmed_on`,
  and a `draft` or `in-review` record holds neither. Only a confirmed record is generated from
  ([E-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md),
  [UC-F11-05](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).
- **A record can be confirmed only when nothing is left to settle.** `is_confirmable` is true when the record has a
  topic, no topic is still `pending`, `in-progress` or `to-review`, and no answer is still `proposed`.
- **A question offers two to four options, or none for free text.** `InterviewQuestion` checks the count, that no two options share
  an id, and that at most one option is proposed and at most one recommended. A proposed option comes first; without
  one, the recommended option comes first
  ([BR-F11-04](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
- **A record lists each topic once,** and every answer belongs to the topic that holds it.
- **A proposal is never an answer.** `InterviewRecord.decisions` gives only the answered topics, and `proposals`
  gives the answers still proposed, so that the person sees what is still to confirm. `unsettled_topics` gives the
  topics that still need the person's attention.
- **A finding and a marker name a harness key and a source.** A source is a relative path with `/` separators, with an
  optional line, and a marker file never climbs out of the project with `..`.

**The panel and the objectives**

- **A proposal has exactly one author.** A `PanelProposal` names either a role of the panel or a facilitation
  technique, never both and never neither, and its `made_by` gives that author. It holds two to four options, and its
  recommended option comes first ([BR-F11-03](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md),
  [BR-F11-04](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
- **A proposal stays a proposal.** Nothing in the panel models records a choice: a `PanelProposal` and a `PanelAsk` are
  only what an agent proposes or is asked, and the person's answer is kept by the answer models of the run.
- **An author answers with questions.** A `PanelAnswer` holds the questions one author proposes, possibly none, and a
  `PanelQuestion` holds one question with its reason and its options: it is the answer the agent of the panel gives, not a
  choice the person has made.
- **Every role and technique has its brief.** `PanelBriefs` refuses a brief that is missing or empty, and a key that is
  no role or technique, so each agent of the panel is given one brief.
- **An objective has three bands and keeps one value.** `InterviewObjective` holds a `passable`, a `good` and an
  `excellent` band, read through `value(band)`. A band the person has not given is left empty and is not refused: an
  objective with one value is kept, and the bands are asked about later. Only an objective with no value at all is
  refused ([BR-F11-08](../../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md)).
- **An objective with no scale has one value.** When `scaled` is false, as for a yes or no, the objective is not asked
  for three bands.

## ⚙️ How it works

### The catalogue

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

1. **The base.** [`InterviewModel`](model.py) is the base of every model of the interview. It forbids extra
   keys, freezes the model, and reads and writes the keys of the files in kebab-case (D38), while the fields keep
   their snake_case names.
2. **The catalogue.** [`Catalog`](catalog/catalog.py) holds the version and the topics, at least one, in the order
   they are asked. It refuses, with its errors of the [catalogue exceptions](catalog/exception/catalog_exceptions.py),
   two topics of one ID or of one title, functional topics after technical ones, a condition that names an answer not
   yet asked (`SECatalogLateAnswer`), an empty version and empty topics. It holds one version, not one per part: the
   check that the functional and the technical parts carry the same version is made when they are read, by
   `CatalogFile.load` in [`module/setup/`](../../../../module/setup/README.md), which raises
   `SEInterviewVersionMismatch` from [its exceptions](../../../../module/setup/interview/exception/interview_errors.py).
3. **A topic.** [`Topic`](topic/topic.py) holds its questions, what they set and the pages they become. Its kind is a
   [`TopicGroup`](topic/enums.py), the kind of page it becomes is a [`PageKind`](topic/enums.py), and the part it
   belongs to is a [`TopicPart`](topic/enums.py). All three are enums of the folder's `enums.py`.
4. **Its questions and options.** [`TopicQuestion`](topic/question/question.py) is one question, asked with its
   options, the recommended one first. [`TopicOption`](topic/option/option.py) is one of its options. An
   option or a question may name who added it, which is checked against its own `added-by` error.
5. **Its condition.** [`TopicCondition`](topic/condition/condition.py) is the condition language of a topic or
   a question: terms joined by `and` or `or`, with no parentheses. It validates the terms: `always`, `gui`, `existing`,
   `module:<name>`, `language:<name>` and `answer:<topic-id>`. The setup module evaluates them.
6. **A pack's fragment.** [`Fragment`](fragment/fragment.py) is a language pack's `interview.yaml`: at least one
   [`FragmentTopic`](fragment/topic/topic.py), each naming a topic of the catalogue once. A fragment topic
   holds the options it adds to existing questions, by question ID, and the questions it adds.
7. **The technical coverage.** [`Coverage`](coverage/coverage.py) holds what the coverage was checked against, and its
   rows, at least one. Each [`CoverageRow`](coverage/row/row.py) names a SimpleERP topic, its group, which
   must lie between `GROUP_MIN` and `GROUP_MAX`, its source, the catalogue topics that cover it, and the gap when none
   does.
8. **The facts of the project.** [`ProjectFacts`](project/fact/facts.py) holds what decides which topics are
   asked: whether the project declares a graphical interface and whether it is an existing one, the modules on, the
   language packs chosen, and the topic IDs whose answer opens other topics.

Every model that refuses a value raises its own exception from the folder's `exception/` package, which inherits from
`SEInvalidModelException`, with a base exception first in each file.

### The run of an interview

```mermaid
classDiagram
    class InterviewRecord {
        +project_name
        +status: RecordStatus
        +catalogue_version
        +started
        +ai_tool
        +confirmed_by
        +confirmed_on
        +topics: InterviewTopic[]
    }
    class InterviewTopic {
        +id
        +title
        +part: InterviewPart
        +state: TopicState
        +reason
        +answers: InterviewAnswer[]
    }
    class InterviewAnswer {
        +id
        +question
        +answer
        +option
        +state: AnswerState
        +given_by
        +proposed_by
        +source
        +on
        +harness_key
        +reason
        +history: InterviewAnswer[]
    }
    class InterviewQuestion {
        +id
        +topic_id
        +position
        +total
        +text
        +options: QuestionOption[]
        +harness_key
    }
    class QuestionOption {
        +id
        +label
        +description
        +recommended
        +proposed_from
    }
    class ScanFinding {
        +harness_key
        +value
        +source
    }
    class ScanMarker {
        +file
        +harness_key
        +value
    }
    InterviewRecord "1" *-- "0..*" InterviewTopic
    InterviewTopic "1" *-- "0..*" InterviewAnswer
    InterviewAnswer "1" *-- "0..*" InterviewAnswer : history
    InterviewQuestion "1" *-- "2..4" QuestionOption
    ScanMarker ..> ScanFinding : proposes
```

The models, in the order a record is built and read:

1. **The marker and the finding.** [`ScanMarker`](marker/marker.py) names a file that tells the scan a value, and
   [`ScanFinding`](finding/finding.py) is the value proposed from it, with its source such as `pyproject.toml:4`.
   Both refuse a blank key or value, and a source or file that is not a relative path.
2. **The question and its options.** [`InterviewQuestion`](question/question.py) is one question as the screen asks
   it, with its position in the topic and its total. Its [`QuestionOption`](question/option/option.py) list
   holds the choices. The option id `free` is reserved for the free answer, and an option may be `recommended` or
   `proposed_from` a source.
3. **The answer.** [`InterviewAnswer`](answer/answer.py) carries the answer of one question, with its
   [`AnswerState`](answer/enums.py): `answered`, `not-applicable`, `open` or `proposed`. Its id is `<topic id>.<n>`,
   `validate_state_fields` checks the fields that each state needs, and `validate_history_entries` checks its `history`.
4. **The topic.** [`InterviewTopic`](record/topic/topic.py) groups its answers, with its
   [`InterviewPart`](record/topic/enums.py) (`functional` or `technical`) and its [`TopicState`](record/topic/enums.py): `pending`,
   `in-progress`, `to-review`, `answered`, `open` or `not-applicable`. Its `validate_topic` checks the reason and that
   every answer belongs to it.
5. **The record.** [`InterviewRecord`](record/record.py) holds the project name, its
   [`RecordStatus`](record/enums.py), the catalogue version, the start date, the AI tool, the topics and the
   confirmation, with no two topics of one id. `validate_confirmation` checks that the confirmation fields match the
   status. Its `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, `unsettled_topics` and
   `is_confirmable` properties, and its `topic` method, read it.

#### The statuses of the record

A record moves from `draft` to `in-review` to `confirmed`. A change to a confirmed record sends it back to `in-review`,
and the person confirms it again. Only `confirmed` carries `confirmed_by` and `confirmed_on`.

```mermaid
stateDiagram-v2
    state "in-review" as in_review
    [*] --> draft: the interview starts
    draft --> in_review: the review runs
    in_review --> confirmed: the person confirms, is_confirmable holds
    confirmed --> in_review: a topic is revisited after a change
    confirmed --> [*]: the specifications are generated
```

#### The revisit of an answer

When a confirmed topic is revisited, the answer it changes is not overwritten. The new answer takes the old one into
its `history`, which is itself free of history, so the chain stays one level deep.

```mermaid
sequenceDiagram
    participant Person
    participant Topic as InterviewTopic
    participant Old as InterviewAnswer (v1)
    participant New as InterviewAnswer (v2)
    Person->>Topic: revisit TT-02.1 with a new answer
    Topic->>Old: keep the answer as it was
    Topic->>New: build it with history = [v1]
    New->>New: validate_history_entries checks the id and the empty history
    Topic-->>Person: the record moves to in-review
```

#### The states

| Model | States | Rule |
| --- | --- | --- |
| `AnswerState` | `answered`, `proposed`, `open`, `not-applicable` | `answered` needs `answer` and `given_by`, `proposed` needs `answer` and `proposed_by`, `open` and `not-applicable` need `reason` |
| `TopicState` | `pending`, `in-progress`, `to-review`, `answered`, `open`, `not-applicable` | `open` and `not-applicable` need a `reason`; the other states take none. `pending`, `in-progress` and `to-review` are unsettled |
| `RecordStatus` | `draft`, `in-review`, `confirmed` | `confirmed` needs `confirmed_by` and `confirmed_on`; the other states hold neither |
| `InterviewPart` | `functional`, `technical` | The part a topic belongs to, from the functional and technical requirements |

#### The methods that answer a question

| Method | Does |
| --- | --- |
| `Catalog.ids` (property) | Gives the ids of every topic, as a frozen set |
| `CoverageRow.is_gap` (property) | `True` when a `gap` reason is set: the row is declared uncovered, with its reason |
| `QuestionOption.is_proposed` (property) | `True` when `proposed_from` is set, so the option is a proposal and not the person's choice |
| `TopicCondition.is_valid(expression)` | `True` when the expression is not empty and every term is known: `always`, `gui`, `existing`, `module:<board, qa, rules, specs or tickets>`, `language:<pack id>` or `answer:<topic id>` |
| `TopicCondition.alternatives(expression)` | Splits an expression on `or` into alternatives, each a list of stripped terms joined by `and` that must all hold |
| `TopicCondition.answers(expression)` | Lists the topic id of each `answer:` term, in order: the topics a condition depends on |

`TopicCondition` is a holder of static methods and constants, not a model: it has no instance. Topic ids match
`FT-nn` or `TT-nn`, question ids `FT-nn.n`, and pack ids `[a-z][a-z0-9-]*`.

#### The rules and the errors

Every model raises its own exception from its grouped file, with the field it refuses in its name. The exceptions are
grouped by model in `exception/` folders, under a base `SEInvalid<Model>Exception`, and re-exported by each package.
Each `SE<Model>Invalid<Field>` class is raised when that field is of the wrong type or empty. The models never log: they raise.
The other exceptions say a rule of the model, or of several fields together:

| File | Base | `...Invalid<Field>` classes | Rule exceptions and when they are raised |
| --- | --- | --- | --- |
| [`interview_answer_exceptions.py`](answer/exception/interview_answer_exceptions.py) | `SEInvalidInterviewAnswerException` | `SEInterviewAnswerInvalidAnswer`, `SEInterviewAnswerInvalidGivenBy`, `SEInterviewAnswerInvalidHarnessKey`, `SEInterviewAnswerInvalidHistory`, `SEInterviewAnswerInvalidId`, `SEInterviewAnswerInvalidOn`, `SEInterviewAnswerInvalidOption`, `SEInterviewAnswerInvalidProposedBy`, `SEInterviewAnswerInvalidQuestion`, `SEInterviewAnswerInvalidReason`, `SEInterviewAnswerInvalidSource`, `SEInterviewAnswerInvalidState` | `SEInterviewAnswerNoText`: an answered or proposed answer has no text. `SEInterviewAnswerNoAuthor`: an answered answer has no `given_by`. `SEInterviewAnswerNoSource`: a proposed answer has no `proposed_by`. `SEInterviewAnswerNoReason`: an open or not-applicable answer has no reason |
| [`answer_carry_exceptions.py`](answer/carry/exception/answer_carry_exceptions.py) | `SEInvalidAnswerCarryException` | `SEAnswerCarryInvalidKey`, `SEAnswerCarryInvalidValue` | None |
| [`part_count_exceptions.py`](count/exception/part_count_exceptions.py) | `SEInvalidPartCountException` | `SEPartCountInvalidCount`, `SEPartCountInvalidPart` | `SEPartCountUnbalanced`: the states of a part do not add up to its topics |
| [`catalog_exceptions.py`](catalog/exception/catalog_exceptions.py) | `SEInvalidCatalogException` | `SECatalogInvalidTopics`, `SECatalogInvalidVersion` | `SECatalogDuplicateId` and `SECatalogDuplicateTitle`: two topics share an id or a title. `SECatalogLateAnswer`: a condition names an answer that is not asked before it |
| [`coverage_exceptions.py`](coverage/exception/coverage_exceptions.py) | `SEInvalidCoverageException` | `SECoverageInvalidCheckedAgainst`, `SECoverageInvalidRows` | `SECoverageDuplicateRow`: two rows have the same topic and source |
| [`coverage_row_exceptions.py`](coverage/row/exception/coverage_row_exceptions.py) | `SEInvalidCoverageRowException` | `SECoverageRowInvalidCoveredBy`, `SECoverageRowInvalidGap`, `SECoverageRowInvalidGroup`, `SECoverageRowInvalidSource`, `SECoverageRowInvalidTopic` | None |
| [`scan_finding_exceptions.py`](finding/exception/scan_finding_exceptions.py) | `SEInvalidScanFindingException` | `SEScanFindingInvalidHarnessKey`, `SEScanFindingInvalidSource`, `SEScanFindingInvalidValue` | None |
| [`fragment_exceptions.py`](fragment/exception/fragment_exceptions.py) | `SEInvalidFragmentException` | `SEFragmentInvalidTopics` | `SEFragmentDuplicateTopic`: a topic is named twice in one fragment |
| [`fragment_topic_exceptions.py`](fragment/topic/exception/fragment_topic_exceptions.py) | `SEInvalidFragmentTopicException` | `SEFragmentTopicInvalidOptions`, `SEFragmentTopicInvalidQuestions`, `SEFragmentTopicInvalidTopic` | `SEFragmentTopicEmpty`: a fragment topic adds no option and no question |
| [`scan_marker_exceptions.py`](marker/exception/scan_marker_exceptions.py) | `SEInvalidScanMarkerException` | `SEScanMarkerInvalidFile`, `SEScanMarkerInvalidHarnessKey`, `SEScanMarkerInvalidValue` | None |
| [`project_facts_exceptions.py`](project/fact/exception/project_facts_exceptions.py) | `SEInvalidProjectFactsException` | `SEProjectFactsInvalidExisting`, `SEProjectFactsInvalidGui`, `SEProjectFactsInvalidLanguages`, `SEProjectFactsInvalidModules`, `SEProjectFactsInvalidOpeningAnswers` | None |
| [`interview_question_exceptions.py`](question/exception/interview_question_exceptions.py) | `SEInvalidInterviewQuestionException` | `SEInterviewQuestionInvalidHarnessKey`, `SEInterviewQuestionInvalidId`, `SEInterviewQuestionInvalidOptions`, `SEInterviewQuestionInvalidPart`, `SEInterviewQuestionInvalidPosition`, `SEInterviewQuestionInvalidText`, `SEInterviewQuestionInvalidTopicId`, `SEInterviewQuestionInvalidTopicTitle`, `SEInterviewQuestionInvalidTotal` | `SEInterviewQuestionDuplicateOption`: two options share an id. `SEInterviewQuestionOptionCount`: the options are neither none nor within the bounds. `SEInterviewQuestionOptionOrder`: the recommended or proposed option is misplaced or repeated |
| [`question_option_exceptions.py`](question/option/exception/question_option_exceptions.py) | `SEInvalidQuestionOptionException` | `SEQuestionOptionInvalidDescription`, `SEQuestionOptionInvalidId`, `SEQuestionOptionInvalidLabel`, `SEQuestionOptionInvalidProposedFrom`, `SEQuestionOptionInvalidRecommended` | None |
| [`interview_record_exceptions.py`](record/exception/interview_record_exceptions.py) | `SEInvalidInterviewRecordException` | `SEInterviewRecordInvalidAiTool`, `SEInterviewRecordInvalidCatalogueVersion`, `SEInterviewRecordInvalidConfirmedBy`, `SEInterviewRecordInvalidConfirmedOn`, `SEInterviewRecordInvalidProjectName`, `SEInterviewRecordInvalidStarted`, `SEInterviewRecordInvalidStatus`, `SEInterviewRecordInvalidTopics` | `SEInterviewRecordDuplicateTopic`: two topics share an id. `SEInterviewRecordInvalidConfirmation`: the confirmation fields do not match the status |
| [`interview_topic_exceptions.py`](record/topic/exception/interview_topic_exceptions.py) | `SEInvalidInterviewTopicException` | `SEInterviewTopicInvalidAnswers`, `SEInterviewTopicInvalidId`, `SEInterviewTopicInvalidPart`, `SEInterviewTopicInvalidReason`, `SEInterviewTopicInvalidState`, `SEInterviewTopicInvalidTitle` | `SEInterviewTopicDuplicateAnswer`: two answers share an id. `SEInterviewTopicForeignAnswer`: an answer belongs to another topic. `SEInterviewTopicNoReason`: an open or not-applicable topic has no reason |
| [`topic_exceptions.py`](topic/exception/topic_exceptions.py) | `SEInvalidTopicException` | `SETopicInvalidBecomes`, `SETopicInvalidCondition`, `SETopicInvalidGroup`, `SETopicInvalidId`, `SETopicInvalidPart`, `SETopicInvalidQuestions`, `SETopicInvalidSets`, `SETopicInvalidTitle` | None |
| [`topic_option_exceptions.py`](topic/option/exception/topic_option_exceptions.py) | `SEInvalidTopicOptionException` | `SETopicOptionInvalidAddedBy`, `SETopicOptionInvalidLabel`, `SETopicOptionInvalidRecommended` | None |
| [`topic_question_exceptions.py`](topic/question/exception/topic_question_exceptions.py) | `SEInvalidTopicQuestionException` | `SETopicQuestionInvalidAddedBy`, `SETopicQuestionInvalidCondition`, `SETopicQuestionInvalidId`, `SETopicQuestionInvalidOptions`, `SETopicQuestionInvalidOwnAnswer`, `SETopicQuestionInvalidText` | None |

### The panel and the objectives

The panel models describe what the agents of the panel propose and are asked. The objective models state each objective
in three bands. Both are plain models of the `model` layer: they hold the rules, and the interview module decides what
to ask.

The typed answer of one author of the panel is a [`PanelAnswer`](panel/answer/answer.py): the list of the
[`PanelQuestion`](panel/question/question.py)s it proposes, each with its question, its reason and its options. The one-shot
agent call validates the answer as that model, field by field, and the first field it refuses is the one its own exception
names (REQ-T06-20, [D59](../../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).

```mermaid
classDiagram
    class InterviewModel {
        <<BaseModel>>
        +extra forbidden, frozen
        +kebab-case keys
    }
    class PanelProposal {
        +role or technique
        +topic_id
        +question
        +reason
        +options
        +made_by
    }
    class PanelAsk {
        +role or technique
        +topic_id
        +record_text
    }
    class PanelBriefs {
        +roles
        +techniques
    }
    class PanelAnswer {
        +proposals
    }
    class PanelQuestion {
        +question
        +reason
        +options
    }
    class InterviewObjective {
        +name
        +passable
        +good
        +excellent
        +scaled
        +value(band)
    }
    class PanelRole {
        <<enum>>
    }
    class FacilitationTechnique {
        <<enum>>
    }
    class ObjectiveBand {
        <<enum>>
    }
    InterviewModel <|-- PanelProposal
    InterviewModel <|-- PanelAsk
    InterviewModel <|-- PanelBriefs
    InterviewModel <|-- PanelAnswer
    InterviewModel <|-- PanelQuestion
    InterviewModel <|-- InterviewObjective
    PanelAnswer --> PanelQuestion : proposals
    PanelProposal --> PanelRole : role
    PanelProposal --> FacilitationTechnique : technique
    PanelAsk --> PanelRole : role
    PanelAsk --> FacilitationTechnique : technique
    PanelBriefs --> PanelRole : keys of roles
    PanelBriefs --> FacilitationTechnique : keys of techniques
    InterviewObjective --> ObjectiveBand : value(band)
```

## 🕸️ Code graph

![graphify graph of interview](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a model, an exception or a method, each colour a community of code that works together, and a dashed
edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/setup/interview
```

## 📁 Structure

```text
interview/
├── .graphify/            # The code graph and its report
├── README.md             # This page
├── __init__.py
├── model.py              # InterviewModel: the base of the catalogue models
├── answer/
│   ├── answer.py         # InterviewAnswer: one answer, its history, or one open question
│   ├── enums.py          # AnswerState
│   ├── carry/
│   │   ├── carry.py      # AnswerCarry: one harness.yaml key and the value an answer carries
│   │   └── exception/    # The SEInvalidAnswerCarryException family
│   └── exception/        # The SEInvalidInterviewAnswerException family
├── catalog/
│   ├── catalog.py        # Catalog: the version and the topics
│   └── exception/        # The catalogue's exceptions
├── count/
│   ├── count.py          # PartCount: the topics of one part, counted by state
│   └── exception/        # The SEInvalidPartCountException family
├── coverage/
│   ├── coverage.py       # Coverage: what the technical coverage was checked against, and its rows
│   ├── exception/        # The coverage's exceptions
│   └── row/
│       ├── row.py        # CoverageRow: one SimpleERP topic and the topics that cover it
│       └── exception/    # The coverage row's exceptions
├── finding/
│   ├── finding.py        # ScanFinding: harness key, value and source
│   └── exception/        # The SEInvalidScanFindingException family
├── fragment/
│   ├── fragment.py       # Fragment: a language pack's interview.yaml
│   ├── exception/        # The fragment's exceptions
│   └── topic/
│       ├── topic.py      # FragmentTopic: what a pack adds to one topic
│       └── exception/    # The fragment topic's exceptions
├── marker/
│   ├── marker.py         # ScanMarker: file, harness key and value
│   └── exception/        # The SEInvalidScanMarkerException family
├── objective/
│   ├── enums.py          # ObjectiveBand: passable, good and excellent
│   ├── objective.py      # InterviewObjective: one objective, its three bands
│   └── exception/        # The SEInvalidInterviewObjectiveException family
├── panel/
│   ├── enums.py          # FacilitationTechnique and PanelRole
│   ├── ask/
│   │   ├── ask.py        # PanelAsk: what one agent of the panel is asked
│   │   └── exception/    # The SEInvalidPanelAskException family
│   ├── answer/
│   │   ├── answer.py     # PanelAnswer: the questions one author of the panel proposes
│   │   └── exception/    # The SEInvalidPanelAnswerException family
│   ├── brief/
│   │   ├── brief.py      # PanelBriefs: the brief of each role and technique
│   │   └── exception/    # The SEInvalidPanelBriefsException family
│   └── proposal/
│       ├── proposal.py   # PanelProposal: one proposal of one author, with its options
│       └── exception/    # The SEInvalidPanelProposalException family
│   ├── question/
│   │   ├── question.py   # PanelQuestion: one question proposed, with its reason and its options
│   │   └── exception/    # The SEInvalidPanelQuestionException family
├── project/
│   └── fact/
│       ├── facts.py      # ProjectFacts: what decides which topics are asked
│       └── exception/    # The project facts' exceptions
├── question/
│   ├── question.py       # InterviewQuestion: id, topic, position, text and options
│   ├── exception/        # The SEInvalidInterviewQuestionException family
│   └── option/
│       ├── option.py     # QuestionOption: id, label, recommended and proposed_from
│       └── exception/    # The SEInvalidQuestionOptionException family
├── record/
│   ├── enums.py          # RecordStatus
│   ├── record.py         # InterviewRecord: the record of one interview
│   ├── exception/        # The SEInvalidInterviewRecordException family
│   └── topic/
│       ├── enums.py      # InterviewPart and TopicState
│       ├── topic.py      # InterviewTopic: one topic of a record, with its answers
│       └── exception/    # The SEInvalidInterviewTopicException family
└── topic/
    ├── enums.py          # PageKind, TopicGroup and TopicPart
    ├── topic.py          # Topic: one topic of the catalogue
    ├── condition/
    │   └── condition.py  # TopicCondition: the terms of a condition
    ├── exception/        # The topic's exceptions
    ├── option/
    │   ├── option.py     # TopicOption: one option of a question
    │   └── exception/    # The option's exceptions
    └── question/
        ├── question.py   # TopicQuestion: one question, its options first
        └── exception/    # The question's exceptions
```

## 🚀 Usage

The models are built from the data of the interview, and their validators run on construction:

```python
from datetime import date

from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState

answer = InterviewAnswer(
    id="functional.1",
    question="Who uses the harness?",
    answer="The team of the project.",
    state=AnswerState.ANSWERED,
    given_by="the person",
    on=date(2026, 12, 8),
)
```

An answer of state `open` without a `reason`, or with an `id` that is not `<topic id>.<n>`, is refused with its own
exception. A revisited answer is built with the earlier one in its `history`, and an entry of another `id` is refused.

## ✅ Testing

```bash
uv run pytest tests/model/module/setup/interview -n 2
uv run pytest tests/contract/interview/skill -n 2
```

Every model has its tests in the folder that mirrors it. Each model is checked for its defaults, a full valid
construction, the default of a `None` value, its bad values, its unknown keys and its round trip through the kebab-case
keys. The run models are also exercised through the setup module that builds them, whose tests cover them as well.

## 📖 Related documentation

- [F11, the requirements interview](../../../../../../docs/specs/02-functional/f11-requirements-interview/README.md), with its data, business rules and screens.
- [The setup module, which reads and builds these models](../../../../module/setup/README.md).
- [D30, the requirements interview is a skill](../../../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md).
- [D37, the model layer](../../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) and [D38, the names of the data](../../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md).

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
