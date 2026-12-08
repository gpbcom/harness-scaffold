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
  an invalid state cannot be built, and each state of an answer or a topic has the fields it needs.
</p>

> [!NOTE]
> **Status:** the models of the interview exist, built by ticket `T2.11`: the answer, the topic, the record, the
> question, the option, the finding and the marker, with their states and rules. The question catalogue that
> fills them comes with ticket `T2.10`. The models are read by [`modules/setup/`](../../modules/setup/README.md), which
> runs the interview, and checked by the tests of [`tests/contracts/`](../../../../tests/contracts/README.md).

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
| The answer of the interview, with its state | [E-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md) |
| The interview record of a project | [E-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md) |
| Every topic is answered, left open or not applicable, with its reason | [BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md) |
| A proposal stays a proposal until the person chooses it | [BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) |
| One question at a time, with the recommended option first | [BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) |
| The question on the screen | [S-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) |
| The interview is a skill of the AI coding tool | [D30](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md) |

## 💼 Business logic

- **An answer says who gave it, or where it came from.** An answered answer names its author (`given_by`), a proposed
  one names who proposed it (`proposed_by`) and the file it comes from (`source`), and an open or not-applicable one carries its reason
  ([BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md),
  [BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- **A topic that is open or not applicable says why.** `InterviewTopic` refuses the state without a reason
  ([BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **A question offers two to four options, or none for free text.** `InterviewQuestion` checks the count, that no two options share
  an id, and that at most one option is proposed and at most one recommended. A proposed option comes first; without
  one, the recommended option comes first
  ([BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
- **A record lists each topic once,** and every answer belongs to the topic that holds it.
- **A proposal is never an answer.** `InterviewRecord.decisions` gives only the answered topics, and `proposals`
  gives the answers still proposed, so that the person sees what is still to confirm.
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
   and `validate_state_fields` checks the fields that each state needs.
4. **The topic.** [`InterviewTopic`](topics/topic.py) groups its answers, with its
   [`InterviewPart`](topics/enums.py) (`functional` or `technical`) and its [`TopicState`](topics/enums.py): `pending`,
   `in-progress`, `to-review`, `answered`, `open` or `not-applicable`. Its `validate_topic` checks the reason and that
   every answer belongs to it.
5. **The record.** [`InterviewRecord`](records/record.py) holds the project name, its `RecordStatus` (`draft`,
   `in-review` or `confirmed`), the catalogue version, the start date, the AI tool and the topics, with no two topics
   of one id. Its `decisions`, `proposals`, `open_topics` and `not_applicable_topics` properties, and its `topic` method, read it.

### The states

| Model | States | Rule |
| --- | --- | --- |
| `AnswerState` | `answered`, `proposed`, `open`, `not-applicable` | `answered` needs `answer` and `given_by`, `proposed` needs `answer` and `proposed_by`, `open` and `not-applicable` need `reason` |
| `TopicState` | `pending`, `in-progress`, `to-review`, `answered`, `open`, `not-applicable` | `open` and `not-applicable` need a `reason`; the other states take none |
| `RecordStatus` | `draft`, `in-review`, `confirmed` | The status of the record, from its draft to its confirmation |
| `InterviewPart` | `functional`, `technical` | The part a topic belongs to, from the functional and technical requirements |

### The rules and the errors

Every model raises its own exception from its grouped file, with the field it refuses in its name. The exceptions are
grouped by model in `exceptions/` folders, under a base `SEInvalid<Model>Exception`, and re-exported by each package.
For example, `SEInterviewAnswerNoReason` is raised when an open or not-applicable answer has no reason, and
`SEInterviewRecordDuplicateTopic` when two topics share one id. The models never log: they raise.

## 🕸️ Code graph

![graphify graph of interviews](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `InterviewAnswer` (20
edges), the exceptions of the answers, `InterviewRecord` (18), `InterviewQuestion` (16) and `InterviewTopic` (16). The
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/interviews
```

## 📁 Structure

```text
src/hscaffold/models/interviews/
├── README.md                           # This page
├── __init__.py                         # Makes the folder a package
├── answers/                            # InterviewAnswer and its AnswerState
│   ├── answer.py                       # InterviewAnswer: one answer, or one open question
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
├── records/                            # InterviewRecord and its RecordStatus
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
exception.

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
