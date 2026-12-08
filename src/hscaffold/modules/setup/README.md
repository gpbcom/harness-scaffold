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
  <b>The setup module</b> starts a project on the harness. Its <b>setup wizard</b> runs <code>hscaffold init</code>: it
  checks the terminal, the machine and the folder, then asks six steps in order, and keeps every answer <b>in memory</b>.
  Nothing is written until the summary is confirmed. The module also holds the <b>requirements interview</b>, which reads
  the question <b>catalogue</b> and records every answer in <b>one file</b>, <code>docs/INTERVIEW.md</code>.
</p>

> [!NOTE]
> **Status:** the wizard runs from the welcome screen to the modules step: [`SetupWizard.init()`](wizards/wizard.py)
> returns the answers in memory and writes no file. The summary and `harness.yaml` (T2.06), the generation of the
> skeleton and the harness (T2.07), the replay from `--config harness.yaml` (T2.08) and the resume of an interrupted
> setup (T2.09) come in the next tickets of phase P2 of the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).
> The requirements interview is built by tickets T2.10 and T2.11, and its flow is described below.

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

This folder holds the steps that run before the harness manages its files. Its first part is the setup wizard of
`hscaffold init`, a flow of screens and questions that ends, for now, at the modules step. Its second part is the
requirements interview, whose data is read here and whose flow runs in [`interviews/`](interviews/), started by
`hscaffold interview`.

The wizard is [`SetupWizard`](wizards/wizard.py). It reads the registry of the packs and the environment, asks through
the [terminal](../../terminal/README.md) and keeps its answers in a [`WizardAnswers`](../../models/setup/wizard_answers/wizard_answers.py)
model. It is not a runnable: its public method is `init`.

The folder sits in the `hscaffold` package of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md),
with its command under [`commands/`](../../commands/README.md). It delivers the first use cases of the project setup:

