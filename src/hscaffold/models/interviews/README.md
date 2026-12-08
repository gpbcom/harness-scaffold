<p align="center">
  <h1 align="center">🗂️ <code>interviews/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The interview models</b> are the data of the requirements interview: one <b>record</b> of a project, its
  <b>topics</b>, their <b>answers</b>, the <b>questions</b> the screen asks with their <b>options</b>, and the
  <b>findings</b> and <b>markers</b> of the scan of an existing folder. Every model <b>validates on construction</b>, so
  an invalid state cannot be built, and each state of an answer, a topic or the record has the fields it needs. A
  revisited answer keeps its earlier versions in its <b>history</b>, and a record is <b>confirmed</b> by a named person.
</p>

> [!NOTE]
> **Status:** the models of the interview exist, built by ticket `T2.11`: the answer with its history, the topic, the
> record with its confirmation, the question, the option, the finding and the marker, with their states and rules. The
> question catalogue that fills them comes with ticket `T2.10`. The models are read by
> [`modules/setup/`](../../modules/setup/README.md), which runs the interview, and checked by the tests of
> [`tests/contracts/`](../../../../tests/contracts/README.md).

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

This folder holds the Pydantic models of the requirements interview, one folder per entity: `answers/`, `topics/`,
`records/`, `questions/` (with its `options/`), `findings/` and `markers/`. They sit in the `models` layer of the
`hscaffold` package, which imports only `hscaffold.models` and `hscaffold.exceptions` and never logs, so the models
hold the rules and the modules hold the work. The interview module of [`modules/setup/`](../../modules/setup/README.md)
builds them, writes them to `docs/INTERVIEW.md` through its record file and reads them back to propose and record.

| Delivers | Specification |
| --- | --- |
| The answer of the interview, with its state and its history | [E-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md) |
| The interview record of a project, with its confirmation | [E-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md) |
| Every topic is answered, left open or not applicable, with its reason | [BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md) |
| A proposal stays a proposal until the person chooses it | [BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) |
| One question at a time, with the recommended option first | [BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) |
| The question on the screen | [S-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) |
| The interview is a skill of the AI coding tool | [D30](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md) |

## 💼 Business logic

