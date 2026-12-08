<p align="center">
  <h1 align="center">🧰 <code>setup/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The setup module</b> starts a project on the harness. Its <b>requirements interview</b> asks the person one
  question at a time, proposes what an existing folder already shows, and records every answer in
  <b>one file</b>, <code>docs/INTERVIEW.md</code>. Nothing is decided for the person: a proposal stays a proposal
  until the person chooses it.
</p>

> [!NOTE]
> **Status:** `hscaffold interview` starts the requirements interview: it installs the skill, scans the folder and
> creates the record with the proposals. Its start, the read-only proposal scan, the skill install, the answer recorder
> and the record file are built by ticket `T2.11`. The question screen and the recorder's choices are built too, but
> the flow does not call them yet. The question catalogue, which fills the `QuestionSource`, comes with ticket `T2.10`. The wizard of `hscaffold init`, its summary, the generation
> and the resume come in the later tickets of phase P2 of the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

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

This folder holds the setup of a project: the steps that run before the harness manages its files. Today it holds one
flow, the requirements interview, in [`interviews/`](interviews/). The person starts it with
`hscaffold interview`, through the [command class](../../commands/interviews/interview.py), and the flow is run by
[`Interview`](interviews/interview.py). The folder sits in the `hscaffold` package of the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md). It imports the models of
[`models/interviews/`](../../models/interviews/README.md), the lifecycle toolsets of
[`modules/lifecycle/`](../lifecycle/README.md), the harness configuration reader and the terminal kit. Nothing in this
folder is shipped to the AI coding tools: they only read the skill it installs and the record it writes.

| Delivers | Specification |
| --- | --- |
| Start the requirements interview on an empty or an existing project | [UC-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) |
| Define the functional requirements, one question at a time | [UC-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md) |
| Define the technical requirements | [UC-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md) |
| Interview the team of an existing project, from what the folder shows | [UC-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) |
| Every topic is answered, left open or not applicable, with its reason | [BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md) |
| Only the person answers: a proposal stays a proposal until chosen | [BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) |
| One question at a time, with its options and the recommended one first | [BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) |
| The interview record and the answer data | [E-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md) |
| The question screen | [S-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) |
| The interview is a skill of the AI coding tool, not a program | [D30](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md) |

## 💼 Business logic

