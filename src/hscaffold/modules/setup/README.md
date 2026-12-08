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
  <b>The setup module</b> starts a project on the harness. Its <b>requirements interview</b> reads the question
  <b>catalogue</b> shipped with the tool, adds the fragments of the chosen language packs, selects the topics a project
  is asked, and asks the person one question at a time. It proposes what an existing folder already shows, and records
  every answer in <b>one file</b>, <code>docs/INTERVIEW.md</code>. Nothing is decided for the person: a proposal stays
  a proposal until the person chooses it.
</p>

> [!NOTE]
> **Status:** `hscaffold interview` starts the requirements interview: it installs the skill, scans the folder and
> creates the record with the proposals. Its start, the read-only proposal scan, the skill install, the answer recorder
> and the record file are built by ticket `T2.11`. The question screen and the recorder's choices are built too, but
> the flow does not call them yet. The data of the catalogue, its packs' fragments, its technical coverage and the
> topic selection are built by ticket `T2.10`, and the flow reads them once the catalogue is wired in. The wizard of
> `hscaffold init`, its summary, the generation and the resume come in the later tickets of phase P2 of the
> [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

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

This folder holds the setup of a project: the steps that run before the harness manages its files. It holds the
requirements interview, in two parts. The first part reads the data of the interview: the catalogue, the packs'
fragments and the technical coverage, with their checks. The second part runs the flow itself, in
[`interviews/`](interviews/), which the person starts with `hscaffold interview`, through the
[command class](../../commands/interviews/interview.py). The flow is run by [`Interview`](interviews/interview.py).

The folder sits in the `hscaffold` package of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md).
It imports the models of [`models/interview/`](../../models/interview/README.md), the lifecycle toolsets of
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
| The question catalogue, its technical part and the technical coverage | [E-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md), [E-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md), [E-F11-05](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md) |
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
- **The technical catalogue covers every technical topic of SimpleERP.** The [technical coverage](../../../../docs/specs/02-functional/f11-requirements-interview/technical-coverage.md)
  lists each SimpleERP topic with the catalogue topics that cover it, or the reason none does. The check refuses a
  gap that has no reason ([BR-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)).