- **An answer says who gave it, or where it came from.** An answered answer names its author (`given_by`), a proposed
  one names who proposed it (`proposed_by`) and the file it comes from (`source`), and an open or not-applicable one
  carries its reason
  ([BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md),
  [BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- **A topic that is open or not applicable says why.** `InterviewTopic` refuses the state without a reason
  ([BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **A changed answer keeps its past.** When a topic is revisited, the earlier answer moves into the `history` of the
  new one, oldest first, so that no answer is ever deleted
  ([E-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md),
  [UC-F11-06](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).
  A history entry must have the same `id` as its answer and an empty history of its own.
- **A record is confirmed by a named person, once.** A `confirmed` record holds both `confirmed_by` and `confirmed_on`,
  and a `draft` or `in-review` record holds neither. Only a confirmed record is generated from
  ([E-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md),
  [UC-F11-05](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).
- **A record can be confirmed only when nothing is left to settle.** `is_confirmable` is true when the record has a
  topic, no topic is still `pending`, `in-progress` or `to-review`, and no answer is still `proposed`.
- **A question offers two to four options, or none for free text.** `InterviewQuestion` checks the count, that no two options share
  an id, and that at most one option is proposed and at most one recommended. A proposed option comes first; without
  one, the recommended option comes first
  ([BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
- **A record lists each topic once,** and every answer belongs to the topic that holds it.
- **A proposal is never an answer.** `InterviewRecord.decisions` gives only the answered topics, and `proposals`
  gives the answers still proposed, so that the person sees what is still to confirm. `unsettled_topics` gives the
  topics that still need the person's attention.
- **A finding and a marker name a harness key and a source.** A source is a relative path with `/` separators, with an
  optional line, and a marker file never climbs out of the project with `..`.

## ⚙️ How it works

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

1. **The marker and the finding.** [`ScanMarker`](markers/marker.py) names a file that tells the scan a value, and
   [`ScanFinding`](findings/finding.py) is the value proposed from it, with its source such as `pyproject.toml:4`.
   Both refuse a blank key or value, and a source or file that is not a relative path.
2. **The question and its options.** [`InterviewQuestion`](questions/question.py) is one question as the screen asks
   it, with its position in the topic and its total. Its [`QuestionOption`](questions/options/question_option.py) list
   holds the choices. The option id `free` is reserved for the free answer, and an option may be `recommended` or
   `proposed_from` a source.
3. **The answer.** [`InterviewAnswer`](answers/answer.py) carries the answer of one question, with its
   [`AnswerState`](answers/enums.py): `answered`, `not-applicable`, `open` or `proposed`. Its id is `<topic id>.<n>`,
   `validate_state_fields` checks the fields that each state needs, and `validate_history_entries` checks its `history`.
4. **The topic.** [`InterviewTopic`](topics/topic.py) groups its answers, with its
   [`InterviewPart`](topics/enums.py) (`functional` or `technical`) and its [`TopicState`](topics/enums.py): `pending`,
   `in-progress`, `to-review`, `answered`, `open` or `not-applicable`. Its `validate_topic` checks the reason and that
   every answer belongs to it.
5. **The record.** [`InterviewRecord`](records/record.py) holds the project name, its
   [`RecordStatus`](records/enums.py), the catalogue version, the start date, the AI tool, the topics and the
   confirmation, with no two topics of one id. `validate_confirmation` checks that the confirmation fields match the
   status. Its `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, `unsettled_topics` and
   `is_confirmable` properties, and its `topic` method, read it.

### The statuses of the record

A record moves from `draft` to `in-review` to `confirmed`. A change to a confirmed record sends it back to `in-review`,
and the person confirms it again. Only `confirmed` carries `confirmed_by` and `confirmed_on`.

```mermaid
stateDiagram-v2
    [*] --> draft: the interview starts
    draft --> in-review: the review runs
    in-review --> confirmed: the person confirms, is_confirmable holds
    confirmed --> in-review: a topic is revisited after a change
    confirmed --> [*]: the specifications are generated
```

### The revisit of an answer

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

### The states

| Model | States | Rule |
| --- | --- | --- |
| `AnswerState` | `answered`, `proposed`, `open`, `not-applicable` | `answered` needs `answer` and `given_by`, `proposed` needs `answer` and `proposed_by`, `open` and `not-applicable` need `reason` |
| `TopicState` | `pending`, `in-progress`, `to-review`, `answered`, `open`, `not-applicable` | `open` and `not-applicable` need a `reason`; the other states take none. `pending`, `in-progress` and `to-review` are unsettled |
| `RecordStatus` | `draft`, `in-review`, `confirmed` | `confirmed` needs `confirmed_by` and `confirmed_on`; the other states hold neither |
| `InterviewPart` | `functional`, `technical` | The part a topic belongs to, from the functional and technical requirements |

### The rules and the errors

Every model raises its own exception from its grouped file, with the field it refuses in its name. The exceptions are
grouped by model in `exceptions/` folders, under a base `SEInvalid<Model>Exception`, and re-exported by each package.
For example, `SEInterviewAnswerNoReason` is raised when an open or not-applicable answer has no reason,
`SEInterviewRecordDuplicateTopic` when two topics share one id, and `SEInterviewRecordInvalidConfirmation` when the
confirmation fields do not match the status. The models never log: they raise.

## 🕸️ Code graph

![graphify graph of interviews](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `InterviewRecord` (23
edges), `InterviewAnswer` (22), the exceptions of the answers (19), `InterviewTopic` (17) and `InterviewQuestion` (16).
The [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/interviews
```

## 📁 Structure

```text
src/hscaffold/models/interviews/
├── README.md                           # This page
├── __init__.py                         # Makes the folder a package
├── answers/                            # InterviewAnswer, its AnswerState and its history
│   ├── answer.py                       # InterviewAnswer: one answer, its history, or one open question
│   ├── enums.py                        # AnswerState
│   └── exceptions/                     # The SEInvalidInterviewAnswerException family
├── findings/                           # ScanFinding: a value the scan proposes
│   ├── finding.py                      # ScanFinding: harness key, value and source
│   └── exceptions/                     # The SEInvalidScanFindingException family
├── markers/                            # ScanMarker: a file that tells the scan a value
│   ├── marker.py                       # ScanMarker: file, harness key and value
│   └── exceptions/                     # The SEInvalidScanMarkerException family
├── questions/                          # InterviewQuestion: one question with its options
│   ├── question.py                     # InterviewQuestion: id, topic, position, text and options
│   ├── exceptions/                     # The SEInvalidInterviewQuestionException family
│   └── options/                        # QuestionOption: one choice of a question
│       ├── question_option.py          # QuestionOption: id, label, recommended and proposed_from
│       └── exceptions/                 # The SEInvalidQuestionOptionException family
├── records/                            # InterviewRecord, its RecordStatus and its confirmation
│   ├── enums.py                        # RecordStatus
│   ├── record.py                       # InterviewRecord: the record of one interview
│   └── exceptions/                     # The SEInvalidInterviewRecordException family
├── topics/                             # InterviewTopic, its InterviewPart and TopicState
│   ├── enums.py                        # InterviewPart and TopicState
│   ├── topic.py                        # InterviewTopic: one topic with its answers
│   └── exceptions/                     # The SEInvalidInterviewTopicException family
└── .graphify/                          # The code graph and its report
```

## 🚀 Usage

The models are built from the data of the interview, and their validators run on construction:

```python
from datetime import date

from hscaffold.models.interviews.answers.answer import InterviewAnswer
from hscaffold.models.interviews.answers.enums import AnswerState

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
uv run pytest tests/contracts/interview_skills -n 2
```

The models are exercised through the setup module that builds them, so its tests cover them as well. Its README gives
the commands that run the interview's checks.

## 📖 Related documentation

- [F11, the requirements interview](../../../../docs/specs/02-functional/f11-requirements-interview/README.md), with its data, business rules and screens.
- [`modules/setup/`](../../modules/setup/README.md), the module that builds and reads these models.
- [D30, the requirements interview is a skill](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