| Delivers | Specification |
| --- | --- |
| Start the setup wizard: the welcome screen, the machine check and the folder check | [UC-F1-01](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [S-F1-01](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md) |
| Choose the languages, and the toolchain of a pack that declares several | [UC-F1-02](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md), [D39](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) |
| Choose the git host and the project management tool | [UC-F1-03](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md) |
| Choose the AI coding tools and their scope | [UC-F1-04](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md) |
| Choose the modules | [UC-F1-05](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md) |
| Each wizard step, with its header and its done line | [S-F1-02](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md) |
| Nothing is written before the summary is confirmed | [BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md) |
| `init` refuses a folder that holds a project | [BR-F1-04](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md) |
| A technical answer already given is not asked again | [BR-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md) |
| The requirements interview: its use cases, catalogue and record | [UC-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), [UC-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) |

## 💼 Business logic

- **Nothing is written before the summary is confirmed.** The wizard holds its answers in memory. A cancelled setup,
  with Ctrl+C, writes nothing and says so ([BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
- **A folder that holds a project is refused before any question.** The folder check names the folder and stops the
  setup ([BR-F1-04](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)).
- **A missing prerequisite stops the setup early.** The machine check refuses when Git is missing or the folder cannot
  be written (`SESetupFolderUnwritableError`), before the first question.
- **No credential is kept as a project setting.** A value typed as a setting that looks like a credential is spotted,
  and it is never logged ([BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
- **Each language pack chooses its toolchain.** A pack that declares several toolchains asks which one to use. The first
  one it declares is the default ([D39](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)).
- **An answer of the interview is kept, not asked again.** A technical answer given in the interview is checked and
  shown by the wizard instead of being asked again ([BR-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).
- **Nothing is decided for the person.** A value found in the folder is proposed, with its source, and it counts as an
  answer only once the person chooses it ([BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- **No topic is silently skipped.** A topic is answered, left open or not applicable, and the last two carry their
  reason ([BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **The technical catalogue covers every technical topic of SimpleERP.** The check refuses a gap that has no reason
  ([BR-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)).
- **Without a terminal, nothing is asked or written.** The command refuses with the non-interactive error
  ([REQ-T09-02](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).

## ⚙️ How it works

The wizard runs in the order of [`SetupWizard.init()`](wizards/wizard.py). Each stage stops the flow on a refusal, and
Ctrl+C at any point ends it with the cancelled line and no file written.

```mermaid
flowchart TD
    start([hscaffold init FOLDER]) --> tty{Terminal?}
    tty -- no --> refuse[SESetupNoTerminalError: asks nothing]
    tty -- yes --> welcome[Welcome screen and version]
    welcome --> machine[MachineCheck: system, terminal, Git, write access]
    machine -- refused --> stop1[Setup error, exit code]
    machine -- passed --> folder[FolderCheck: project or finished setup?]
    folder -- refused --> stop2[Setup error, exit code]
    folder -- passed --> wait[Wait for Enter]
    wait --> answers[InterviewAnswers: kept answers of the interview]
    answers --> s1[1 Project]
    s1 --> s2[2 Languages and toolchain]
    s2 --> s3[Step 3 of 5: Git host]
    s3 --> s4[Step 3 of 5: Management tool]
    s4 --> s5[Step 4 of 5: AI coding tools]
    s5 --> s6[Step 5 of 5: Modules]
    s6 --> mem[(WizardAnswers in memory)]
    mem --> next[Summary and harness.yaml: T2.06]
```

1. **Check the terminal.** [`SetupWizard.init()`](wizards/wizard.py) asks the console whether it is interactive. Without a
   terminal it logs an error and raises `SESetupNoTerminalError`, and asks nothing.
2. **Show the welcome screen.** [`WelcomeScreen`](welcomes/welcome_screen.py) writes the header, the version and the
   introduction, then the results of the machine check.
3. **Check the machine.** [`MachineCheck`](machines/machine_check.py) probes the tools the harness needs and tests the
   write access of the folder, or of its nearest existing parent. A refused result raises its setup error before any
   question.
4. **Check the folder.** [`FolderCheck`](folders/folder_check.py) looks at the folder. A folder that holds a project, or a
   finished setup, is refused, and the screen names the folder.
5. **Wait for Enter.** The screen writes its start line and reads one line.
6. **Read the interview answers.** [`InterviewAnswers`](interviews/interview_answers.py) reads the answers already given
   in the requirements interview, if any, and checks each one. The steps keep and show a valid answer, and ask the
   others.
7. **Run the six steps in order.** Each step is a [`WizardStep`](steps/step.py): it writes its header, asks its
   questions or keeps the interview answer, then writes its done line.
   - [`ProjectStep`](projects/project_step.py): the project name and its settings.
   - [`LanguageStep`](languages/language_step.py): the language packs. For a pack with several toolchains it asks
     [`ToolchainQuestion`](toolchains/toolchain_question.py), which holds the first toolchain as the default.
   - [`GitHostStep`](git_hosts/git_host_step.py): the git host.
   - [`ManagementToolStep`](management_tools/management_tool_step.py): the project management tool. A typed token is
     checked by [`TokenCheck`](tokens/token_check.py), which warns and never logs the value.
   - [`AiToolStep`](ai_tools/ai_tool_step.py): the AI coding tools and their scope.
   - [`ModuleStep`](modules/module_step.py): the modules this version builds.
8. **Keep the answers in memory.** Each step returns new answers, and the wizard holds the last ones in its
   `answers` attribute. Nothing is written: the summary and `harness.yaml` come next.

### Errors and exit codes

Every setup error is an [`SESetupError`](exceptions/setup_errors.py) with its exit code. A usage error, such as a
missing terminal, an invalid answer or an unknown toolchain, exits with `ExitCode.USAGE`. A refused machine, folder or
pack exits with `ExitCode.FAILURE`. Ctrl+C exits with `ExitCode.CANCELLED`.

| Error | Exit code | Raised when |
| --- | --- | --- |
| `SESetupNoTerminalError` | `USAGE` | There is no terminal to ask on |
| `SESetupInterviewAnswerInvalidError` | `USAGE` | A kept interview answer is invalid |
| `SESetupToolchainUnknownError` | `USAGE` | The toolchain is not one the pack declares |
| `SESetupGitMissingError` | `FAILURE` | Git is not on the path |
| `SESetupFolderUnwritableError` | `FAILURE` | The folder cannot be written |
| `SESetupFolderAlreadySetUpError` | `FAILURE` | The folder holds the manifest of a finished setup |
| `SESetupFolderHoldsProjectError` | `FAILURE` | The folder holds a project that is not set up |
| `SESetupNoAiToolError` | `FAILURE` | No AI coding tool adapter is installed |
| `SESetupNoPackError` | `FAILURE` | No pack is installed |

### The requirements interview

The interview is a skill of the AI coding tool, not a program ([D30](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md)).
Its data is read here, and its flow is in [`interviews/`](interviews/), run by
[`Interview.interview()`](interviews/interview.py):

1. **Refuse without a terminal.** With no terminal it logs an error and raises `SETerminalNonInteractiveError`.
2. **Read the configuration.** When `harness.yaml` exists, [`HarnessConfigFile`](../../config/harness_config_file.py)
   loads it.
3. **Install the skill.** [`InterviewSkillInstall`](interviews/skills/interview_skill_install.py) writes the missing
   `interview` skills of each configured AI coding tool. An existing file is never replaced.
4. **Scan the folder, read only.** [`ProposalScan`](interviews/proposals/interview_proposal_scan.py) reads the markers of
   [`proposal-markers.yaml`](interviews/proposals/proposal-markers.yaml) and proposes each finding with its source.
5. **Create the record.** [`AnswerRecorder`](interviews/answers/interview_answer_recorder.py) and
   [`InterviewRecordFile`](interviews/records/interview_record_file.py) write `docs/INTERVIEW.md` atomically. An existing
   record is kept as it is.
6. **Print the proposals.** Each finding is printed with its key, its value and its source, then the next step for each tool.

The data files are read by [`InterviewFile`](interview_file.py), with one reader per file: [`CatalogFile`](catalogs/catalog_file.py)
joins the functional and technical catalogues, [`FragmentFile`](fragments/fragment_file.py) adds a language pack's
fragment without ever removing a question, and [`CoverageFile`](coverages/coverage_file.py) checks the technical
coverage. [`TopicSelection`](topics/topic_selection.py) decides which topics a project is asked, from its facts, and
never changes the catalogue passed in. Its conditions are `always`, `gui`, `existing`, `module:<name>`, `language:<name>`
and `answer:<topic-id>`.

The errors of the data files are the [`SEInterviewError`](exceptions/interview_errors.py) family, and the errors of the
flow are listed in [`interviews/exceptions/`](interviews/exceptions/interview_errors.py) with their exit codes.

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
├── README.md                 # This page
├── __init__.py
├── interview_file.py         # InterviewFile: reads one YAML file of the interview into its model
├── ai_tools/                 # AiToolStep: the AI coding tools and their scope
├── catalogs/                 # CatalogFile, and the functional and technical catalogues
├── coverages/                # CoverageFile, and the technical coverage of SimpleERP
├── exceptions/               # SESetupError family, and the interview data errors
├── folders/                  # FolderCheck: the folder of the setup
├── fragments/                # FragmentFile: a language pack's interview fragment
├── git_hosts/                # GitHostStep: the git host
├── interviews/               # The requirements interview flow, and its answers
├── languages/                # LanguageStep: the language packs
├── machines/                 # MachineCheck: the tools and the write access
├── management_tools/         # ManagementToolStep: the project management tool
├── modules/                  # ModuleStep: the modules this version builds
├── projects/                 # ProjectStep: the project name and settings
├── steps/                    # WizardStep: the base of the six steps
├── tokens/                   # TokenCheck: spots a typed credential
├── toolchains/               # ToolchainQuestion: the toolchain of a pack
├── topics/                   # TopicSelection: the topics a project is asked
├── welcomes/                 # WelcomeScreen: the first screen of hscaffold init
└── wizards/                  # SetupWizard: the flow of hscaffold init
```

## 🚀 Usage

```bash
hscaffold init [FOLDER]          # the setup wizard, in FOLDER or the current folder
hscaffold interview              # the requirements interview, every AI coding tool of harness.yaml
hscaffold interview --tool codex # one tool only
```

`hscaffold init` runs from an interactive terminal. It asks the six steps and then stops, until the summary of
T2.06 is built. The command class is in [`commands/`](../../commands/README.md) and calls the wizard, so it holds no
logic.

## ✅ Testing

```bash
uv run pytest tests/setup -n 2
uv run pytest tests/contracts/interview_skills -n 2
```

`tests/setup/` runs the wizard, its steps and its checks. The skill contract
([`tests/contracts/interview_skills/`](../../../../tests/contracts/README.md)) checks that each tool gets its skill at its
paths, that the manifest lists it and that the doctor finds no fault with it.

## 📖 Related documentation

- [F1, the project setup](../../../../docs/specs/02-functional/f01-project-setup/README.md), with its use cases, screens and business rules.
- [F11, the requirements interview](../../../../docs/specs/02-functional/f11-requirements-interview/README.md), with its use cases, business rules, data and screens.
- [The question catalogue](../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md) and [the technical coverage](../../../../docs/specs/02-functional/f11-requirements-interview/technical-coverage.md).
- [D30, the requirements interview is a skill](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md), [D39, the toolchain is chosen per pack](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) and [D3, language packs](../../../../docs/specs/06-decisions/product/d3-language-packs.md).
- [Command classes](../../commands/README.md) and the [interview models](../../models/interview/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