- **Nothing is decided for the person.** A value found in the folder is proposed, with its source, and it counts as an
  answer only once the person chooses it ([BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
  The scan reads the folder and changes none of its files.
- **No topic is silently skipped.** A topic is answered, left open or not applicable, and the last two carry their
  reason ([BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
  The recorder refuses a blank reason.
- **One question at a time.** The question screen, once the catalogue feeds the flow, prints one question with its
  options, the recommended one first, and a free-text option ([BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
- **The record is the one source of the answers.** `docs/INTERVIEW.md` holds every topic and its answers, and the
  [interview record](../../models/interviews/README.md) that the engine reads back ([E-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)).
- **An existing record is kept.** A second run does not overwrite a record that already exists, so running the
  interview again does nothing twice ([REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **Without a terminal, nothing is read or written.** The command refuses with the non-interactive error
  ([REQ-T09-02](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).

## ⚙️ How it works

```mermaid
flowchart TD
    start[hscaffold interview] --> tty{Terminal?}
    tty -- no --> refuse[Refuse, write nothing]
    tty -- yes --> config{harness.yaml?}
    config -- yes --> skill[InterviewSkillInstall: write the missing skills]
    config -- no --> noconfig[Say so, no skill written]
    skill --> record[InterviewRecordFile: create docs/INTERVIEW.md]
    noconfig --> record
    scan[ProposalScan: read the folder] --> record
    scan --> proposals[Print each proposal with its source]
    record --> next[Print the next step for each tool]
```

The interview flow, in the order it runs in [`Interview.interview()`](interviews/interview.py):

1. **Refuse without a terminal.** The flow checks the console first. With no terminal it logs an error and raises
   `SETerminalNonInteractiveError`, and nothing is read or written.
2. **Read the configuration.** When `harness.yaml` exists, [`HarnessConfigFile`](../../config/harness_config_file.py)
   loads it. Without it, the flow says that no skill is written and goes on.
3. **Install the skill.** [`InterviewSkillInstall`](interviews/skills/interview_skill_install.py) renders the
   `interview` skill of each configured AI coding tool, in each scope, and writes only the files that are missing. An
   existing file is never replaced here.
4. **Scan the folder, read only.** [`ProposalScan`](interviews/proposals/interview_proposal_scan.py) reads the markers
   of [`proposal-markers.yaml`](interviews/proposals/proposal-markers.yaml). For each marker whose file exists, it
   proposes a `ScanFinding` with its source. It also tells whether the folder holds a project at all, ignoring `.git`
   and `harness.yaml`. It writes nothing.
5. **Create the record.** [`AnswerRecorder`](interviews/answers/interview_answer_recorder.py) and
   [`InterviewRecordFile`](interviews/records/interview_record_file.py) build the new record, with every topic pending
   and the findings proposed. The file is written atomically, and an existing `docs/INTERVIEW.md` is kept as it is.
6. **Print the proposals.** Each finding is printed with its key, its value and its source. When the folder holds a
   project and no marker matched, the flow says so. The flow then prints the next step for each tool.

### The question source

[`QuestionSource`](interviews/sources/interview_source.py) is the protocol the interview reads its topics and questions
from: `catalogue_version()`, `topics()` and `questions(topic_id)`. Ticket `T2.10` provides the catalogue that fills it.
Until then, the flow only installs the skill and writes the record, so the questions are not yet asked.

### The parts ready for the catalogue

These parts are built and tested, but [`Interview.interview()`](interviews/interview.py) does not call them yet. The
catalogue of ticket `T2.10` brings them into the flow.

- [`QuestionScreen`](interviews/questions/interview_question_screen.py) prints one question at a time: the topic, the
  position, the text, the options with `(Recommended)` and `(Proposed, from ...)` marks, and the free-text option `0`.
- [`AnswerRecorder`](interviews/answers/interview_answer_recorder.py) turns each choice of the person into an answer of
  its topic: `choose` for an option, `type_answer` for a typed answer, `leave_open` and `not_applicable` for a topic
  with its reason. It refuses a topic that names no reason. `propose` records a proposal, which stays one until chosen.

### The record file

`docs/INTERVIEW.md` is written by [`InterviewRecordFile`](interviews/records/interview_record_file.py) alone. It holds
a section for each topic, with a table of its answers and a `(Proposed)` mark on each answer still proposed, then the
proposals to confirm, and a machine-readable block that the engine reads back. The block is named `interview-record`.

### Errors and exit codes

Every error of the interview is an [`SEInterviewError`](interviews/exceptions/interview_errors.py) with its exit code:
`SEInterviewMarkersUnreadable`, `SEInterviewOptionUnknown`, `SEInterviewReasonMissing`,
`SEInterviewRecordUnwritable`, `SEInterviewToolMissing` and `SEInterviewTopicUnknown`.

## 🕸️ Code graph

![graphify graph of setup](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `InterviewRecordFile` (16
edges), `AnswerRecorder` (14), `Interview` (12), `SEInterviewError` (9) and `QuestionSource` (8). The
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup
```

## 📁 Structure

```text
setup/
├── README.md                       # This page
├── __init__.py
└── interviews/                     # The requirements interview
    ├── interview.py                # Interview: the flow of hscaffold interview
    ├── answers/
    │   └── interview_answer_recorder.py  # AnswerRecorder: turns each choice into an answer
    ├── exceptions/
    │   └── interview_errors.py     # The SEInterviewError family, with exit codes
    ├── proposals/
    │   ├── interview_proposal_scan.py    # ProposalScan: read-only proposals from the folder
    │   └── proposal-markers.yaml   # The markers the scan looks for
    ├── questions/
    │   └── interview_question_screen.py  # QuestionScreen: one question in plain text
    ├── records/
    │   └── interview_record_file.py      # InterviewRecordFile: docs/INTERVIEW.md
    ├── skills/
    │   └── interview_skill_install.py    # InterviewSkillInstall: the missing interview skills
    ├── sources/
    │   └── interview_source.py     # QuestionSource: the protocol the catalogue fills
    └── .graphify/                  # The code graph and its report
```

## 🚀 Usage

```bash
hscaffold interview              # every AI coding tool of harness.yaml
hscaffold interview --tool codex # one tool only
```

The command runs from a terminal in the project folder. It prints the proposals and the next step for each tool, and
the person then talks with the AI coding tool, whose `interview` skill asks the questions.

## ✅ Testing

```bash
uv run pytest tests/contracts/interview_skills -n 2
```

The skill contract ([`tests/contracts/interview_skills/`](../../../../tests/contracts/README.md)) checks
that each tool gets its skill at its paths, that the manifest lists it and that the doctor finds no fault with it.

## 📖 Related documentation

- [F11, the requirements interview](../../../../docs/specs/02-functional/f11-requirements-interview/README.md), with its use cases, business rules, data and screens.
- [D30, the requirements interview is a skill](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md).
- [Command class of `hscaffold interview`](../../commands/interviews/interview.py) and its [models](../../models/interviews/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
