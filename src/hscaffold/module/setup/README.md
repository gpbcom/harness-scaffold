<p align="center">
  <h1 align="center">🧰 <code>setup/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The setup module</b> starts a project on the harness. Its <b>setup wizard</b> runs <code>hscaffold init</code>: it
  checks the terminal, the machine and the folder, then asks the steps in order, and keeps every answer <b>in memory</b>.
  Its <b>summary</b> of every file it would write, and the confirmation that writes <b>one file</b>, <code>harness.yaml</code>,
  only once the person confirms, are built here, and the command runs them. The module also holds the
  <b>requirements interview</b>, which reads the question
  <b>catalogue</b> and records every answer in <b>one file</b>, <code>docs/INTERVIEW.md</code>.
</p>

> [!NOTE]
> **Status:** the facilitation of a topic ([UC-F11-08](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md)) is built and tested, but not wired yet: `hscaffold interview --facilitate` and the `interview.facilitation` and `interview.panel` keys are Proposed, and no flow calls it.
>
> `hscaffold init` runs the whole setup: the wizard, the summary with its edit loop, and the confirmation
> that saves `harness.yaml` ([`summary.py`](init/summary/summary.py)), then the generation (T2.13, see
> [how it runs](#how-hscaffold-init-runs-from-start-to-finish)). T2.06 builds the summary and the confirmation. T2.09 builds the parts that make a setup resumable: the atomic writes, the state file
> `.hscaffold/setup.json`, the step run interface, the sequence that records each step, and the resume, which
> `hscaffold init` calls first. T2.07 builds the generation, [`SetupGeneration`](generation/generation.py), which plays the steps
> of the sequence and shows the done screen. T2.08 builds the replay from `--config harness.yaml`, [`SetupReplay`](init/replay/replay.py),
> which [`InitFlow`](init/init.py) picks instead of the wizard. T2.13 wires the wizard into the summary, the confirmation and the generation, and `--dry-run` comes with a
> later ticket of phase P2, in the
> [roadmap](../../../../docs/specs/00-vision/roadmap/README.md). The requirements interview is built by tickets T2.10
> and T2.11, and its flow is described below. T2.12 adds the check and coverage report, the resume, the review and
> confirmation, the revisit of a topic, and the carrying of the technical answers into `harness.yaml`. `Interview.dispatch`
> runs these modes, and `hscaffold interview` reaches them through `--report`, `--resume`, `--review` and `--topic`.
>
> The automerge job of the pipeline is rendered by [`AutomergeJobRender`](generation/pipeline/automerge/automerge.py),
> which fills the pull request check and the automerge job of each Git host (UC-F6-04). [`CiSettingsReport`](generation/pipeline/agent/agent.py)
> reports each configured AI tool that has no settings file for CI (REQ-T13-05). [`PipelineRender`](generation/pipeline/render.py)
> calls the first one for the CI step; no setup step calls the report yet, which comes with the ticket that uses it.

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
`hscaffold init`: a flow of screens and questions that ends with the answers in memory. Its summary and confirmation
are run by the command, which writes `harness.yaml` on yes. Its second part is the requirements interview, whose data is read here and whose flow runs in
[`interview/`](interview/), started by `hscaffold interview`.

The wizard is [`SetupWizard`](wizard/wizard.py). It reads the registry of the packs and the environment, asks through
the [terminal](../../core/terminal/README.md) and keeps its answers in a [`WizardAnswers`](../../model/module/setup/wizard/answer/answers.py)
model. It is not a runnable: its flow method is `init`, which `InitFlow` awaits.

The interview's record is the only state of the interview. [`InterviewRecordFile`](interview/record/record.py)
reads and writes `docs/INTERVIEW.md`, and every mode works on it: [`InterviewReport`](interview/mode/report/report.py)
prints its coverage, [`InterviewResume`](interview/mode/resume/resume.py) shows where it stopped,
[`InterviewReview`](interview/mode/review/review.py) confirms it, and [`InterviewRevisit`](interview/mode/revisit/revisit.py)
revisits one topic after a change. [`InterviewAnswers`](interview/answer/config/config.py) carries the technical
answers into `harness.yaml`, where the wizard reads them. [`Interview.dispatch()`](interview/interview.py) starts the mode asked for.

The replay is the other way into `hscaffold init`. Given `--config harness.yaml`, [`InitFlow`](init/init.py)
starts [`SetupReplay`](init/replay/replay.py), which reads the file, checks it and generates the project without a question.
It is the setup of [UC-F1-08](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md),
run in CI by [FL-F1-02](../../../../docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md).
With no registry given, `InitFlow` and its replay build one with the Git host contract of interface version 2 (`GitHostAdapter.CONTRACT`), so the shipped Git host adapters load.

The summary is built, shown and confirmed by [`SummaryFlow`](init/summary/summary.py). The folder sits in the `hscaffold` package of the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md), with its command under
[`command/`](../../command/README.md). It delivers the first use cases of the project setup:

| Delivers | Specification |
| --- | --- |
| Replay a setup from `harness.yaml`, asking no question | [UC-F1-08](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [FL-F1-02](../../../../docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md), [BR-F1-03](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md) |
| The file of the replay is validated, and its answers are checked against the registry | [I-T01-02](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [D39](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) |
| Start the setup wizard: the welcome screen, the machine check and the folder check | [UC-F1-01](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [S-F1-01](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md) |
| Choose the languages, and the toolchain of a pack that declares several | [UC-F1-02](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md), [D39](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) |
| Choose the git host and the project management tool | [UC-F1-03](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md) |
| Choose the AI coding tools and their scope | [UC-F1-04](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md) |
| Choose the modules | [UC-F1-05](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md) |
| Confirm the summary and save `harness.yaml` | [UC-F1-06](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [S-F1-03](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md) |
| Each wizard step, with its header and its done line | [S-F1-02](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md) |
| Generate the skeleton and the harness, step by step, with a progress bar per step and the done screen | [UC-F1-07](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [S-F1-04](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md), [S-F1-05](../../../../docs/specs/02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md) |
| Each step can run again and skips what is done | [BR-F1-05](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) |
| A managed file belongs to the tool, and an unmanaged one is never overwritten | [BR-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md) |
| Templates rendered with the project's configuration, a manifest of managed files, and overrides merged at every generation | [REQ-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md), [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md), [REQ-T07-03](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md) |
| Nothing is written before the summary is confirmed | [BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md) |
| Every answer is saved in `harness.yaml` | [BR-F1-02](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md) |
| No credential is ever written to `harness.yaml` | [BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) |
| `init` refuses a folder that holds a project | [BR-F1-04](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md) |
| A technical answer already given is not asked again | [BR-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md) |
| The requirements interview: its use cases, catalogue and record | [UC-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), [UC-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) |

## 💼 Business logic

- **Nothing is written before the summary is confirmed.** The wizard holds its answers in memory, and the summary lists
  every file before anything is written. A cancelled setup, with Ctrl+C, or a no, writes nothing and says so. The one
  thing made earlier is the project folder, with its missing parents, which `InitFlow` creates before the summary and
  removes again, deepest first and only when empty, unless the person says yes
  ([BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
- **Every answer is saved in one file.** On a yes, the answers go to `harness.yaml`, written atomically, so a crash never
  leaves a half-written file ([BR-F1-02](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)).
- **A toolchain is saved only when it is not the default.** Each language pack chooses its toolchain, and the first one it
  declares is the default ([D39](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)).
  A non-default toolchain is saved as `{id, toolchain}`, and the default is left out of the file.
- **No credential is kept as a project setting.** A value typed as a setting that looks like a credential is spotted,
  and it is never written or logged ([BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
- **A replay asks no question.** The file is the confirmation, so the summary is printed and the generation starts without
  a prompt, with or without a terminal ([BR-F1-03](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).
- **A replay checks the file before it writes.** A credential-like value is refused, every name is checked against the
  registry, and a folder that holds a project is refused
  ([BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md),
  [BR-F1-04](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)).
  A folder that is already set up is reported with exit code 0, and nothing is written.
- **Two sources cannot claim one file.** The summary finds every path claimed by two or more sources, and the confirmation
  sends the person back to the step that claimed it, without writing anything.
- **A folder that holds a project is refused before any question.** The folder check names the folder and stops the
  setup ([BR-F1-04](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)).
- **Nothing is generated before the summary is confirmed.** The generation starts from the saved `harness.yaml`, and a
  missing file stops it before anything is written
  ([BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
- **A managed file belongs to the tool.** A step that would write a file the manifest does not list stops, names the file
  and leaves it unchanged ([BR-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)).
- **A step is recorded only when its outcome is known.** It is `done` once its files are written, `failed` with its cause
  on an error, and `skipped` with its reason for an adapter that is not built yet, so a second run does what is left.
- **A project is rendered from its own answers.** Each template is filled with `harness.yaml`, and an override the person
  wrote is merged at every generation
  ([REQ-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md),
  [REQ-T07-03](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
- **A missing prerequisite stops the setup early.** The machine check refuses when Git is missing or the folder cannot
  be written (`SESetupFolderUnwritableError`), before the first question.
- **An answer of the interview is kept, not asked again.** A technical answer given in the interview is checked and
  shown by the wizard instead of being asked again ([BR-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).
- **Nothing is decided for the person.** A value found in the folder is proposed, with its source, and it counts as an
  answer only once the person chooses it ([BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- **No topic is silently skipped.** A topic is answered, left open or not applicable, and the last two carry their
  reason ([BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **The technical catalogue covers every technical topic of SimpleERP.** `CoverageFile.uncovered()` lists each row that names no covering topic and declares no gap, and each covering id the catalogue lacks
  ([BR-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)).
- **A record is draft, in review or confirmed, and only a person confirms it.** Review moves a finished record to
  in-review, and only a person's yes, with the name of who confirms, makes it confirmed. The agent never confirms
  ([UC-F11-05](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).
- **A record with a gap is never confirmed.** A topic still open, a proposal not chosen, or a technical key that differs
  from `harness.yaml` keeps the record out of confirmation, and the review says which
  ([BR-F11-01](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **A resume never rewrites the record.** It shows the coverage, the last answer and the next question, and asks nothing
  twice ([UC-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).
- **An old answer is never deleted.** A revisit moves the previous answer into the history of the new one, and it
  clears the confirmation, so the record is in review again
  ([UC-F11-06](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).
- **A technical answer reaches `harness.yaml` only for the sections the wizard reads.** Only the answered keys of its
  six sections are carried, and a key the file already holds with another value is listed, never overwritten, unless the
  revisit names it ([BR-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).
- **The coverage report never writes a file**, and it works without a terminal
  ([S-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)).
- **Without a terminal, nothing is asked or written.** The command refuses with the non-interactive error
  ([REQ-T09-02](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).

- **The facilitation is opt-in, and the interview is today's without it.** A person who turns it on is offered the
  panel for a topic; otherwise every question is asked as before ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- **Only the person answers.** An agent's proposal stays a proposal until the person chooses it, and no proposal is
  recorded unless it is chosen ([BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- **One question at a time, the recommended option first.** Each proposal is shown alone, with its options, and the
  recommended one comes first ([BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
- **Objectives are stated in three bands.** Passable, Good and Excellent: a value given is kept, and a band left open
  stays open with a question ([BR-F11-08](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md)).

## ⚙️ How it works

### How `hscaffold init` runs, from start to finish

`hscaffold init` is one path through four parts. [`InitFlow`](init/init.py) decides which one runs, and the
flowchart below is [FL-F1-01, set up an empty project](../../../../docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md)
with the resume branch of [UC-F1-09](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md):

1. **Resume first.** [`InitFlow.launch()`](init/init.py) first puts back Ctrl+C's default handler, then asks
   [`SetupResume.resume()`](init/resume/resume.py) to resume, before any question and before the replay reads its file.
   When the folder holds no `.hscaffold/setup.json`, it returns `None` and the launch goes on. Otherwise
   [`SetupResume`](init/resume/resume.py) (T2.09) shows the steps and their states, asks "Resume the setup?" in a terminal
   without `--config`, and plays the steps not done through the performer. The resumed run ends with
   [`SetupGeneration.finish()`](generation/generation.py): the verification of the files, then the done screen.
2. **Replay or wizard.** With `--config`, [`SetupReplay`](init/replay/replay.py) runs and asks no question. Without it,
   [`InitFlow.init()`](init/init.py) runs the interactive setup.
3. **The wizard.** [`SetupWizard.init()`](wizard/wizard.py) checks the machine and the folder and asks the steps. It keeps
   the answers in memory and writes nothing. After the folder check, it asks [`CaptureDriver`](../spec/capture/driver/driver.py)
   for the problem of the default capture driver, `playwright`. When there is one, the welcome shows a line
   `warn capture: <cause> Needed only for a project with a graphical interface.` and the setup goes on, because only such
   a project needs the driver.
4. **The summary, then the generation.** [`InitFlow.init()`](init/init.py) creates the project folder when it is missing,
   then [`InitFlow.confirm()`](init/init.py) loops: [`SetupWizard.build_config()`](wizard/wizard.py) builds the configuration,
   [`SummaryFlow.summarise()`](init/summary/summary.py) builds the summary and [`SummaryFlow.confirm()`](init/summary/summary.py)
   asks "Write these files?". On `e` the flow runs the step that was chosen and shows the summary again, on `n` nothing is
   written and the folders it created are removed, and on `y` `harness.yaml` is saved and
   [`SetupGeneration.generate()`](generation/generation.py) writes the files, one step at a time.

```mermaid
flowchart TD
    A["hscaffold init"] --> L["InitFlow.launch"]
    L --> R{"SetupResume: a setup state?"}
    R -- "Yes, refused: harness.yaml changed or damaged" --> X1["Exit 1, name the file, nothing written"]
    R -- "Yes" --> RS{"Resume? Asked only in a terminal without --config"}
    RS -- "No" --> X0["Exit 0, nothing changed"]
    RS -- "Yes, or with --config" --> G
    R -- "No" --> C{"--config given?"}
    C -- "Yes" --> P["SetupReplay: no question, exit 2 on a refusal"]
    C -- "No" --> W["Machine check, welcome, folder check, then the steps"]
    W -- "Refused, or no terminal" --> X2["Exit 1 or 2, folder unchanged"]
    W -- "Ctrl+C" --> X3["Exit 130, nothing written"]
    W --> S["InitFlow creates the folder, then SetupWizard.build_config and SummaryFlow.summarise: the summary"]
    S --> SC{"SummaryFlow.confirm: write these files?"}
    SC -- "e: edit a step" --> E["Run the chosen step"]
    E --> S
    SC -- "n" --> X0
    SC -- "Ctrl+C" --> X3
    SC -- "y" --> H["Save harness.yaml"]
    H --> G["SetupGeneration: SetupSequence.begin saves the setup state, then each step, with a progress bar"]
    G -- "Ctrl+C" --> X4["Exit 130, finished steps kept, resumed by the next run"]
    G -- "A step fails" --> X5["Exit 1, the cause shown, resumed by the next run"]
    G --> V{"Verification problems?"}
    V -- "Yes" --> X6["Exit 1, files kept"]
    V -- "No" --> D["Done and next steps, exit 0"]
```

The rules that hold along it: nothing is written before the summary is confirmed
([BR-F1-01](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)),
and each step can run again and skips what is done
([BR-F1-05](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).
The command creates the harness and the skeleton ([D10](../../../../docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md)),
and its wizard and configuration file follow [D12](../../../../docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).

**Exit codes.** The command ends with one of four codes, the values of [`ExitCode`](../../core/exception/enums.py):

| Code | Name | When |
| --- | --- | --- |
| `0` | `SUCCESS` | The setup is done, or the person answers no at the summary and nothing is written |
| `1` | `FAILURE` | A refused machine, folder or pack, a refused resume, a failed step, or a verification problem with the files kept |
| `2` | `USAGE` | An invalid input, such as no terminal, an invalid answer or a replay that refuses its file |
| `130` | `CANCELLED` | Ctrl+C before the summary is confirmed, or during the generation, with the finished steps kept |

The wizard runs in the order of [`SetupWizard.init()`](wizard/wizard.py). Each stage stops the flow on a refusal, and
Ctrl+C at any point ends it with the cancelled line and no file written. `SetupWizard.init()` ends after the steps, with
the answers in memory.

The setup is asynchronous: [`InitCommand`](../../command/setup/init.py) runs `InitFlow.launch()` with one
`asyncio.run`, and every class that runs something is an [`AsyncRunnable`](../../core/runnable/asynchronous.py) built by
its factory, one per run: [`GitCommand`](../../core/git/command/command.py) for `git --version` and for `git init`
([`RepositoryInit`](generation/repository/init.py)), and the [`StepRun`](generation/step/run/run.py) of each
step. The questions stay synchronous. `InitFlow` puts back the default Ctrl+C handler, so that Ctrl+C still raises
`KeyboardInterrupt` where the setup stands, at a question as in a step, instead of only cancelling the main task as the
handler of `asyncio.run` would.

```mermaid
flowchart TD
    start([hscaffold init FOLDER]) --> tty{Terminal?}
    tty -- no --> refuse[SESetupNoTerminalError: asks nothing]
    tty -- yes --> machine[MachineCheck.check: system, terminal, Git, write access]
    machine --> welcome[show_welcome: header, introduction, the four results]
    welcome --> require{A required check failed?}
    require -- yes --> stop1[SESetupGitMissingError or SESetupFolderUnwritableError]
    require -- no --> folder[FolderCheck: project or finished setup?]
    folder -- refused --> stop2[Setup error, exit code]
    folder -- passed --> wait[Wait for Enter]
    wait --> probe[Probe every AI tool at once: asyncio.gather of check_available]
    answers[InterviewAnswers: kept answers of the interview]
    probe --> answers
    answers --> steps[Steps: project, languages, git host, management tool, AI tools, modules]
    steps --> mem[(WizardAnswers in memory)]
```

The summary and the confirmation are a separate flow, which starts from the answers in memory.
[`InitFlow.confirm()`](init/init.py) calls it from `hscaffold init`, and sends the person back to the step to change.

```mermaid
flowchart TD
    mem[(WizardAnswers in memory)] --> build[SummaryFlow.summarise: files of each group, clashes]
    build --> show[SummaryFlow.display: S-F1-03]
    show --> clash{Clashes?}
    clash -- yes --> back[Back to the step that claimed the file]
    clash -- no --> ask{y, n or e?}
    ask -- n --> nothing[Nothing was written.]
    ask -- e --> back
    ask -- y --> save[HarnessConfigFile: harness.yaml, atomically]
    save --> done[Wrote harness.yaml]
```

1. **Check the terminal.** [`SetupWizard.init()`](wizard/wizard.py) asks the console whether it is interactive. Without a
   terminal it logs an error and raises `SESetupNoTerminalError`, and asks nothing.
2. **Check the machine.** [`MachineCheck.check()`](check/machine/machine.py), awaited, runs four checks in this order:
   the operating system, the terminal (interactive or not, width, colour or plain), Git, and the write access of the folder,
   or of its nearest existing parent. Git is looked up on the `PATH` of the environment first. `git --version` then runs
   in a [`GitCommand`](../../core/git/command/command.py), built by [`GitCommandFactory`](../../core/git/command/factory/factory.py),
   untranslated, with no prompt and no standard input ([REQ-T03-09](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md), [D63](../../../../docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).
   A command that cannot start, takes more than ten seconds or answers with a non-zero code or no text reports Git as
   `not found`.
3. **Show the welcome screen.** [`SetupWizard.show_welcome()`](wizard/wizard.py) writes the header with the version, the two
   lines of introduction and the four results, each as a done, warning or failed line.
4. **Refuse a failed required check.** [`MachineCheck.require()`](check/machine/machine.py) raises
   `SESetupGitMissingError` for a failed Git check, or `SESetupFolderUnwritableError` for a failed write access, before any
   question.
5. **Check the folder.** [`FolderCheck`](check/folder/folder.py) looks at the folder. A folder that does not exist yet
   passes. A folder that holds the manifest `.hscaffold/manifest.json`, a finished setup, raises
   `SESetupFolderAlreadySetUpError` and points to `hscaffold upgrade`. A folder that holds anything else raises
   `SESetupFolderHoldsProjectError` and points to `hscaffold adopt`. It ignores `.git`, `.DS_Store`, `Thumbs.db`,
   `INTERVIEW.md`, `harness.yaml` and a `docs/` that holds only `INTERVIEW.md`. The screen names the folder.
6. **Wait for Enter.** [`SetupWizard.wait()`](wizard/wizard.py) writes "Press Enter to start, Ctrl+C to cancel." and reads
   one line.
7. **Probe the AI coding tools.** The wizard asks every adapter of the registry `check_available()` at once, with
   `asyncio.gather`, and keeps the answers by adapter ID in its `availability`. [`AiToolStep`](wizard/step/ai/tool.py) reads
   them and probes nothing itself, and so does the step an edit of the summary goes back to.
8. **Read the interview answers.** [`InterviewAnswers.read()`](interview/answer/config/config.py) reads the answers already
   given in the requirements interview, if any, and checks each one. A step that finds its section there shows it with
   `[from the interview]` and asks `Keep it?` (default yes): a yes keeps the answer, a no asks the step again.
9. **Run the steps in order.** Each step is a [`WizardStep`](wizard/step/step.py): it writes its header, asks its
   questions or keeps the interview answer, then writes its done line.
   - [`ProjectStep`](wizard/step/project/project.py): the project name, proposed as the folder name, then a one-line
     description. Each is asked again until `ProjectConfig` accepts it.
   - [`LanguageStep`](wizard/step/language/language.py): lists the installed packs, those that take their commands from their entry after the others, then asks which languages the project
     uses (the first one by default). With none chosen it asks whether to go on without a skeleton. For a pack with several
     toolchains its `choose_toolchain()` asks which one and holds the first as the default. It warns about each tool of the
     chosen toolchain that is not on the `PATH`. No pack installed raises `SESetupNoPackError`.
   - [`GitHostStep`](wizard/step/host/host.py): the git host, then the main branch (default `main`) and the development
     branch (default `develop`), each asked again until `GitConfig` accepts the pair. A host without an adapter yet is listed
     as arriving in a later release.
   - [`ManagementToolStep`](wizard/step/management/management.py): the project management tool. Its default follows the
     host, and a `plain` host offers only `jira` and `none`. For `jira` it asks the site and the project key, and refuses
     and asks again a value that [`CredentialScan.looks_like_token()`](check/credential/credential.py) takes for a token. The
     value is never logged.
   - [`AiToolStep`](wizard/step/ai/tool.py): each adapter is shown as found, with its version, or not found, from the
     availability the wizard probed. The tools found are the default choice. For an adapter with a project and a global
     scope it asks which, and says the specifications, rules index, hooks and CI stay in the project. It warns about what
     the adapter lacks. No adapter installed raises `SESetupNoAiToolError`.
   - [`ModuleStep`](wizard/step/module/module.py): offers only the modules this version builds (none by default, so
     the question is skipped), then switches on what a chosen module needs: `board` needs `tickets`, and `tickets` needs
     `rules`. A needed module that is not built switches the first off instead.
10. **Keep the answers in memory.** Each step returns new answers, and the wizard holds the last ones in its
   `answers` attribute. Nothing is written yet, and `SetupWizard.init()` ends here, with the answers in memory; `InitFlow` goes on to the summary.

The summary and the confirmation, built by T2.06 and called by `InitFlow.confirm()`, run on those answers:

11. **Create the folder.** [`InitFlow.init()`](init/init.py) creates the project folder and its missing parents, and
    remembers them so that anything but a yes removes them again.
12. **Build the summary.** [`SummaryFlow.summarise()`](init/summary/summary.py) gathers the groups with `groups()`: the
    skeleton files of each language pack ([`pack_group()`](init/summary/summary.py)), then the files of each AI coding tool
    ([`ai_tool_group()`](init/summary/summary.py)), then the CI pipeline of the Git host as one `ci` group
    ([`pipeline_groups()`](init/summary/summary.py), empty when the host gives no pipeline). It passes them to [`SummaryFlow.build()`](init/summary/summary.py), which
    writes one answer line per key of `harness.yaml`, adds `harness.yaml` as the last group, and finds the paths that
    two or more sources claim. It works in memory and writes nothing.
13. **Show the summary.** [`SummaryFlow.display()`](init/summary/summary.py) prints S-F1-03 through the terminal kit: the
    answers as a table, the folder and the count of files and folders, one line per group of files (three paths, then
    `...`), then the skipped choices, the warnings and the clashes.
14. **Ask for the confirmation.** [`SummaryFlow.confirm()`](init/summary/summary.py) checks the toolchains
    first, then displays the summary. With a clash it does not ask: it returns the edit choice and the first step of the
    first clash. Otherwise it asks `y`, `n` or `e`, with `n` as the default:
    - **n** prints "Nothing was written." and returns, with no file written.
    - **e** asks which step to change ([`SummaryStep`](../../model/module/setup/summary/enums.py)) and returns it, so
      [`InitFlow.step()`](init/init.py) builds that wizard step and runs it again.
    - **y** writes `harness.yaml` through [`HarnessConfigFile`](../../core/config/file.py), with each non-default
      toolchain as `{id, toolchain}`. A credential (`SEHarnessConfigCredential`) or an unwritable file
      (`SEHarnessFileUnwritable`) raises before anything is left behind.
15. **Generate.** On a yes, [`InitFlow.init()`](init/init.py) builds a [`SetupGeneration`](generation/generation.py) and
    awaits `generate()`. Ctrl+C there prints the stopped line and exits with `CANCELLED`.

### The replay from harness.yaml

`hscaffold init --config harness.yaml` never reaches the wizard. [`InitFlow.launch()`](init/init.py) picks the
replay when a file is given, and [`SetupReplay.replay()`](init/replay/replay.py) runs the order below. Every refusal stops
the replay before any file is written. With no registry given, the replay builds one with the Git host contract of interface version 2 (`GitHostAdapter.CONTRACT`), so the shipped Git host adapters load.

```mermaid
flowchart TD
    launch([hscaffold init --config harness.yaml]) --> pick{Configuration file given?}
    pick -- no --> wizard[SetupWizard: the wizard]
    pick -- yes --> load[SetupReplay: load harness.yaml]
    load -- not the folder's file --> stop1[SESetupReplayConfigElsewhereError: exit 2]
    load -- unreadable --> stop6[SESetupReplayFileError: exit 2]
    load -- invalid or missing key --> stop7[SEInvalidHarnessConfigException: exit 2]
    load -- valid --> cred[CredentialScan: a token-like value?]
    cred -- yes --> stop2[SESetupReplayCredentialError: exit 2]
    cred -- no --> names[SetupReplay.check_names: languages and AI tools in the registry, toolchains declared?]
    names -- unknown language or AI tool --> stop3[SESetupReplayUnknownNameError: exit 2]
    names -- unknown toolchain --> stop8[SELanguageConfigUnknownToolchain: exit 2]
    names -- known --> folder[FolderCheck: project or finished setup?]
    folder -- finished --> done0[Already set up: exit 0, nothing written]
    folder -- project --> stop4[SESetupFolderHoldsProjectError: exit 1]
    folder -- free --> summary[SummaryFlow.display_unattended: the summary, no question]
    summary -- clash --> stop5[SESetupReplayClashError: exit 2]
    summary -- no clash --> gen[SetupGeneration: skeleton and harness]
    gen --> done1[Done screen: exit 0]
```

1. **Load the file.** [`HarnessConfigFile`](../../core/config/file.py) reads and validates `harness.yaml`, and
   every key is checked ([I-T01-02](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).
   The file must be the folder's own `harness.yaml`. Any other file is refused with `SESetupReplayConfigElsewhereError`.
   Only an unreadable file (`SEHarnessFileError`) is wrapped into `SESetupReplayFileError`. An invalid or missing key
   stays the model's `SEInvalidHarnessConfigException`, which also exits with code 2.
2. **Scan for credentials.** [`CredentialScan`](check/credential/credential.py) refuses a token-like value in any
   field, and names its dotted path. A value is token-like when it starts with `ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_`,
   `github_pat_`, `glpat-`, `xoxb-`, `xoxp-` or `ATATT`, or holds 32 characters or more of letters, digits, `_` and `-` with at
   least one letter and one digit. It refuses without logging the value ([BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
3. **Check the names.** [`SetupReplay.check_names()`](init/replay/replay.py) checks each language pack and AI coding tool
   against the registry, and refuses the first unknown one with `SESetupReplayUnknownNameError`. It gives back one
   `PackToolchains` per language pack, the toolchains that pack declares ([`language/toolchain/`](../../model/core/config/language/toolchain/)),
   and each toolchain is checked against it: an unknown one raises `SELanguageConfigUnknownToolchain`. The Git host and the
   project-management tool are not looked up here: their adapters come in P4.
4. **Check the folder.** [`FolderCheck`](check/folder/folder.py) refuses a folder that holds a project. A folder that holds
   a finished setup prints `Already set up from <path>: nothing to do.`, then ``Use `hscaffold upgrade` to change it.``, with exit code 0: the replay writes nothing.
5. **Print the summary.** [`SummaryFlow.display_unattended()`](init/summary/summary.py) prints the files of each group
   without the question of the wizard. When two sources write one path, it raises `SESetupReplayClashError` before the
   generation starts.
6. **Generate.** [`SetupGeneration`](generation/generation.py), built in T2.07, plays the steps of the sequence, shows the
   progress and the done screen, and returns its exit code.

The replay's own refusals are [`SESetupReplayError`](init/replay/exception/setup_replay_errors.py) subclasses with
`ExitCode.USAGE`, so the command exits with code 2. The invalid or missing key of the file exits with code 2 as well, as
the model's exception. A failed generation returns its own code, and a finished setup returns 0.

### The generation of the project

Once the summary is confirmed and `harness.yaml` is saved, [`SetupGeneration.generate()`](generation/generation.py) generates
the project. [`SetupSequence`](generation/sequence/sequence.py) first builds the steps from `harness.yaml`, all pending and numbered in the order
that [UC-F1-07](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md) lists.

```mermaid
classDiagram
    class SetupGeneration {
        +generate() ExitCode
        +next_commands(config) List
        +key_files(config) List
        +show_done(...) ExitCode
        +finish(config, performer, started, problems) ExitCode
    }
    class SetupSequence {
        +steps(config) List
        +config_hash() str
        +begin(steps, engine_version) SetupState
        +play(state, factory) SetupState
    }
    class StepRunFactory {
        <<abstract>>
        +for_step(step, project_root) StepRunFactory
        +create() StepRun
    }
    class PerformedStepFactory {
        +for_step(step, project_root) PerformedStepFactory
        +create() PerformedStep
    }
    class StepRun {
        <<abstract>>
        +reason Optional
        +execute()
    }
    class PerformedStep
    class StepPerformer {
        +perform(step, project_root) Optional
    }
    class RepositoryInit {
        +reason Optional
        +created bool
        +execute()
    }
    class StepFiles {
        +render_skeleton(...) List
        +render_harness(...) List
        +write(...) List
        +unmanaged(scope_root, files) List
        +pack_templates_folder(pack) Path
        +render_pipeline(config, scope_root) List
    }
    class PipelineRender {
        +render(config) List
        +paths(config) List
        +rebase_lack(config) Optional
    }
    class ProgressTracker
    SetupGeneration --> SetupSequence : plans the steps, then plays them
    StepRunFactory <|-- PerformedStepFactory
    StepRun <|-- PerformedStep
    SetupGeneration --> PerformedStepFactory : one performer for every step
    SetupSequence --> StepRunFactory : for_step(step).create() per step
    StepRunFactory --> StepRun : builds
    PerformedStep --> StepPerformer : awaits perform
    StepPerformer --> RepositoryInit : git-init, through its factory
    StepPerformer --> StepFiles : renders, writes and records the files
    StepFiles --> PipelineRender : renders the CI pipeline of the host
    StepPerformer --> ProgressTracker : one bar per step
```

```mermaid
flowchart TD
    cfg[(harness.yaml)] --> plan[SetupSequence.steps: numbered steps]
    plan --> seq[SetupSequence.play: records each step]
    seq --> git[git-init: a repository, never a commit]
    git --> skel[skeleton:pack for each language pack, its selected toolchain]
    skel --> mod[module:name for each module switched on]
    mod --> harn[harness:tool:scope for each AI coding tool]
    harn --> ci[ci:host]
    ci --> ver[verify: the doctor's checks on both scopes]
    ver --> done[SetupGeneration.show_done: S-F1-05]
```

1. **Plan the steps.** [`SetupSequence.steps()`](generation/sequence/sequence.py) lists `git-init`, then one `skeleton:<pack>` step for each language
   pack, then one `module:<name>` step for each module `harness.yaml` switches on, then one `harness:<tool>:<scope>` step for
   each AI coding tool, then `ci:<host>`, and last `verify`. Each row names the files it will write.
2. **Record the steps.** [`SetupSequence`](generation/sequence/sequence.py) saves the state, then runs each step in order: it asks
   the [`StepRunFactory`](generation/step/run/factory/factory.py) for a factory bound to the step, `for_step(step, root)`,
   creates the step's [`StepRun`](generation/step/run/run.py) and awaits its `execute()`, then reads its `reason`. The
   generation gives it a [`PerformedStepFactory`](generation/step/run/performed/factory/factory.py), whose runs,
   [`PerformedStep`](generation/step/run/performed/performed.py), await the one `StepPerformer` of the generation. A step is recorded `running` before it starts, and `done`,
   `skipped` or `failed` only after it returns. A failure stops the setup and keeps the state for a resume.
3. **Initialise the git repository.** The `git-init` step is done by [`RepositoryInit`](generation/repository/init.py), an
   `AsyncRunnable` built by [`RepositoryInitFactory`](generation/repository/factory/factory.py): `initialize` looks for
   `.git`, and `run` starts `git init` only when there is none. With one it sets `reason` to `already a Git repository`, so
   the step is skipped. Otherwise it sets `created` once Git answers with code 0. `git init` runs through a
   [`GitCommand`](../../core/git/command/command.py), untranslated, with no prompt and no standard input
   ([REQ-T03-09](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md)).
   Git that cannot start, takes more than 60 seconds or fails raises `SERepositoryInitGitFailed`, with the first line of
   its error. It never commits and never adds a remote.
4. **Write each language skeleton.** [`StepPerformer`](generation/step/performer/performer.py) asks [`StepFiles.render_skeleton()`](generation/step/file/file.py)
   for the files of the toolchain that `harness.yaml` selects for the pack, with the overrides merged. The templates are those of [`conf/templates/`](../../conf/templates/) for a shipped pack, found by
   [`pack_templates_folder()`](generation/step/file/file.py). The files are written
   by [`StepFiles.write()`](generation/step/file/file.py), which records them in the manifest.
5. **Skip the modules not built yet.** A `module:<name>` step is skipped with the reason `module not available yet`, and the
   generation goes on.
6. **Write each AI tool's harness.** [`StepFiles.render_harness()`](generation/step/file/file.py) renders the templates of the adapter at its
   scope, each adapter file through [`AdapterFileRender`](../../engine/managed/render/render.py): the neutral override of
   its agent or skill first, then the tool's shaping, then the per-tool override, the same order as an upgrade, so that
   both write the same bytes ([REQ-T05-15](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md), [D56](../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)). First, [`CommandRender`](../rule/render/command/command.py) places the block naming the project's format, check and test
   commands, from the chosen language packs, in the instruction file of each chosen tool. Then [`RuleRender`](../rule/render/render.py)
   places the rules of the project and of its chosen language packs into the same file, shortened to the tool's limit,
   so that the limit counts the block, and both come before the overrides merge. The instruction files then carry the
   line on untrusted content for the person's own sessions too ([REQ-T08-09](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)
   criterion 4). A project whose pack declares no command says so in its file, as [REQ-T13-13](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)
   criterion 3 requires. The rules are
   written at the project scope only, never at the global one, as [BR-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
   requires. Each rendered file is listed in the manifest with its template and kind, as [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
   requires, and [`StepFiles.write()`](generation/step/file/file.py) writes them. A file that exists, holds other bytes and that the manifest does
   not list is refused: the step fails with `SEStepWriterUnmanagedFile`, names the file and leaves it unchanged. A file whose
   bytes are already on disk is not refused. A write that fails removes the files and folders this call created and raises
   `SEStepWriterUnwritable`. A global-scope tool is written below the home folder, a project-scope tool below the project.
   The upgrade renders the same bytes at the same scope, through [`ScopeRender`](../lifecycle/upgrade/render/render.py),
   which places the rules in the same way, so a second generation changes nothing.
7. **Write the CI step.** `ci:<host>` writes the pipeline of the Git host through [`StepFiles.render_pipeline()`](generation/step/file/file.py),
   which asks [`PipelineRender`](generation/pipeline/render.py) for the files. `PipelineRender.render()` takes the host's pipeline template from the folder of its adapter, and fills one job per language pack that gives `ci_steps`, from the templates of the host: a host differs only by its templates, and the code has no branch on its name. The step is skipped with the reason `no pipeline for this Git host`, which `StepPerformer` returns, when the host or the packs give no pipeline file, such as `plain`.
   The same step also writes the host's issue forms through [`StepFiles.render_issue_forms`](generation/step/file/file.py): on GitHub, the two YAML forms and the `config.yml` that disables blank issues and links the security policy, under `.github/ISSUE_TEMPLATE/`; on GitLab, the Markdown templates `bug` and `feature`. Each file is a managed file, listed in the manifest as the other generated files are ([REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)). Plain Git and Bitbucket write none ([REQ-T03-05](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md), [REQ-T03-04](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)). The forms carry the customer issues of [UC-F6-07](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md).
8. **Verify.** The `verify` step runs the checks of `hscaffold doctor` on both scopes, through
   [`SetupVerification`](check/verification/verification.py). It leaves out the doctor's Git host section, because the
   files hold no credential and the setup reads none. A problem raises `SESetupVerificationProblems`, so the step is
   recorded as failed and a resume runs it again. The generation still shows the problems on the done screen, and the
   command exits with `FAILURE` when there are some.
9. **Show the done screen.** [`SetupGeneration.show_done()`](generation/generation.py) prints S-F1-05: the title and a result line (`<n> files written in <s> s, <k> steps skipped. `hscaffold doctor`: healthy` or
   `with problems`), a table of the files (`harness.yaml`, `.hscaffold/` and the key files of each AI tool), the skipped steps, the
   problems with their fixes, and the numbered next steps: `cd` to the folder, the install-and-test command of each pack, the
   first commit, the credentials and `hscaffold doctor`. A project-management tool other than `none` is listed as skipped,
   because its adapter is not built yet. Each command a pack lacks, because its `languages` entry does not declare it, is listed as skipped with what replaces it. The exit code is `SUCCESS`, or `FAILURE` with problems. The progress screen, S-F1-04, is drawn by
   [`ProgressTracker`](../../core/terminal/progress/progress.py): a bar per step with its title and file count, or one plain line
   at its start and one at its end with no terminal or with `NO_COLOR`.

Every file of a step and `setup.json` is written through [`TextFile.replace()`](../../core/file/text/text.py). The interview
record has its own atomic write, with a temporary file renamed over the target.

### Resuming an interrupted setup

A setup that stopped leaves its state in `.hscaffold/setup.json`, which only the [`SetupStateFile`](generation/sequence/state/state.py)
class reads, writes and removes. [`SetupSequence`](generation/sequence/sequence.py) writes that state: it records each step as
`running` before its run starts, then as `done` or `skipped` only once the run has returned, and removes the state
at the end of a complete setup ([BR-F1-05](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).
[`SetupResume`](init/resume/resume.py) runs the flow of [UC-F1-09](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md):

```mermaid
flowchart TD
    start([hscaffold init]) --> pend{setup.json exists?}
    pend -- no --> none[Return None: the setup goes on, FolderCheck refuses a finished folder]
    pend -- yes --> load{harness.yaml loads and validates?}
    load -- no --> changed1[SESetupResumeConfigChanged: restore it or remove the state]
    load -- yes --> find{State readable?}
    find -- no --> damaged[SESetupResumeStateDamaged, names the file]
    find -- yes --> hash{harness.yaml hash unchanged?}
    hash -- no --> changed[SESetupResumeConfigChanged: restore harness.yaml or remove the state]
    hash -- yes --> show[Show each step with its state]
    show --> config{--config given?}
    config -- yes --> play[Play the steps not done]
    config -- no --> ask{Terminal answers yes?}
    ask -- no --> declined[Nothing was changed, exit 0]
    ask -- yes --> play
    play --> done([Steps done, state removed, verification and done screen])
```

1. **Look for a state.** [`SetupResume.resume()`](init/resume/resume.py) asks `pending()`, whether `.hscaffold/setup.json`
   exists. Without one it returns `None` and the launch goes on.
2. **Load the configuration.** It loads `harness.yaml`. A missing or invalid file raises `SESetupResumeConfigChanged`
   with the message `Cannot resume: <path> is missing or no longer valid.`.
3. **Plan and prepare.** It plans the steps again, writes the header `Generating <project>`, and builds the progress
   tracker, the performer and the generation it finishes with.
4. **Find the state.** [`SetupResume.find()`](init/resume/resume.py) reads `setup.json`. A damaged file raises
   `SESetupResumeStateDamaged`, which names the file and the way to start over.
5. **Refuse a finished setup.** [`SetupResume.play()`](init/resume/resume.py) raises `SESetupResumeFinished` when it finds no
   state but a manifest of managed files ([BR-F1-04](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)).
   `resume()` returns early without a state, so this refusal is reached only by calling `play()` directly: a finished folder
   is refused by [`FolderCheck`](check/folder/folder.py) with `SESetupFolderAlreadySetUpError` instead.
6. **Check the configuration.** [`SetupResume.check_config()`](init/resume/resume.py) hashes `harness.yaml` and compares it with
   `config-hash` ([BR-F1-02](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)).
   A missing or changed file raises `SESetupResumeConfigChanged`.
7. **Show the steps.** [`SetupResume.show()`](init/resume/resume.py) prints `Resuming a setup that stopped at step <n>.`, then each
   step: the done ones as already done, the skipped ones as skipped, and the others as will run.
8. **Ask, or not.** [`SetupResume.confirm()`](init/resume/resume.py) asks `Resume the setup?` with a default of yes, but not with
   `--config`, which answers yes without a question ([BR-F1-03](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).
   Without an input, the question ends as an unattended answer and the resume goes on. A no prints `Nothing was changed.`,
   returns `ResumeOutcome.DECLINED` and the command exits 0.
9. **Play the steps not done.** [`SetupSequence.play()`](generation/sequence/sequence.py) runs the steps that need a run, in order
   ([`SetupState.steps_to_run()`](../../model/module/setup/state/state.py)). Before each, the leftover temporary files of its
   files are removed by [`TextFile.remove_leftovers()`](../../core/file/text/text.py). A `running` or `failed` step runs again,
   and a `done` step is not run again.
10. **Record each step.** Before the step's [`StepRun`](generation/step/run/run.py) runs, the step is saved as
    `running`. When its `reason` is `None` the step is saved as `done`, and when it holds a reason it is saved as
    `skipped` with that reason. When it raises an `SEException`, the step is saved as `failed` and `SESetupSequenceStepFailed` is
    raised. Any other exception leaves the step `running`.
11. **Remove the state.** When every step is finished, [`SetupStateFile.remove()`](generation/sequence/state/state.py) removes the state, its
    leftover and the folder `.hscaffold` when it is then empty, so that two setups leave identical folders
    ([BR-F1-05](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).
12. **Finish.** [`SetupGeneration.finish()`](generation/generation.py) shows the done screen with the verification problems.
    A verification failure is caught and shown there. Ctrl+C prints the stopped line, ``Stopped: finished steps are kept and
    `hscaffold init` resumes.``, and exits with `CANCELLED`.

Every file a step writes, and `setup.json`, goes through [`TextFile.replace()`](../../core/file/text/text.py): the bytes go to a temporary
file named with the suffix `.hscaffold-tmp`, which is then renamed over the target with `os.replace`, so a target is never
half written. A write whose bytes are already on disk changes nothing. Each step of a generation is run by a
[`StepRun`](generation/step/run/run.py), an abstract `AsyncRunnable` whose `_perform()` writes every file of one step and
whose result is `reason`. [`PerformedStep`](generation/step/run/performed/performed.py) is the run of the generation: it
awaits [`StepPerformer.perform()`](generation/step/performer/performer.py), the service every step of one generation
shares, which counts the files written and keeps the steps skipped and the diagnostic.

### The project jobs of the pipeline

[`PipelineRender`](generation/pipeline/render.py) appends the project jobs after the jobs of the language packs.
`PipelineRender._project_jobs()` reads the `git.pipeline` section of `harness.yaml`, takes the tools of every pack's CI
steps, and asks [`ProjectJobRender.jobs()`](generation/pipeline/project/project.py) for the jobs. With no section, or
an empty one, no job is added and the pipeline stays the one of today (D47). The jobs come in this order: the images,
their scan, the API documents, then Playwright.

- **Images.** Each image is built with `docker build --file <file> --tag <name>:$TAG <context>` and pushed. `$TAG` is
  set by the host's pipeline: the commit identifier and the run number, so each run tags its images once.
- **Three signing attempts.** When `sign-command` is set, `ProjectJobRender._sign_lines()` writes a loop of
  `SIGN_ATTEMPTS`, three, tries of the command. It breaks at the first success, and the last failed attempt exits the step
  with status 1, so a run fails only after the third attempt.
- **The scan.** Each image is built again with `docker build --pull --no-cache`, so that a cached package layer never
  hides a vulnerable package, and the `scan-command` runs on that copy.
- **Two hash seeds.** Each API document is exported with `HASH_SEEDS`, `1` then `2`, through its `seed-variable`. The
  first export is kept as `<path>.seed-1`, and the two are compared with `cmp -s`. When they differ, the step prints the
  file's name and exits with status 1. The copy is removed afterwards.
- **The Playwright filter.** The Playwright job runs only when a watched path changes: the globs of the front ends
  (`<folder>/**`), the API documents and the `stack-files`. Each host expresses that filter in its own syntax.
- **One part per host.** The four jobs are filled from the host's parts only, so GitHub, GitLab and Bitbucket differ
  by their templates and never by the code.

```mermaid
flowchart LR
    pack[Language pack jobs] --> render[PipelineRender]
    config[git.pipeline] --> render
    render --> project[ProjectJobRender.jobs]
    project --> image[images: build, push, sign x3]
    project --> scan[image-scan: no cache]
    project --> docs[api-documents: two seeds, cmp]
    project --> play[playwright: changed paths only]
```

### The release job of the pipeline

[`PipelineRender`](generation/pipeline/render.py) fills the release job of the host from its `release.yml` part, in
`PipelineRender._release()`, and puts it in the `{{ release }}` place of `ci.yml`, before the jobs of the packs and the
project. The part is optional: a host with no `release.yml` gets an empty place, and no release job.

- **Waits for every job.** `PipelineRender._job_ids()` reads the id of each filled job from the first line of its key
  (for example `lint:`), and the release job takes them as `needs`, as a JSON list, so that a release starts only after
  every check of the pipeline has passed.
- **Values.** The part gets the main and the development branch of `harness.yaml`, and `docs/releases` as the folder of the
  release notes. These are the `PipelineRender.NOTES_FOLDER` and the `RELEASE_PART` file name.
- **Triggers.** The `ci.yml` of GitHub also gets a `workflow_dispatch` trigger with the `version` input, which the person
  starts with `hscaffold release`. The job runs only on that trigger.

```mermaid
flowchart LR
    jobs[filled jobs, each with its key line] --> ids[_job_ids, the ids]
    ids --> release[_release, the values]
    part[release.yml part of the host] --> release
    release --> ci[ci.yml, the release place before the jobs]
```

#### The release job with artefacts

When `release.artefacts` of `harness.yaml` names at least one artefact, the release job is the one of
[`ReleaseJobRender`](generation/pipeline/release/release.py) rather than the plain `release.yml` part. It is built from
three more parts of the host, in `pipeline/release/`: `job.yml` (the job itself), `step.yml` (one step) and `publish.yml`
(one publication). The three are the host's templates, so a host differs only by its files, as for the other jobs
(GitHub, GitLab and Bitbucket each have them, under `conf/templates/adapter/git/<host>/pipeline/release/`).

- **Placeholders of `release/job.yml`.** Besides the values of the plain release job (`needs`, the branches and
  `notes-dir`), the part takes:
  - `version-steps`: the steps that set the version of each package, one `step.yml` per step;
  - `build-steps`: the steps that build each artefact, one `step.yml` per step;
  - `publish-steps`: one `publish.yml` per published artefact, in the order of `release.artefacts`;
  - `artefacts-dir`: the folder of the artefacts, where `<version>` becomes the version variable of the job.
- **Placeholders of `step.yml`.** `name`, `script` (the command, run in a subshell of its folder when it is not the root)
  and `folder`. The steps of `version-steps` and `build-steps` are the neutral steps of `ArtefactSteps`, built for a
  sentinel version that `ReleaseJobRender` then replaces with the version variable, so the steps read `$VERSION` and no
  version is written in the template.
- **Placeholders of `publish.yml`.** `name`, `artefact` (the name of the artefact, given to the engine by
  `HSCAFFOLD_RELEASE_ARTEFACT`) and `secret`, the name of the secret the artefact's credential key gives
  (`ArtefactPublication.secret_name()`), passed to the step from the host's secret store.
- **The secret of each publication.** An artefact with a credential key gets its secret in its publication step. An
  artefact with no credential key gets none: the lines of its publication part that name the secret are left out, so
  the step never reads a secret the project does not declare.
- **Order of the steps.** The job runs its steps in this order: look for the tag (and check it out when it exists), set
  the tools up, install the engine, the version steps, the build steps, write the release files and open the release pull
  request, wait for the merge and tag it, make the release of the host with its files, then the publications, and finally
  bring the release back to the development branch.
- **A run again after the tag.** The tag is checked out, so the version and build steps run again on the released
  commit and the files exist on the new runner. Writing the release files, the release pull request and the tag are
  skipped. The release of the host and the publications then finish what is missing
  ([BR-F6-11](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).
  A file already published is never overwritten, so a build that gives other bytes is refused.
- **No artefact, no change.** When no artefact is declared, `ReleaseJobRender.has_artefacts()` is `False`, and the
  workflow is the plain release job, byte for byte the one of today (D47). The same holds when the host has no
  `release/job.yml` part: the render then falls back to the plain `release.yml`.

```mermaid
flowchart TD
    decl{release.artefacts declared?} -- no --> plain[plain release.yml, unchanged]
    decl -- yes --> job[release/job.yml]
    job --> ver[version-steps, from step.yml]
    job --> build[build-steps, from step.yml]
    job --> pub[publish-steps, one publish.yml per artefact]
    job --> dir[artefacts-dir, the version variable]
    ver --> order[version and build: on the tag on a run again]
    build --> order
    pub --> order
```

### The rebase job of the pipeline

[`PipelineRender`](generation/pipeline/render.py) can add one more job, the rebase of the open pull requests after a
merge (REQ-T03-06, [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
It is switched on by the `git.rebase-after-merge` key of `harness.yaml`. `PipelineRender._rebase()` fills the host's
`rebase.yml` part, in `REBASE_PART`, with the development and the main branch of `harness.yaml`, and
`PipelineRender.render()` appends the job after the other jobs, the project jobs included. The release job waits only
for the jobs before it, so the release never waits for the rebase ([D42](../../../../docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)).

- **Key off or absent.** Nothing is added, and the rendered pipeline is byte for byte the one of today (D47).
- **Key on, host with a part.** The job runs on each push to the development branch, and only one run is kept at a
  time for that branch. The host's own tools rebase each open pull request onto the development branch; a pull request
  that is up to date is skipped, and a conflict gets a comment, so nothing is forced.
- **Key on, host with no part.** `_rebase()` logs a `WARNING` and adds no job. Bitbucket has no part, and a plain Git
  host has no pipeline at all.
- **Degradation.** `PipelineRender.rebase_lack(config)` returns the `Degradation` named `rebase-after-merge` when the
  key is on and a host's pipeline lacks the job, and logs a `WARNING`. It returns `None` otherwise, so the setup can
  report the lack on its done screen.

```mermaid
flowchart LR
    key{git.rebase-after-merge} -- off or absent --> same[pipeline as today]
    key -- on --> part{host has rebase.yml?}
    part -- yes --> job[rebase job, after the other jobs]
    part -- no --> warn[WARNING, no job]
    warn --> lack[rebase_lack: Degradation]
```

### The automerge job of the pipeline

The pipeline of a Git host has two parts that merge a pull request once its checks pass, and [`AutomergeJobRender`](generation/pipeline/automerge/automerge.py)
fills them from the host's own templates. A host differs only by its templates, as for the other jobs, so the code has no
branch on the host's name. GitHub, GitLab and Bitbucket each hold a `pull.yml` and an `automerge.yml`, and a host that has
neither gets no job.

```mermaid
flowchart LR
    render[PipelineRender] --> automerge[AutomergeJobRender.jobs]
    automerge --> pull[pull.yml: pull-request check]
    automerge --> merge[automerge.yml: automerge job]
    merge -- needs --> pull
    config[harness.yaml git.automerge-label] --> merge
```

1. **Fill the pull request check.** `pull.yml` is the `pull-request` job, whose id the automerge job waits for.
2. **Fill the automerge job.** `automerge.yml` waits for the jobs it is given as `needs`, and carries the label of
   `git.automerge-label` (`automerge` when the key is absent).
3. **Skip a host with neither part.** [`AutomergeJobRender.jobs()`](generation/pipeline/automerge/automerge.py) returns an empty
   list, so the CI file holds no automerge job, and no error is raised.

The report of the CI settings, [`CiSettingsReport`](generation/pipeline/agent/agent.py), lists the configured AI tools that
have no settings file for CI, through its `lacks` method ([REQ-T13-05](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)).

### The shard jobs of the test step

With `git.test-shards` above 1, [`ShardJobRender`](generation/pipeline/shard/shard.py) splits the test step of each
language pack across parallel jobs, as [REQ-T03-10](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md)
asks. [`PipelineRender`](generation/pipeline/render.py) calls it for each pack, and the host's `gate` of
[REQ-T03-06](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) waits for the result.

- **The key.** `git.test-shards` is a whole number of at least 1. With 1, `ShardJobRender.enabled()` is false and
  nothing changes: the pipeline is the same as before, byte for byte.
- **The split.** The test step is split; the install step is repeated in each shard, as `REPEATED_STEPS` says; the
  other steps run once, in the pack's own job (`ShardJobRender.once()`).
- **The jobs.** There are N shard jobs, `<job>-shard-1` to `<job>-shard-N`, and one check job, `<job>-shards`, per split
  pack folder. Each shard collects the ids of the whole suite with the runner's collect command, keeps every N-th id
  from its own index, writes those ids to its report and runs them.
- **The check.** The check compares what the shards ran with a collection of the whole suite. It fails when a test ran
  in no shard, in two, or when a shard sent no report. It waits for every shard (`needs`).
- **The gate.** On a host with a `shard/gate.txt` part (GitHub), the automerge job adds one `needs.<check>.result == 'success'` condition per check to its own, through `ShardJobRender.gate()`, so a pull request merges only once every
  shard check has passed.
- **A pack that cannot split.** When the test step names no runner that the host has parts for, `PipelineRender.shard_lacks`
  returns one `Degradation` for the pack, and `ShardJobRender.lack()` logs a `WARNING`. The pack's test step then runs
  in one job, as it does today, and the degradation is reported rather than dropped
  ([REQ-T05-07](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

```mermaid
flowchart TD
    config[harness.yaml git.test-shards] --> count{count above 1?}
    count -- no --> same[One test job, as today]
    count -- yes --> runner{runner with parts on the host?}
    runner -- no --> lack["PipelineRender.shard_lacks: a WARNING, one test job"]
    runner -- yes --> once[Pack job: every step but test]
    once --> shards[N shard jobs: install, collect, keep every N-th id, run]
    shards --> check[Check job: every test ran in exactly one shard]
    check --> gate[Automerge gate: waits for every check]
```

### Errors and exit codes

Every setup error is an [`SESetupError`](exception/setup_errors.py) with its exit code. A usage error, such as a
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
| `SESetupStepUnboundError` | `FAILURE` | The run of a step is built before its factory is bound to a step |
| `SESetupReplayError` and its subclasses | `USAGE` (exit code 2) | The replay refuses: a file that is not the folder's `harness.yaml`, an unreadable file, a credential, an unknown name or a clash |
| `SEInvalidHarnessConfigException` | `USAGE` (exit code 2) | `harness.yaml` has an invalid or missing key: the model refuses it, not a replay error |

The stages keep their own families. Each has a base that carries the exit code, and every class below it is raised after an `ERROR` log.

| Family and file | Class | Exit code | Raised when |
| --- | --- | --- | --- |
| `SESetupVerificationError`, [`setup_verification_errors.py`](check/verification/exception/setup_verification_errors.py) | `SESetupVerificationProblems` | `FAILURE` | `hscaffold doctor` finds problems in what the setup generated |
| `SEPackSetError`, [`pack_set_errors.py`](generation/pack/exception/pack_set_errors.py) | `SEPackSetPackInvalid` | `FAILURE` | A registered class is no `LanguagePack` |
| | `SEPackSetPackUnknown` | `FAILURE` | The configuration does not list the pack asked for |
| `SERepositoryInitError`, [`repository_init_errors.py`](generation/repository/exception/repository_init_errors.py) | `SERepositoryInitGitFailed` | `FAILURE` | Git is missing or fails to initialise the repository |
| `SESetupSequenceError`, [`setup_sequence_errors.py`](generation/sequence/exception/setup_sequence_errors.py) | `SESetupSequenceConfigUnreadable` | `FAILURE` | `harness.yaml` cannot be read to compute its hash |
| | `SESetupSequenceStepFailed` | `FAILURE` | A step fails, after it is recorded as failed |
| `SESetupStateFileError`, [`setup_state_file_errors.py`](generation/sequence/state/exception/setup_state_file_errors.py) | `SESetupStateFileInvalid` | `FAILURE` | `setup.json` holds data that is no valid setup state |
| | `SESetupStateFileUnparsable` | `FAILURE` | `setup.json` is not valid JSON |
| | `SESetupStateFileUnreadable` | `FAILURE` | `setup.json` exists but cannot be read |
| | `SESetupStateFileUnwritable` | `FAILURE` | `setup.json` cannot be written or removed |
| `SEStepWriterError`, [`step_writer_errors.py`](generation/step/file/exception/step_writer_errors.py) | `SEStepWriterUnmanagedFile` | `FAILURE` | A file to write exists, holds other bytes and is listed by no manifest |
| | `SEStepWriterUnwritable` | `FAILURE` | A file of a step cannot be written |
| `SESetupResumeError`, [`setup_resume_errors.py`](init/resume/exception/setup_resume_errors.py) | `SESetupResumeConfigChanged` | `FAILURE` | `harness.yaml` is missing or changed since the setup began |
| | `SESetupResumeFinished` | `FAILURE` | There is no state but the project holds a manifest: the setup is finished |
| | `SESetupResumeStateDamaged` | `FAILURE` | The setup state cannot be read or is invalid |
| `SESetupReplayError`, [`setup_replay_errors.py`](init/replay/exception/setup_replay_errors.py) | `SESetupReplayClashError` | `USAGE` | Two sources of the summary write the same path |
| | `SESetupReplayConfigElsewhereError` | `USAGE` | `--config` names a file that is not the folder's own `harness.yaml` |
| | `SESetupReplayCredentialError` | `USAGE` | A value of `harness.yaml` looks like a credential |
| | `SESetupReplayFileError` | `USAGE` | The file is missing, unreadable or not YAML |
| | `SESetupReplayUnknownNameError` | `USAGE` | A name of `harness.yaml` is not installed in the registry |
| `SESetupConfigurationError`, [`setup_configuration_errors.py`](wizard/exception/setup_configuration_errors.py) | `SESetupConfigurationIncompleteError` | `FAILURE` | The wizard's answers lack the project, git or project-management section |

### The requirements interview

The interview is a skill of the AI coding tool, not a program ([D30](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md)).
Its data is read here, and its flow is in [`interview/`](interview/), run by
[`Interview.interview()`](interview/interview.py):

1. **Refuse without a terminal.** With no terminal it logs an error and raises `SETerminalNonInteractiveError`.
2. **Read the configuration.** When `harness.yaml` exists, [`HarnessConfigFile`](../../core/config/file.py)
   loads it. Without it, no skill is written and the flow says to run `hscaffold init`, then `hscaffold upgrade`.
3. **Scan the folder, read only.** [`ProposalScan`](interview/question/proposal/scan.py) reads the `proposal-markers`
   section of [`app.yaml`](../../conf/app.yaml) and keeps a finding for each marker whose file
   exists in the folder.
4. **Install the skill.** With a configuration, `Interview` picks the tools: the `--tool` one, or every configured one. A tool
   that is not configured, or no tool at all, raises `SEInterviewToolMissing`.
   [`InterviewSkillInstall`](interview/skill/install.py) then writes the missing `interview` skills of each tool, in every
   scope. An existing file is never replaced.
5. **Create the record.** [`AnswerRecorder`](interview/answer/recorder.py) and
   [`InterviewRecordFile`](interview/record/record.py) write `docs/INTERVIEW.md` atomically, as a draft with each finding
   proposed on the question that carries its harness key. An existing record is kept as it is, and the flow offers
   `--resume` and `--review`. Without a question source the record holds no topic.
6. **Print the proposals.** Each finding is printed with its key, its value and its source, then `The scan found nothing it
   recognises.` for a folder that holds a project and no finding, then the next step for each tool.

**No question source is wired yet.** [`QuestionSource`](interview/question/source/source.py) is a protocol of three methods,
`catalogue_version()`, `topics()` and `questions(topic_id)`, and no class implements it. `hscaffold interview` builds
`Interview` without one, so a record created today lists no topic, and `--resume` can name no next question. The
[`CatalogFile`](interview/catalog/catalog.py), [`TopicSelection`](interview/catalog/topic/selection.py),
[`CoverageFile`](interview/catalog/coverage/coverage.py) and [`QuestionScreen`](interview/question/screen.py) below are built
and tested but called by no flow yet.

The data files are read by [`InterviewFile`](interview/catalog/file.py), with one reader per file: [`CatalogFile`](interview/catalog/catalog.py)
joins the functional and technical catalogues, refusing two parts of different versions (`SEInterviewVersionMismatch`), and adds the fragment of each chosen language pack, read from `pack.<pack>.interview` of [`app.yaml`](../../conf/app.yaml) (or an `interview.yaml` file beside the pack), without ever removing a
question. A question a pack adds is asked only when that language is chosen (`language:<pack>`), and [`CoverageFile`](interview/catalog/coverage/coverage.py) checks the technical
coverage. [`TopicSelection`](interview/catalog/topic/selection.py) decides which topics a project is asked, from its facts, with `select()` and the public `holds(condition, facts)`, and
never changes the catalogue passed in. A condition is `or` of `and` terms. Its conditions are `always`, `gui`, `existing`, `module:<name>`, `language:<name>`
and `answer:<topic-id>`.

The resume order holds the storage topics back. [`InterviewResume`](interview/mode/resume/resume.py) answers `--resume`:
the topics it lists as to do skip the storage topics, TT-34 Data storage and TT-35 Data model and schema migrations, while
the personas and the entities are not confirmed complete. [`StorageGate`](../spec/data/model/gate/gate.py) decides that,
and the flow then prints the line that says what the held topics wait for, naming the missing parts. The
gate opens when the person confirms the personas and the entities, or lifts it with the option to ask storage now, and
the other topics are asked meanwhile ([BR-F11-09](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)).

The errors of the data files and of the flow are one family, [`SEInterviewError`](interview/exception/interview_errors.py), listed
in that file with their exit codes:

| `SEInterviewError` subclass | Exit code | Raised when |
| --- | --- | --- |
| `SEInterviewConfirmerMissing` | `USAGE` | A confirmation of the record names nobody |
| `SEInterviewFileInvalid` | `FAILURE` | The data of an interview file does not validate against its model |
| `SEInterviewFileMissing` | `FAILURE` | An interview file does not exist |
| `SEInterviewFileUnparsable` | `FAILURE` | The text of an interview file is not valid YAML |
| `SEInterviewFileUnreadable` | `FAILURE` | An interview file is a folder, cannot be read or is not UTF-8 |
| `SEInterviewFragmentRefused` | `FAILURE` | A pack fragment names an unknown topic or question, or adds a question id the topic holds |
| `SEInterviewMarkersUnreadable` | `FAILURE` | The markers catalogue of the scan cannot be read or is invalid |
| `SEInterviewOptionUnknown` | `USAGE` | An answer names an option the question does not offer |
| `SEInterviewOptionsConflict` | `USAGE` | More than one of `--report`, `--resume`, `--review` and `--topic` is given |
| `SEInterviewReasonMissing` | `USAGE` | A topic is left open or not applicable with no reason |
| `SEInterviewRecordConflicted` | `FAILURE` | The record holds Git conflict markers |
| `SEInterviewRecordMissing` | `FAILURE` | There is no record to read |
| `SEInterviewRecordUnparsable` | `FAILURE` | The record cannot be read or parsed |
| `SEInterviewRecordUnsettled` | `FAILURE` | A record that still has unsettled topics or proposals is confirmed |
| `SEInterviewRecordUnwritable` | `FAILURE` | The record cannot be created or written |
| `SEInterviewToolMissing` | `USAGE` | There is no AI coding tool to interview with |
| `SEInterviewTopicUnknown` | `USAGE` | A question names a topic the record lacks |
| `SEInterviewVersionMismatch` | `FAILURE` | The two parts of the catalogue carry different versions |

### The facilitation of a topic

The facilitation is opt-in ([UC-F11-08](../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md)).
Off by default, [`InterviewFacilitation`](interview/facilitation/facilitation.py) changes nothing, and the interview
is today's ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
When it is on and an AI coding tool is set up, it runs in three ways:

```mermaid
flowchart TD
    topic["Topic of the record"] --> on{Facilitation on, an agent set?}
    on -- no --> keep["Record unchanged, the interview goes on"]
    on -- yes --> kind{Which facilitation?}
    kind -- panel --> panel["InterviewPanel: five role agents, each alone"]
    kind -- technique --> tech["HeadlessProposalAgent: interviewer, one technique"]
    panel --> props["Proposals, merged in order"]
    tech --> props
    props --> choice["ProposalChoice: one proposal at a time"]
    choice -- chosen --> rec["Answer recorded as the person's"]
    choice -- rejected or stopped --> keep
    band["ObjectiveBandAsk: Passable, Good, Excellent"] --> open["Open bands stay open with a question"]
```

1. **Refuse an unknown topic.** [`InterviewFacilitation.facilitate()`](interview/facilitation/facilitation.py) first
   checks that the record holds the topic, and raises `SEFacilitationTopicUnknown` when it does not.
2. **Ask the panel.** [`InterviewPanel`](interview/facilitation/panel/panel.py) asks each of its five roles (analyst,
   product manager, UX designer, architect, product owner) to read the record alone. No role sees another's proposals.
   The asks run together, the proposals are merged in order with a repeated question dropped, and the error of the
   first failing role is raised once every ask has ended.
3. **Run a technique.** [`InterviewFacilitation.run_technique()`](interview/facilitation/facilitation.py) asks one agent
   for one elicitation technique: advanced elicitation, brainstorming, a PRFAQ or a probe (`FacilitationTechnique`).
4. **Start each agent through the adapter.** [`ProposalAgent`](interview/facilitation/agent/agent.py) is the interface.
   [`HeadlessProposalAgent`](interview/facilitation/agent/headless/headless.py) makes one one-shot call
   ([`OneShotAgent`](../../engine/orchestrator/run/agent/call/call.py)) per ask, of kind `interviewer`, through the AI
   coding tool adapter: **no tool**, so it may not read, edit, write or run anything, and it works in an empty throwaway
   folder ([REQ-T06-02](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
   The class keeps only its brief, its typed answer model and the guard that maps the call's errors to
   `SEFacilitationAgentFailed`. A changed file is refused (`SEAgentWriteRefused`) and reported in that family.
   Its brief comes from the `interview-briefs` section of [`app.yaml`](../../conf/app.yaml) (`roles` and `techniques`),
   and its prompt asks for one JSON object of proposals. The agent runs at the mid tier, with a timeout of 600 seconds.
5. **Show the choices.** [`ProposalChoice`](interview/facilitation/choice/choice.py) shows each proposal alone, its
   recommended option first ([BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
   Only a number, a typed answer or a chosen option is recorded, with the person's name. A rejected proposal is dropped,
   and a proposal stays a proposal until it is chosen ([BR-F11-03](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
6. **Ask the objectives in three bands.** [`ObjectiveBandAsk`](interview/facilitation/band/band.py) asks each missing
   band of an objective: Passable, Good and Excellent. It keeps every value given and never refuses an objective. A band
   left empty stays open, with its question in the record ([BR-F11-08](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md)).

**It never writes a file.** `facilitate()` and `run_technique()` return the record they were given, unchanged, or the
record with the chosen answers. The caller writes it, so a failure changes no file. When the agent fails, the
[`FAILED`](interview/facilitation/facilitation.py) line says so, the record is returned unchanged, and the interview
goes on without the facilitation.

| `SEFacilitationError` subclass | Exit code | Raised when |
| --- | --- | --- |
| `SEFacilitationAgentFailed` | `FAILURE` | An agent of the panel or of a technique fails, or gives no readable list of proposals |
| `SEFacilitationTopicUnknown` | `USAGE` | The topic asked for is not in the record |

> [!NOTE]
> **Proposed, not wired yet:** `hscaffold interview --facilitate`, and the `interview.facilitation` and
> `interview.panel` keys of `harness.yaml`, are Proposed. Until they are wired, no flow starts the facilitation.

### The record's life

The record of `docs/INTERVIEW.md` carries a status, [`RecordStatus`](../../model/module/setup/interview/record/enums.py), which
only the person's confirmation sets to confirmed. The interview creates it as a draft, review moves it to in review, and a
revisit moves it back to in review, clearing the confirmation.

```mermaid
stateDiagram-v2
    [*] --> draft: hscaffold interview creates the record
    draft --> in_review: review, once every topic is settled and no key differs
    draft --> in_review: revisit saves a changed answer
    in_review --> confirmed: review, a yes and the name of who confirms
    confirmed --> in_review: revisit saves a changed answer, the confirmation is cleared
    confirmed --> [*]: the specifications are generated from the record
```

1. **Create the draft.** [`Interview`](interview/interview.py) builds a draft with [`AnswerRecorder`](interview/answer/recorder.py)
   and writes it with [`InterviewRecordFile.write()`](interview/record/record.py), which is atomic. An
   existing record is kept as it is.
2. **Read the record.** [`InterviewRecordFile.read()`](interview/record/record.py) parses the machine-readable
   block of the file. A damaged block, an unknown key or a conflict marker left by Git refuses the read and names the line,
   so every mode stops before it changes anything.
3. **Move to in review.** [`InterviewReview.review()`](interview/mode/review/review.py) first asks the record whether it is
   confirmable, and lists the gaps and stops if not. It then compares the keys with `harness.yaml`, and stops if one differs.
   Only then does it write the in-review status, before the question, so a no leaves the record in review.
4. **Confirm.** On a yes, and a name, [`InterviewReview.confirm()`](interview/mode/review/review.py) sets the status to
   confirmed with the date and the name. Any other answer, or no name, leaves the record in review.
5. **Revisit after a change.** [`InterviewRevisit.revise()`](interview/mode/revisit/revisit.py) keeps the old answer in the
   history of the new one, sets the status to in review and clears the confirmation.

### Checking, resuming and reviewing the interview

[`Interview.dispatch()`](interview/interview.py) runs one mode. At most one of `report`, `resume`, `review` and `topic` may be
given: with two, it raises `SEInterviewOptionsConflict` before reading anything. With none, it starts the interview.

```mermaid
flowchart TD
    dispatch[Interview.dispatch] --> one{More than one mode?}
    one -- yes --> conflict[SEInterviewOptionsConflict: nothing is read]
    one -- no --> mode{Mode}
    mode -- none --> start[interview: skill, record, proposals]
    mode -- report --> report[InterviewReport: S-F11-02, read only]
    mode -- resume --> resume[InterviewResume: shows the place, carries the keys]
    mode -- review --> review[InterviewReview: moves to in review, confirms on a yes]
    mode -- topic --> revisit[InterviewRevisit.show: the topic and its answers]
```

- **The check and coverage report.** [`InterviewReport.report()`](interview/mode/report/report.py) reads the record and
  prints [S-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)
  with its `display()`: a row of counts per part, from the `PartCount` models that `counts()` gives, with
  the proposals, the open topics, the topics not applicable with their reasons, and the topics to do. It names the next
  action, and it never writes a file. It exits `SUCCESS` for a confirmed or confirmable record and `FAILURE` for any other. Only key names of `harness.yaml` are shown, never a value.
- **The resume.** [`InterviewResume.resume()`](interview/mode/resume/resume.py) refuses without a terminal, and prints
  the coverage, the last answer and its date, and the next question or topic. A confirmed record is named and left alone.
  It carries the technical answers into `harness.yaml`, without overwriting, and it lists each key that differs. The record
  is the only state, so the resume never writes `docs/INTERVIEW.md`. The next topic is the first in progress, else the first pending, else the first to review, and the next question is the first of it with no settled answer, which needs a question source.
- **The review and confirmation.** [`InterviewReview.review()`](interview/mode/review/review.py) is the only path to
  confirmation (see the record's life). It refuses without a terminal, and it lists each key that differs from `harness.yaml`
  and stops, so a difference is never settled by the tool. A record that cannot be confirmed yet, a differing key and a missing name each end with `FAILURE`. A no leaves it in review with `SUCCESS`.
- **The revisit.** [`InterviewRevisit.show()`](interview/mode/revisit/revisit.py) prints one topic, its answers and the
  next step, with the closest ids and titles (at most three) when the id is unknown, in a `SEInterviewTopicUnknown`. [`InterviewRevisit.save()`](interview/mode/revisit/revisit.py)
  writes a revised answer: it writes `harness.yaml` first, with the changed key overwritten if the record names it, and then the
  record, so an invalid value changes neither file.

### The answers that flow into harness.yaml

[`InterviewAnswers`](interview/answer/config/config.py) turns the answered technical topics of the record into the keys
of `harness.yaml`. Only the sections the wizard reads are carried, the six of
[`WizardAnswers.INTERVIEW_KEYS`](../../model/module/setup/wizard/answer/answers.py), and only as a dotted key such as `git.host`, or as `languages`, which collects its answers into a list. A write is whole or
nothing: every key is computed first, then `harness.yaml` is written once.

```mermaid
flowchart TD
    rec[(docs/INTERVIEW.md: answered topics)] --> vals[InterviewAnswers.values: AnswerCarry models of the answered keys of the wizard's sections]
    vals --> held{Key held by harness.yaml?}
    held -- no --> write[Written to harness.yaml]
    held -- yes, same value --> kept[Left as it is]
    held -- yes, other value --> diff[Listed as differing, overwritten only if the revisit names it]
    write --> cfg[(harness.yaml)]
    kept --> cfg
    diff --> cfg
    cfg --> wiz[InterviewAnswers.read: kept answers, checked and shown by the wizard]
    wiz --> steps[WizardStep: the answer is not asked again, BR-F11-07]
```

1. **Compute the keys.** [`InterviewAnswers.values()`](interview/answer/config/config.py) keeps the answered answers
   whose key is one the wizard reads, and gives each as an [`AnswerCarry`](../../model/module/setup/interview/answer/carry/carry.py), a key with its value: the id of the chosen option, or the typed text for the free option.
2. **Compare with the file.** [`InterviewAnswers.differences()`](interview/answer/config/config.py) lists the keys that
   `harness.yaml` already holds with another value. Such a key is never written by a resume, and a review refuses to confirm
   while one differs.
3. **Carry the keys.** [`InterviewAnswers.carry()`](interview/answer/config/config.py) writes the keys the file lacks,
   and only the named keys that differ. Its logs name keys and counts, never a value.
4. **Keep them in the wizard.** The wizard reads the answers with [`InterviewAnswers.read()`](interview/answer/config/config.py), which
   keeps a valid one and shows it, so the step does not ask it again.

### Assumptions the specifications leave open

- **Keys are carried only for the sections the wizard reads.** BR-F11-07 names the wizard's steps, so the other keys stay out of
  `harness.yaml`.
- **Differences are listed, not settled.** UC-F11-04 step 6b asks, for each differing key, which value stands. This version
  lists the keys and leaves the file alone, so the person settles them by changing `harness.yaml` or by a revisit.
- **A resume writes no record.** The Proposed header line of UC-F11-04 (the date of the resume, and a "Paused on" line) is not
  built, so the resume changes only `harness.yaml`, and only the missing keys.

### Reference of the other public methods

The flows above name the main methods. These are the others, with what each one really does.

| Class and method | Does | Returns or raises |
| --- | --- | --- |
| `CredentialScan.find_credential(config)` | Dumps the configuration with its kebab-case keys and walks every string, depth first, until `looks_like_token` accepts one | The path of that value, such as `project-management.site` or `ai-tools[0].id`, or `None`. Never raises |
| `CredentialScan.scan_config(config)` | Calls `find_credential` and refuses the configuration when it finds one | Raises `SESetupReplayCredentialError` |
| `MachineCheck.require(results)` | Goes through the results in order and stops at the first required one that failed, by its name | Raises `SESetupGitMissingError` for `Git` or `SESetupFolderUnwritableError` for `Write access`. Any other failed name is only logged |
| `RepositoryInit.close()` | Stops nothing: the `GitCommand` of `git init` closes its own process | Nothing |
| `StepRun.close()` | Releases nothing: what the step wrote stays, and its outcome is in `reason` | Nothing |
| `PackSet.entries(config)` | Lists each language of the configuration with its toolchain, `None` for a bare id | `List[Tuple[str, Optional[str]]]` |
| `PackSet.overrides(config, root)` | Gives the overrides folder of a scope, with the comment style of each file type of every listed pack, read from the packs' comment styles | `OverrideFolder`. Raises `SEPackSetPackInvalid` |
| `PackSet.lacks(config)` | Lists the commands each listed pack lacks, because its `languages` entry does not declare them, and logs each one | `List[PackLack]`, in pack order |
| `SetupSequence.config_hash()` | Hashes the project's `harness.yaml` through `TextFile.digest_of`, the value the resume compares | `str`, `sha256:<hex>`. Raises `SESetupSequenceConfigUnreadable` on an `OSError` |
| `SetupStateFile.location(project_root)` | Gives the place of `setup.json` below the project root | `Path` |
| `SetupStateFile.parse(path)` | Reads, parses and validates one `setup.json` | `SetupState`. Raises the unreadable, unparsable and invalid state file errors |
| `SetupStateFile.to_json(state)` | Renders a state as JSON with kebab-case keys, `None` values left out, keys sorted, steps sorted by order, indented by two and ending with one line end | `str` |
| `StepFiles.pack_templates_folder(pack)` | Gives the pack's folder of `conf/templates/pack/<pack>/` for a shipped pack, and the `templates` folder beside the module of a third-party one | `Path` |
| `SetupReplay.check_names(config)` | Checks each language pack and AI coding tool against the registry, and gives the toolchains each pack declares | `List[PackToolchains]`. Raises `SESetupReplayUnknownNameError` for an unknown name, or `SELanguageConfigUnknownToolchain` |
| `SetupReplay.load_config()` | Loads and validates the file to replay | `HarnessConfig`. Raises `SESetupReplayConfigElsewhereError` or `SESetupReplayFileError` |
| `SummaryFlow.groups(config)` | Gathers the skeleton group of each pack, then the group of each configured AI tool whose adapter the lookup finds, without the harness group. A tool with no adapter is logged at `WARNING` and left out | `List[SummaryFileGroup]` |
| `SummaryFlow.groups_by_scope(config)` | The grouping the replay uses: one group per pack, then, for each scope in the order `AdapterLookup.scopes` gives, the tools of that scope paired with their adapters | `List[SummaryFileGroup]` |
| `SummaryFlow.ask_step()` | Asks which of the six steps to change, with no default, through `ChoicePrompt` | `SummaryStep`. Raises `SETerminalNonInteractiveError` when nobody can answer |
| `SetupWizard.show_folder(result)` | Writes the result of the folder check | Nothing |
| `AnswerRecorder.type_answer(record, question, text, person, on)` | Records the stripped text as an `answered` answer with the option `free`, given by `person`. The topic becomes `answered` | A new `InterviewRecord`. Raises `SEInterviewTopicUnknown` when the record lacks the topic of the question |
| `AnswerRecorder.propose(record, question, answer, proposed_by, source, on)` | Records a `proposed` answer by `agent`, `scan` or a pack id. A `pending` topic becomes `in-progress`, and nothing counts as answered until the person chooses it | A new `InterviewRecord`. Raises `SEInterviewTopicUnknown` |
| `AnswerRecorder.leave_open(record, question, reason, person, on)` | Records an `open` answer with its stripped reason, and the topic becomes `open` with that reason | A new `InterviewRecord`. Raises `SEInterviewReasonMissing` for a blank reason and `SEInterviewTopicUnknown` |
| `AnswerRecorder.not_applicable(record, question, reason, person, on)` | Records a `not-applicable` answer with its stripped reason, and the topic becomes `not-applicable` with that reason | A new `InterviewRecord`. Raises `SEInterviewReasonMissing` for a blank reason and `SEInterviewTopicUnknown` |
| `CatalogFile.add_fragment(catalog, pack, folder)` | Adds the fragment of a pack to a catalogue, leaving the given one as it is | A new validated catalogue, the same one when the pack has no fragment. Raises the file errors and `SEInterviewFragmentRefused` |
| `CoverageFile.uncovered(coverage, reference)` | Names every row that no topic of the catalogue covers | One line per problem, in row order |
| `TopicSelection.select(catalogue, facts)` | Selects the topics a project is asked, with their applying questions and options | Copies of the topics, in catalogue order |
| `InterviewReport.counts(record)` | Counts the topics of each part of the interview, then a `total` part | `List[PartCount]`, one model per part, in the order of the parts |
| `InterviewReport.keys_written(record)` | Lists the keys of the answered answers that `harness.yaml` holds | Sorted dotted keys, empty when the file is missing or unreadable |
| `InterviewResume.next_topic(record)` | Finds the topic to go on with: first in progress, else first pending, else first to review | `Optional[InterviewTopic]` |
| `InterviewResume.next_question(record)` | Takes the question source's questions of the next topic and gives the first with no answered, open or not-applicable answer. It needs a question source | `Optional[InterviewQuestion]`: `None` without a source, without a topic or when every question is settled |
| `ProposalScan.holds_project()` | Tells whether the folder holds an entry other than `.git` and `harness.yaml`. A folder that does not exist holds none | `bool` |
| `ProposalScan.findings()` | Proposes a value for each marker whose file exists in the folder | `List[ScanFinding]` sorted by key then value. Raises `SEInterviewMarkersUnreadable` |
| `QuestionScreen.lines(question)` | Builds the lines of a question: `<Part> <n> of <total>. <topic id> <topic title>.`, the text, the numbered options with `(Recommended)` or `(Proposed, from <source>)`, `0. Other: type your own answer`, the proposal note when an option is proposed, the key line when the question has a harness key, and the actions | `List[str]` |
| `QuestionSource.catalogue_version()` | Gives the version of the catalogue | `str` |
| `InterviewRecordFile.to_text(record)` | Builds the text of `docs/INTERVIEW.md`: the header, one section per topic, the decisions, proposals, open and not-applicable tables, the next step and the machine-readable `yaml` block that `read` parses. Ends with one line feed | `str` |
| `InterviewSkillInstall.skill_files(config, scope, tool)` | Renders the interview skill files of one scope, for one tool or all. Writes nothing | Sorted `(ManagedFile, bytes)` pairs |

`ResumeOutcome`, in [`init/resume/enums.py`](init/resume/enums.py), says how a resume ended: `declined` (the person refused,
nothing changed), `no-setup` (there was nothing to resume, nothing changed) or `resumed` (the steps not done were played).

### The data files of the interview

| File | Holds |
| --- | --- |
| [`app.yaml`, `interview-catalog`](../../conf/app.yaml) | The catalogue: `functional`, version `0.1.0.dev0` and 29 topics `FT-nn`, and `technical`, the same version and 76 topics `TT-nn`, grouped (`group: conventions`...). Each topic has its condition, the keys it sets, what it becomes and its questions with their options |
| [`app.yaml`, `interview-coverage`](../../conf/app.yaml) | The technical coverage of SimpleERP, under `simpleerp`: 572 rows, each a SimpleERP page (`source`), its group and the topics that cover it (`covered-by`), checked against a date. `CoverageFile.uncovered` reads it |
| [`app.yaml`, `proposal-markers`](../../conf/app.yaml) | The markers of the scan: a file of the folder that proposes a value for a key |
| [`app.yaml`, `interview-briefs`](../../conf/app.yaml) | The briefs of the panel: one per role and one per technique, read by `HeadlessProposalAgent` |
| [`app.yaml`, `pack.<pack>.interview`](../../conf/app.yaml) | The fragment of a language pack: the options and questions it adds to the catalogue |
| [`conf/templates/`](../../conf/templates/) | The templates of the adapters (`adapter/`) and of the packs (`pack/`), with `spec/` and `ticket/` |

### Company question and overrides

The wizard's `CompanyStep` asks for a company repository, after the interview and before the packs are chosen (D61,
[`REQ-T01-13`](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)). In generation, `PackSet.overrides` gives the company's overrides folder as the layer over the engine's, and the
managed files it writes list their `layers` ([`BR-F3-11`](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)).

## 🕸️ Code graph

![graphify graph of setup](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `InterviewRecordFile`,
`SummaryFlow`, `PackSet`, `InitFlow` and `SetupWizard`: `InterviewRecordFile` reads and writes the record that every
interview mode works on, `SummaryFlow` builds the summary and asks for its confirmation, `PackSet` holds the language
packs a configuration lists, with their toolchains and folders, and gives each pack its `languages` entry, `InitFlow` runs the interactive `hscaffold init`, and
`SetupWizard` asks its steps.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/setup
```

## 📁 Structure

```text
setup/
├── README.md                 # This page
├── __init__.py
├── check/                    # The checks of the setup: folder, machine, typed credential and generated files
│   ├── credential/           # CredentialScan: spots a typed or saved credential
│   ├── folder/               # FolderCheck: the folder of the setup
│   ├── machine/              # MachineCheck: the tools and the write access, Git through GitCommand
│   │   └── probe/            # MachineProbe: the AsyncRunnable of git --version, and its factory, no longer used by the check
│   └── verification/         # SetupVerification: runs the doctor's checks on the generated files
├── exception/                # SESetupError family
├── generation/               # SetupGeneration: generates the project once the summary is confirmed, up to S-F1-05
│   ├── pack/                 # PackSet (set.py): the language packs a configuration lists, with toolchain and folders
│   ├── pipeline/             # PipelineRender: one CI job per language pack, from the host's templates
│   ├── repository/           # RepositoryInit: runs git init through GitCommand, never a commit
│   │   └── factory/          # RepositoryInitFactory: builds one git init per project folder
│   ├── sequence/             # SetupSequence: plans the steps, runs them in order and records each one
│   │   └── state/            # SetupStateFile: reads, writes and removes .hscaffold/setup.json
│   └── step/
│       ├── file/             # StepFiles: renders the files of a step, writes them and records them in the manifest
│       ├── performer/        # StepPerformer: performs each step by its kind, with a progress bar
│       └── run/              # StepRun: the AsyncRunnable of one step, the result in reason
│           ├── factory/      # StepRunFactory: for_step binds a factory to a step, create builds its run
│           └── performed/    # PerformedStep: the run that awaits the StepPerformer
│               └── factory/  # PerformedStepFactory: binds the performer of the generation to each step
├── init/                     # InitFlow: resumes first, then runs the wizard up to the done screen, or the replay
│   ├── replay/               # SetupReplay: replays harness.yaml without a question (UC-F1-08)
│   ├── resume/               # SetupResume: finds, refuses, shows, asks and plays an interrupted setup, up to S-F1-05
│   └── summary/              # SummaryFlow: builds the summary, shows it (S-F1-03), asks y, n or e, writes harness.yaml
├── interview/                # The requirements interview: flow, record, check, resume, review, revisit and keys
│   ├── answer/               # AnswerRecorder: the answers and their record
│   │   └── config/           # InterviewAnswers: the harness keys the answers set, read by the wizard
│   ├── catalog/              # CatalogFile: the functional and technical catalogues, and the packs' fragments (app.yaml)
│   │   ├── file.py           # InterviewFile: reads one YAML section of the interview into its model
│   │   ├── coverage/         # CoverageFile: the technical coverage of SimpleERP (app.yaml)
│   │   └── topic/            # TopicSelection: the topics a project is asked
│   ├── exception/            # SEInterviewError family, of the data files and of the flow
│   ├── facilitation/         # InterviewFacilitation: the opt-in facilitation of a topic (UC-F11-08), off by default
│   │   ├── facilitation.py   # InterviewFacilitation: the panel or a technique, then the choice, and no file
│   │   ├── agent/            # ProposalAgent: the interface, and headless/ HeadlessProposalAgent, with no tool
│   │   ├── band/             # ObjectiveBandAsk: the three bands of each objective
│   │   ├── choice/           # ProposalChoice: one proposal at a time, only a chosen one recorded
│   │   ├── exception/        # SEFacilitationError family
│   │   └── panel/            # InterviewPanel: the five role agents, each reading the record alone
│   ├── mode/                 # The modes that Interview.dispatch runs
│   │   ├── report/           # InterviewReport: the coverage report (S-F11-02)
│   │   ├── resume/           # InterviewResume
│   │   ├── review/           # InterviewReview
│   │   └── revisit/          # InterviewRevisit
│   ├── question/             # The question on the screen
│   │   ├── screen.py         # QuestionScreen: prints one question through the terminal kit
│   │   ├── proposal/         # ProposalScan: proposes each finding of the folder, from the proposal-markers section
│   │   └── source/           # source.py, QuestionSource: where the questions come from
│   ├── record/               # InterviewRecordFile: reads and writes docs/INTERVIEW.md
│   └── skill/                # InterviewSkillInstall: installs the interview skill of each AI tool
└── wizard/                   # SetupWizard: the welcome, the steps, and the configuration of their answers
    └── step/                 # WizardStep: the base of the steps
        ├── ai/               # AiToolStep: the AI coding tools and their scope
        ├── host/             # GitHostStep: the git host
        ├── language/         # LanguageStep: the language packs and the toolchain of each
        ├── management/       # ManagementToolStep: the project management tool
        ├── module/           # ModuleStep: the modules this version builds
        └── project/          # ProjectStep: the project name and settings
```

## 🚀 Usage

```bash
hscaffold init [FOLDER]          # the setup wizard, in FOLDER or the current folder
hscaffold init --config harness.yaml # the replay of a saved setup, from the folder that holds the file, asks nothing
hscaffold interview              # the requirements interview, every AI coding tool of harness.yaml
hscaffold interview --tool codex # one tool only
hscaffold interview --report     # the coverage report, changes nothing
hscaffold interview --resume     # continues an interrupted interview, needs a terminal
hscaffold interview --review     # reviews and confirms the record, needs a terminal
hscaffold interview --topic FT-09 # revisits one topic after a change, needs a terminal
```

`Interview.dispatch()` runs the modes: `--report` prints the coverage report, `--resume` continues the interview,
`--review` confirms the record and `--topic <id>` shows one topic for a revisit. The four options reach dispatch from
`InterviewCommand`, which holds no logic.

`hscaffold init` runs from an interactive terminal. It asks the steps, shows the summary, writes `harness.yaml` on
confirmation and generates the project. `hscaffold init --config harness.yaml` replays a saved setup from the folder that holds the file: it asks nothing, prints
the summary and generates the project, and it exits with code 2 on a refused file. The skeleton and the harness are
generated by `SetupGeneration`, which the replay calls, and which `InitFlow.init()` calls once the summary is confirmed. The command class is in [`command/`](../../command/README.md)
and calls `InitFlow.launch()`, so it holds no logic.

## ✅ Testing

```bash
uv run pytest tests/module/setup -n 2
uv run pytest tests/contract/interview/skill -n 2
uv run pytest tests/e2e/generation -n 2
```

`tests/module/setup/` runs the wizard, its steps, its checks, the summary and the confirmation. The skill contract
([`tests/contract/interview/skill/`](../../../../tests/contract/README.md)) checks that each tool gets its skill at its
paths, that the manifest lists it and that the doctor finds no fault with it. The generation is checked end to end, on
temporary folders, by [`tests/e2e/generation/`](../../../../tests/e2e/README.md).

## 📖 Related documentation

- [F1, the project setup](../../../../docs/specs/02-functional/f01-project-setup/README.md), with its use cases, screens and business rules.
- [F11, the requirements interview](../../../../docs/specs/02-functional/f11-requirements-interview/README.md), with its use cases, business rules, data and screens.
- [The question catalogue](../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md) and [the technical coverage](../../../../docs/specs/02-functional/f11-requirements-interview/technical-coverage.md).
- [D30, the requirements interview is a skill](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md), [D39, the toolchain is chosen per pack](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) and [D3, language packs](../../../../docs/specs/06-decisions/product/d3-language-packs.md).
- [Command classes](../../command/README.md) and the [interview models](../../model/module/setup/interview/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