- **One question at a time.** The question screen, once the catalogue feeds the flow, prints one question with its
  options, the recommended one first, and a free-text option ([BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
- **Graphical interface topics are asked only of a project that has one.** The selection holds a topic that names
  `gui` only when the project declares a graphical interface ([BR-F11-05](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md)).
- **The record is the one source of the answers.** `docs/INTERVIEW.md` holds every topic and its answers, and the
  [interview record](../../models/interview/README.md) that the engine reads back ([E-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)).
- **An existing record is kept.** A second run does not overwrite a record that already exists, so running the
  interview again does nothing twice ([REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **Without a terminal, nothing is read or written.** The command refuses with the non-interactive error
  ([REQ-T09-02](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).

## ⚙️ How it works

```mermaid
flowchart TD
    catalog[catalogs/functional.yaml and technical.yaml] --> cfile[CatalogFile]
    packs[Each pack's interview.yaml] --> ffile[FragmentFile]
    ffile --> cfile
    cfile --> select[TopicSelection: the topics this project is asked]
    facts[ProjectFacts: gui, existing, modules, languages, answers] --> select
    coverage[coverages/simpleerp.yaml] --> cov[CoverageFile]
    cov --> check{Every topic covered or explained?}
    cfile --> check
    select --> flow[Interview flow]
```

The data of the interview is read through one base class, and each file has its own reader:

1. **Read and validate.** [`InterviewFile`](interview_file.py) reads one YAML file of the interview into its model. It
   checks that the file exists and is a file, that it is UTF-8 text and valid YAML, and that its data validates against
   the model. Each failure raises its error of the [`SEInterviewError`](exceptions/interview_errors.py) family:
   `SEInterviewFileMissing`, `SEInterviewFileUnreadable`, `SEInterviewFileUnparsable` and `SEInterviewFileInvalid`.
2. **Load the catalogue.** [`CatalogFile`](catalogs/catalog_file.py) reads the functional and the technical part of
   the catalogue, [`catalogs/functional.yaml`](catalogs/functional.yaml) and [`catalogs/technical.yaml`](catalogs/technical.yaml),
   and joins them. It refuses two parts that carry different versions with `SEInterviewVersionMismatch`.
3. **Add the packs.** [`FragmentFile`](fragments/fragment_file.py) reads a language pack's `interview.yaml` and adds
   what it names to the catalogue. A fragment adds options and questions and never removes one. It refuses an unknown
   topic or question, or an added question whose ID the topic already holds, with `SEInterviewFragmentRefused`.
4. **Check the technical coverage.** [`CoverageFile`](coverages/coverage_file.py) reads
   [`coverages/simpleerp.yaml`](coverages/simpleerp.yaml). Its `uncovered()` check lists each SimpleERP topic that no
   catalogue topic covers and that gives no reason for the gap, so that the check passes only when every topic is
   covered or explained.
5. **Select the topics.** [`TopicSelection`](topics/topic_selection.py) decides which topics, questions and options a
   project is asked, from the [`ProjectFacts`](../../models/interview/project_facts/project_facts.py) of the project.
   The catalogue passed in is never changed: each selected topic is a copy.

### The topic conditions

A topic or a question names when it is asked with a condition: terms joined by `and` or `or`, with no parentheses. The
terms are read by [`TopicSelection`](topics/topic_selection.py), and each one holds as follows:

| Term | Holds when |
| --- | --- |
| `always` | Always |
| `gui` | The project declares a graphical interface |
| `existing` | The project is an existing one |
| `module:<name>` | The module `<name>` is on in the project |
| `language:<name>` | The language pack `<name>` is chosen |
| `answer:<topic-id>` | The answer of the topic `<topic-id>` opens the topic |

### The interview flow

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
from: `catalogue_version()`, `topics()` and `questions(topic_id)`. The catalogue above fills it. Until the flow is wired
to it, the flow only installs the skill and writes the record, so the questions are not yet asked.

### The parts ready for the catalogue

These parts are built and tested, but [`Interview.interview()`](interviews/interview.py) does not call them yet.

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

Every error of the interview flow is an [`SEInterviewError`](interviews/exceptions/interview_errors.py) with its exit
code: `SEInterviewMarkersUnreadable`, `SEInterviewOptionUnknown`, `SEInterviewReasonMissing`,
`SEInterviewRecordUnwritable`, `SEInterviewToolMissing` and `SEInterviewTopicUnknown`. The errors of the data files
are the other [`SEInterviewError`](exceptions/interview_errors.py) family, and they are listed in the
[data section](#the-interview-flow).

## 🕸️ Code graph

![graphify graph of setup](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. The [graph report](.graphify/GRAPH_REPORT.md) lists its
communities and its most connected nodes.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup
```

## 📁 Structure

```text
setup/
├── README.md                       # This page
├── __init__.py
├── interview_file.py               # InterviewFile: reads one YAML file of the interview into its model
├── catalogs/
│   ├── catalog_file.py             # CatalogFile: the functional and technical catalogue, joined
│   ├── functional.yaml             # The functional topics
│   └── technical.yaml              # The technical topics
├── coverages/
│   ├── coverage_file.py            # CoverageFile: reads the coverage and checks it against a catalogue
│   └── simpleerp.yaml              # The technical coverage of SimpleERP
├── exceptions/
│   └── interview_errors.py         # The SEInterviewError family of the data files
├── fragments/
│   └── fragment_file.py            # FragmentFile: a language pack's interview.yaml, added to a catalogue
├── topics/
│   └── topic_selection.py          # TopicSelection: the topics, questions and options a project is asked
└── interviews/                     # The requirements interview flow
    ├── interview.py                # Interview: the flow of hscaffold interview
    ├── answers/
    │   └── interview_answer_recorder.py  # AnswerRecorder: turns each choice into an answer
    ├── exceptions/
    │   └── interview_errors.py     # The SEInterviewError family of the flow, with exit codes
    ├── proposals/
    │   ├── interview_proposal_scan.py    # ProposalScan: read-only proposals from the folder
    │   └── proposal-markers.yaml   # The markers the scan looks for
    ├── questions/
    │   └── interview_question_screen.py  # QuestionScreen: one question in plain text
    ├── records/
    │   └── interview_record_file.py      # InterviewRecordFile: docs/INTERVIEW.md
    ├── skills/
    │   └── interview_skill_install.py    # InterviewSkillInstall: the missing interview skills
    └── sources/
        └── interview_source.py     # QuestionSource: the protocol the catalogue fills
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
- [The question catalogue](../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md) and [the technical coverage](../../../../docs/specs/02-functional/f11-requirements-interview/technical-coverage.md).
- [D30, the requirements interview is a skill](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md), [D28, GUI mock-ups and screenshots](../../../../docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md) and [D3, language packs](../../../../docs/specs/06-decisions/product/d3-language-packs.md).
- [Command class of `hscaffold interview`](../../commands/interviews/interview.py) and its [models](../../models/interview/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
