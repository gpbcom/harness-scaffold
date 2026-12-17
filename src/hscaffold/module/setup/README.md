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
  checks the terminal, the machine and the folder, then asks the steps in order, and keeps every answer <b>in memory</b>.
  Its <b>summary</b> of every file it would write, and the confirmation that writes <b>one file</b>, <code>harness.yaml</code>,
  only once the person confirms, are built here, and the command runs them. The module also holds the
  <b>requirements interview</b>, which reads the question
  <b>catalogue</b> and records every answer in <b>one file</b>, <code>docs/INTERVIEW.md</code>.
</p>

> [!NOTE]
> **Status:** `hscaffold init` runs the whole setup: the wizard, the summary with its edit loop, and the confirmation
> that saves [`harness.yaml`](init/summary/confirmation/confirmation.py), then the generation (T2.13, see
> [how it runs](#how-hscaffold-init-runs-from-start-to-finish)). T2.06 builds the summary and the confirmation. T2.09 builds the parts that make a setup resumable: the atomic writes, the state file
> `.hscaffold/setup.json`, the step run interface, the sequence that records each step, and the resume, which
> `hscaffold init` calls first. T2.07 builds the generation, [`SetupGeneration`](generation/generation.py), which plays the steps
> of the sequence and shows the done screen. T2.08 builds the replay from `--config harness.yaml`, [`SetupReplay`](init/replay/replay.py),
> which [`SetupLaunch`](init/init.py) picks instead of the wizard. T2.13 wires the wizard into the summary, the confirmation and the generation, and `--dry-run` comes with a
> later ticket of phase P2, in the
> [roadmap](../../../../docs/specs/00-vision/roadmap/README.md). The requirements interview is built by tickets T2.10
> and T2.11, and its flow is described below. T2.12 adds the check and coverage report, the resume, the review and
> confirmation, the revisit of a topic, and the carrying of the technical answers into `harness.yaml`. `Interview.dispatch`
> runs these modes, and `hscaffold interview` reaches them through `--report`, `--resume`, `--review` and `--topic`.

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
model. It is not a runnable: its public method is `init`.

The interview's record is the only state of the interview. [`InterviewRecordFile`](interview/record/record.py)
reads and writes `docs/INTERVIEW.md`, and every mode works on it: [`InterviewReport`](interview/mode/report/report.py)
prints its coverage, [`InterviewResume`](interview/mode/resume/resume.py) shows where it stopped,
[`InterviewReview`](interview/mode/review/review.py) confirms it, and [`InterviewRevisit`](interview/mode/revisit/revisit.py)
revisits one topic after a change. [`InterviewKeyCarrier`](interview/answer/config/carrier.py) carries the technical
answers into `harness.yaml`, where the wizard reads them. [`Interview.dispatch()`](interview/interview.py) starts the mode asked for.

The replay is the other way into `hscaffold init`. Given `--config harness.yaml`, [`SetupLaunch`](init/init.py)
starts [`SetupReplay`](init/replay/replay.py), which reads the file, checks it and generates the project without a question.
It is the setup of [UC-F1-08](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md),
run in CI by [FL-F1-02](../../../../docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md).

The summary is built by [`SummaryBuilder`](init/summary/summary.py), shown by [`SummaryScreen`](init/summary/screen/screen.py),
and confirmed by [`SummaryConfirmation`](init/summary/confirmation/confirmation.py). The folder sits in the `hscaffold` package of the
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
  every file before anything is written. A cancelled setup, with Ctrl+C, or a no, writes nothing and says so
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
- **The technical catalogue covers every technical topic of SimpleERP.** The check refuses a gap that has no reason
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

## ⚙️ How it works

### How `hscaffold init` runs, from start to finish

`hscaffold init` is one path through four parts. [`SetupLaunch`](init/init.py) decides which one runs, and the
flowchart below is [FL-F1-01, set up an empty project](../../../../docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md)
with the resume branch of [UC-F1-09](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md):

1. **Resume first.** [`SetupLaunch.launch()`](init/init.py) asks [`SetupInterruption`](init/resume/interruption/interruption.py)
   to resume before any question and before the replay reads its file. When no setup state is found, it returns `None`
   and the launch goes on.
2. **Replay or wizard.** With `--config`, [`SetupReplay`](init/replay/replay.py) runs and asks no question. Without it,
   [`InitFlow.init()`](init/flow.py) runs the interactive setup.
3. **Interrupted setup.** [`SetupResume`](init/resume/resume.py) (T2.09) shows the steps and their states, asks
   "Resume the setup?" in a terminal without `--config`, and runs the steps not done through the performer. The generation
   of the resumed run ends with [`SetupGeneration.finish()`](generation/generation.py): the verification of the files,
   then the done screen.
4. **The wizard.** [`SetupWizard`](wizard/wizard.py) asks the steps and keeps the answers in memory. Then
   [`WizardConfiguration`](wizard/configuration/configuration.py) builds the configuration, and [`SetupPreview`](init/summary/preview/preview.py)
   builds the summary. [`SummaryConfirmation`](init/summary/confirmation/confirmation.py) asks "Write these files?": on `e` the
   flow runs the step that was chosen and shows the summary again, on `n` nothing is written, and on `y` `harness.yaml`
   is saved and [`SetupGeneration.generate()`](generation/generation.py) writes the files, one step at a time.

```mermaid
flowchart TD
    A["hscaffold init"] --> L["SetupLaunch.launch"]
    L --> R{"SetupInterruption: a setup state?"}
    R -- "Yes, refused: harness.yaml changed or damaged" --> X1["Exit 1, name the file, nothing written"]
    R -- "Yes" --> RS{"SetupResume: resume? Asked only in a terminal without --config"}
    RS -- "No" --> X0["Exit 0, nothing changed"]
    RS -- "Yes, or with --config" --> G
    R -- "No" --> C{"--config given?"}
    C -- "Yes" --> P["SetupReplay: no question, exit 2 on a refusal"]
    C -- "No" --> W["Welcome, machine check, folder check and the steps"]
    W -- "Refused, or no terminal" --> X2["Exit 1 or 2, folder unchanged"]
    W -- "Ctrl+C" --> X3["Exit 130, nothing written"]
    W --> S["WizardConfiguration and SetupPreview: the summary"]
    S --> SC{"SummaryConfirmation: write these files?"}
    SC -- "e: edit a step" --> E["Run the chosen step"]
    E --> S
    SC -- "n" --> X0
    SC -- "Ctrl+C" --> X3
    SC -- "y" --> H["Save harness.yaml and the setup state"]
    H --> G["SetupGeneration: each step, with a progress bar"]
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

The setup is asynchronous: [`InitCommand`](../../command/setup/init.py) runs `SetupLaunch.launch()` with one
`asyncio.run`, and every class that starts a process is an [`AsyncRunnable`](../../core/runnable/asynchronous.py) built by
its factory, one per run: [`MachineProbe`](check/machine/probe/probe.py) for `git --version`,
[`RepositoryInit`](generation/repository/init.py) for `git init`, and the [`StepRun`](generation/step/run/run.py) of each
step. The questions stay synchronous. `SetupLaunch` puts back the default Ctrl+C handler, so that Ctrl+C still raises
`KeyboardInterrupt` where the setup stands, at a question as in a step, instead of only cancelling the main task as the
handler of `asyncio.run` would.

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
    wait --> probe[Probe every AI tool at once: asyncio.gather of check_available]
    answers[InterviewAnswers: kept answers of the interview]
    probe --> answers
    answers --> steps[Steps: project, languages, git host, management tool, AI tools, modules]
    steps --> mem[(WizardAnswers in memory)]
```

The summary and the confirmation are a separate flow, which starts from the answers in memory.
[`InitFlow.confirm()`](init/flow.py) calls it from `hscaffold init`, and sends the person back to the step to change.

```mermaid
flowchart TD
    mem[(WizardAnswers in memory)] --> build[SummaryBuilder: files of each group, clashes]
    build --> show[SummaryScreen: S-F1-03]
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
2. **Show the welcome screen.** [`WelcomeScreen`](wizard/welcome/screen.py) writes the header, the version and the
   introduction, then the results of the machine check.
3. **Check the machine.** [`MachineCheck.check()`](check/machine/machine.py), awaited, probes the tools the harness needs
   and tests the write access of the folder, or of its nearest existing parent. `git --version` runs in a
   [`MachineProbe`](check/machine/probe/probe.py), built by [`MachineProbeFactory`](check/machine/probe/factory/factory.py):
   a probe that cannot start or takes more than ten seconds keeps no exit code, and Git is reported as not found. A
   refused result raises its setup error before any question.
4. **Check the folder.** [`FolderCheck`](check/folder/folder.py) looks at the folder. A folder that holds a project, or a
   finished setup, is refused, and the screen names the folder.
5. **Wait for Enter, then probe the AI coding tools.** The screen writes its start line and reads one line. Then the
   wizard asks every adapter of the registry `check_available()` at once, with `asyncio.gather`, and keeps the answers
   by adapter ID in its `availability`. [`AiToolStep`](wizard/step/ai/tool.py) reads them and probes nothing itself, and
   so does the step an edit of the summary goes back to.
6. **Read the interview answers.** [`InterviewAnswers`](interview/answer/config/config.py) reads the answers already given
   in the requirements interview, if any, and checks each one. The steps keep and show a valid answer, and ask the
   others.
7. **Run the steps in order.** Each step is a [`WizardStep`](wizard/step/step.py): it writes its header, asks its
   questions or keeps the interview answer, then writes its done line.
   - [`ProjectStep`](wizard/step/project/project.py): the project name and its settings.
   - [`LanguageStep`](wizard/step/language/language.py): the language packs. For a pack with several toolchains it asks
     [`ToolchainQuestion`](wizard/step/language/question.py), which holds the first toolchain as the default.
   - [`GitHostStep`](wizard/step/host/host.py): the git host.
   - [`ManagementToolStep`](wizard/step/management/management.py): the project management tool. A typed token is
     checked by [`TokenCheck`](check/credential/token/token.py), which warns and never logs the value.
   - [`AiToolStep`](wizard/step/ai/tool.py): the AI coding tools and their scope, each shown as found, with its
     version, or not found, from the availability the wizard probed.
   - [`ModuleStep`](wizard/step/module/module.py): the modules this version builds.
8. **Keep the answers in memory.** Each step returns new answers, and the wizard holds the last ones in its
   `answers` attribute. Nothing is written yet, and `SetupWizard.init()` ends here, with the answers in memory; `InitFlow` goes on to the summary.

The summary and the confirmation, built by T2.06 and called by `InitFlow.confirm()`, run on those answers:

9. **Build the summary.** [`SummaryBuilder`](init/summary/summary.py) writes one answer line per key of `harness.yaml`,
   lists the files of each language pack ([`pack_group()`](init/summary/summary.py)) and each AI coding tool
   ([`ai_tool_group()`](init/summary/summary.py)), adds `harness.yaml` as the last group, and finds the paths that
   two or more sources claim. It works in memory and reads nothing on disk.
10. **Show the summary.** [`SummaryScreen`](init/summary/screen/screen.py) prints S-F1-03 through the terminal kit: the
    answers, one line per group of files, the skipped choices, the warnings and the clashes.
11. **Ask for the confirmation.** [`SummaryConfirmation.confirm()`](init/summary/confirmation/confirmation.py) checks the toolchains
    first. With a clash it does not ask: it returns the edit choice and the step that claimed the first clashing path.
    Otherwise it asks `y`, `n` or `e`, with `n` as the default:
    - **n** prints "Nothing was written." and returns, with no file written.
    - **e** asks which step to change ([`SummaryStep`](../../model/module/setup/summary/enums.py)) and returns it, so the wizard
      goes back to that step.
    - **y** writes `harness.yaml` through [`HarnessConfigFile`](../../core/config/file.py), with each non-default
      toolchain as `{id, toolchain}`. The write is atomic, and a credential or an unwritable folder raises before anything
      is left behind.

### The replay from harness.yaml

`hscaffold init --config harness.yaml` never reaches the wizard. [`SetupLaunch.launch()`](init/init.py) picks the
replay when a file is given, and [`SetupReplay.replay()`](init/replay/replay.py) runs the order below. Every refusal stops
the replay before any file is written.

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
    cred -- no --> names[RegistryCheck: languages and AI tools in the registry, toolchains declared?]
    names -- unknown language or AI tool --> stop3[SESetupReplayUnknownNameError: exit 2]
    names -- unknown toolchain --> stop8[SELanguageConfigUnknownToolchain: exit 2]
    names -- known --> folder[FolderCheck: project or finished setup?]
    folder -- finished --> done0[Already set up: exit 0, nothing written]
    folder -- project --> stop4[SESetupFolderHoldsProjectError: exit 1]
    folder -- free --> summary[UnattendedSummary: the summary, no question]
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
   field, and names it, without logging the value ([BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
3. **Check the names.** [`RegistryCheck`](init/replay/registry/check.py) checks each language pack and AI coding tool
   against the registry, and refuses the first unknown one with `SESetupReplayUnknownNameError`. Each toolchain is checked
   against the pack that declares it: an unknown one raises `SELanguageConfigUnknownToolchain`. The Git host and the
   project-management tool are not looked up here: their adapters come in P4.
4. **Check the folder.** [`FolderCheck`](check/folder/folder.py) refuses a folder that holds a project. A folder that holds
   a finished setup prints the path of `harness.yaml`, then the upgrade hint, with exit code 0: the replay writes nothing.
5. **Print the summary.** [`UnattendedSummary`](init/summary/unattended/summary.py) prints the files of each group
   without the question of the wizard. When two sources write one path, it raises `SESetupReplayClashError` before the
   generation starts.
6. **Generate.** [`SetupGeneration`](generation/generation.py), built in T2.07, plays the steps of the sequence, shows the
   progress and the done screen, and returns its exit code.

The replay's own refusals are [`SESetupReplayError`](init/replay/exception/setup_replay_errors.py) subclasses with
`ExitCode.USAGE`, so the command exits with code 2. The invalid or missing key of the file exits with code 2 as well, as
the model's exception. A failed generation returns its own code, and a finished setup returns 0.

### The generation of the project

Once the summary is confirmed and `harness.yaml` is saved, [`SetupGeneration.generate()`](generation/generation.py) generates
the project. [`SetupPlan`](generation/sequence/plan/plan.py) first builds the steps from `harness.yaml`, all pending and numbered in the order
that [UC-F1-07](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md) lists.

```mermaid
classDiagram
    class SetupGeneration {
        +generate() ExitCode
        +next_commands(config) List
        +key_files(config) List
    }
    class SetupPlan {
        +steps(config) List
    }
    class SetupSequence {
        +begin(steps, engine_version) SetupState
        +play(state) SetupState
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
    class StepRender {
        +skeleton(...) List
        +harness(...) List
    }
    class StepWriter {
        +write(...) List
        +unmanaged(scope_root, files) List
    }
    class ProgressTracker
    class CompletionScreen {
        +show(...) ExitCode
    }
    SetupGeneration --> SetupPlan : builds the steps
    SetupGeneration --> SetupSequence : plays them
    SetupGeneration --> CompletionScreen : done screen
    StepRunFactory <|-- PerformedStepFactory
    StepRun <|-- PerformedStep
    SetupGeneration --> PerformedStepFactory : one performer for every step
    SetupSequence --> StepRunFactory : for_step(step).create() per step
    StepRunFactory --> StepRun : builds
    PerformedStep --> StepPerformer : awaits perform
    StepPerformer --> RepositoryInit : git-init, through its factory
    StepPerformer --> StepRender : renders the files
    StepPerformer --> StepWriter : writes and records them
    StepPerformer --> ProgressTracker : one bar per step
```

```mermaid
flowchart TD
    cfg[(harness.yaml)] --> plan[SetupPlan: numbered steps]
    plan --> seq[SetupSequence: records each step]
    seq --> git[git-init: a repository, never a commit]
    git --> skel[skeleton:pack for each language pack, its selected toolchain]
    skel --> mod[module:name for each module switched on]
    mod --> harn[harness:tool:scope for each AI coding tool]
    harn --> ci[ci:host]
    ci --> ver[verify: the doctor's checks on both scopes]
    ver --> done[CompletionScreen: S-F1-05]
```

1. **Plan the steps.** [`SetupPlan.steps()`](generation/sequence/plan/plan.py) lists `git-init`, then one `skeleton:<pack>` step for each language
   pack, then one `module:<name>` step for each module `harness.yaml` switches on, then one `harness:<tool>:<scope>` step for
   each AI coding tool, then `ci:<host>`, and last `verify`. Each row names the files it will write.
2. **Record the steps.** [`SetupSequence`](generation/sequence/sequence.py) saves the state, then runs each step in order: it asks
   its [`StepRunFactory`](generation/step/run/factory/factory.py) for a factory bound to the step, `for_step(step, root)`,
   creates the step's [`StepRun`](generation/step/run/run.py) and awaits its `execute()`, then reads its `reason`. The
   generation gives it a [`PerformedStepFactory`](generation/step/run/performed/factory/factory.py), whose runs,
   [`PerformedStep`](generation/step/run/performed/performed.py), await the one `StepPerformer` of the generation. A step is recorded `running` before it starts, and `done`,
   `skipped` or `failed` only after it returns. A failure stops the setup and keeps the state for a resume.
3. **Initialise the git repository.** The `git-init` step is done by [`RepositoryInit`](generation/repository/init.py), an
   `AsyncRunnable` built by [`RepositoryInitFactory`](generation/repository/factory/factory.py): `initialize` looks for
   `.git`, and `run` starts `git init` only when there is none, then sets `reason` and `created`. It creates a repository
   in the project folder, never commits and never adds a remote.
4. **Write each language skeleton.** [`StepPerformer`](generation/step/performer/performer.py) asks [`StepRender.skeleton()`](generation/step/file/file.py)
   for the files of the toolchain that `harness.yaml` selects for the pack, with the overrides merged. The files are written
   by [`StepWriter.write()`](generation/step/file/writer/writer.py), which records them in the manifest.
5. **Skip the modules not built yet.** A `module:<name>` step is skipped with the reason `module not available yet`, and the
   generation goes on.
6. **Write each AI tool's harness.** [`StepRender.harness()`](generation/step/file/file.py) renders the templates of the adapter at its
   scope. Then [`RuleRender`](../rule/render/render.py) places the rules of the project and of its chosen language packs into
   the instruction file of each chosen tool, shortened to the tool's limit, before the overrides merge. The rules are
   written at the project scope only, never at the global one, as [BR-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
   requires. Each rendered file is listed in the manifest with its template and kind, as [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
   requires, and [`StepWriter`](generation/step/file/writer/writer.py) writes them. A file that exists and that the manifest does
   not list is refused: the step fails, names the file and leaves it unchanged.
   The upgrade renders the same bytes at the same scope, through [`ScopeRender`](../lifecycle/upgrade/render/render.py),
   which places the rules in the same way, so a second generation changes nothing.
7. **Skip the CI step.** `ci:<host>` is skipped with the reason `adapter not available yet`, until its Git-host adapter is built.
8. **Verify.** The `verify` step runs the checks of `hscaffold doctor` on both scopes, through
   [`SetupVerification`](check/verification/verification.py). It leaves out the doctor's Git host section, because the
   files hold no credential and the setup reads none. Its problems are shown on the done screen, and the command exits
   with `FAILURE` when there are some.
9. **Show the done screen.** [`CompletionScreen`](generation/completion/screen.py) prints S-F1-05: the result, the key files
   of each AI tool, the problems, the skipped steps and the commands to run next. The progress screen, S-F1-04, is drawn by
   [`ProgressTracker`](../../core/terminal/progress/progress.py): a bar per step with its title and file count, or one plain line
   at its start and one at its end with no terminal or with `NO_COLOR`.

Every write goes through [`AtomicWrite`](../../core/file/text/write.py), as every write of the setup does.

### Resuming an interrupted setup

A setup that stopped leaves its state in `.hscaffold/setup.json`, which only the [`SetupStateFile`](generation/sequence/state/state.py)
class reads, writes and removes. [`SetupSequence`](generation/sequence/sequence.py) writes that state: it records each step as
`running` before its run starts, then as `done` or `skipped` only once the run has returned, and removes the state
at the end of a complete setup ([BR-F1-05](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).
[`SetupResume`](init/resume/resume.py) runs the flow of [UC-F1-09](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md):

```mermaid
flowchart TD
    start([hscaffold init]) --> find{Setup state?}
    find -- no --> manifest{Manifest?}
    manifest -- yes --> refuse[Refuse: the setup is finished]
    manifest -- no --> none[No setup to resume]
    find -- damaged --> damaged[Refuse and name the file]
    find -- yes --> hash{harness.yaml hash unchanged?}
    hash -- no --> changed[Refuse: restore harness.yaml or remove the state]
    hash -- yes --> show[Show each step with its state]
    show --> config{--config given?}
    config -- yes --> play[Play the steps not done]
    config -- no --> ask{Terminal answers yes?}
    ask -- no --> declined[Change nothing]
    ask -- yes --> play
    play --> done([Steps done, state removed])
```

1. **Find the state.** [`SetupResume.find()`](init/resume/resume.py) reads `setup.json`. A damaged file raises
   `SESetupResumeStateDamaged`, which names the file and the way to start over.
2. **Refuse a finished setup.** With no state but a manifest of managed files, the setup is finished and the resume raises
   `SESetupResumeFinished` ([BR-F1-04](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)).
3. **Check the configuration.** [`SetupResume.check_config()`](init/resume/resume.py) hashes `harness.yaml` and compares it with
   `config-hash` ([BR-F1-02](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)).
   A missing or changed file raises `SESetupResumeConfigChanged`.
4. **Show the steps.** [`SetupResume.show()`](init/resume/resume.py) prints each step: the done ones as already done, the skipped
   ones as skipped, and the others as will run.
5. **Ask, or not.** [`SetupResume.confirm()`](init/resume/resume.py) asks `Resume the setup?` with a default of yes, but not with
   `--config`, which answers yes without a question ([BR-F1-03](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).
   Without an input, the question ends as an unattended answer and the resume goes on. A no changes nothing.
6. **Play the steps not done.** [`SetupSequence.play()`](generation/sequence/sequence.py) runs the steps that need a run, in order
   ([`SetupState.steps_to_run()`](../../model/module/setup/state/state.py)). A `running` or `failed` step is not done: its
   leftover temporary files are removed by [`AtomicWrite.remove_leftovers()`](../../core/file/text/write.py) first, and the
   step runs again. A `done` step is not run again.
7. **Record each step.** Before the step's [`StepRun`](generation/step/run/run.py) runs, the step is saved as
   `running`. When its `reason` is `None` the step is saved as `done`, and when it holds a reason it is saved as
   `skipped` with that reason. When it raises an `SEException`, the step is saved as `failed` and `SESetupSequenceStepFailed` is
   raised. Any other exception leaves the step `running`.
8. **Finish.** When every step is finished, [`SetupStateFile.remove()`](generation/sequence/state/state.py) removes the state, its
   leftover and the folder `.hscaffold` when it is then empty, so that two setups leave identical folders
   ([BR-F1-05](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).

Every file a step writes goes through [`AtomicWrite.write()`](../../core/file/text/write.py): the bytes go to a temporary
file named with the suffix `.hscaffold-tmp`, which is then renamed over the target with `os.replace`, so a target is never
half written. A write whose bytes are already on disk changes nothing. Each step of a generation is run by a
[`StepRun`](generation/step/run/run.py), an abstract `AsyncRunnable` whose `_perform()` writes every file of one step and
whose result is `reason`. [`PerformedStep`](generation/step/run/performed/performed.py) is the run of the generation: it
awaits [`StepPerformer.perform()`](generation/step/performer/performer.py), the service every step of one generation
shares, which counts the files written and keeps the steps skipped and the diagnostic.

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
| `SESetupReplayError` and its subclasses | `USAGE` (exit code 2) | The replay refuses: a file that is not the folder's `harness.yaml`, an unreadable file, a credential, an unknown name or a clash |
| `SEInvalidHarnessConfigException` | `USAGE` (exit code 2) | `harness.yaml` has an invalid or missing key: the model refuses it, not a replay error |

### The requirements interview

The interview is a skill of the AI coding tool, not a program ([D30](../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md)).
Its data is read here, and its flow is in [`interview/`](interview/), run by
[`Interview.interview()`](interview/interview.py):

1. **Refuse without a terminal.** With no terminal it logs an error and raises `SETerminalNonInteractiveError`.
2. **Read the configuration.** When `harness.yaml` exists, [`HarnessConfigFile`](../../core/config/file.py)
   loads it.
3. **Install the skill.** [`InterviewSkillInstall`](interview/skill/install.py) writes the missing
   `interview` skills of each configured AI coding tool. An existing file is never replaced.
4. **Scan the folder, read only.** [`ProposalScan`](interview/question/proposal/scan.py) reads the markers of
   [`proposal-markers.yaml`](interview/question/proposal/proposal-markers.yaml) and proposes each finding with its source.
5. **Create the record.** [`AnswerRecorder`](interview/answer/recorder.py) and
   [`InterviewRecordFile`](interview/record/record.py) write `docs/INTERVIEW.md` atomically. An existing
   record is kept as it is.
6. **Print the proposals.** Each finding is printed with its key, its value and its source, then the next step for each tool.

The data files are read by [`InterviewFile`](interview/catalog/file.py), with one reader per file: [`CatalogFile`](interview/catalog/catalog.py)
joins the functional and technical catalogues, [`FragmentFile`](interview/catalog/fragment/file.py) adds a language pack's
fragment without ever removing a question, and [`CoverageFile`](interview/catalog/coverage/coverage.py) checks the technical
coverage. [`TopicSelection`](interview/catalog/topic/selection.py) decides which topics a project is asked, from its facts, and
never changes the catalogue passed in. Its conditions are `always`, `gui`, `existing`, `module:<name>`, `language:<name>`
and `answer:<topic-id>`.

The errors of the data files are the [`SEInterviewError`](exception/interview_errors.py) family, and the errors of the
flow are listed in [`interview/exception/interview_errors.py`](interview/exception/interview_errors.py) with their exit codes.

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
  through [`InterviewReportScreen`](interview/mode/report/screen/screen.py): a row of counts per part, with
  the proposals, the open topics, the topics not applicable with their reasons, and the topics to do. It names the next
  action, and it never writes a file. Only key names of `harness.yaml` are shown, never a value.
- **The resume.** [`InterviewResume.resume()`](interview/mode/resume/resume.py) refuses without a terminal, and prints
  the coverage, the last answer and its date, and the next question or topic. A confirmed record is named and left alone.
  It carries the technical answers into `harness.yaml`, without overwriting, and it lists each key that differs. The record
  is the only state, so the resume never writes `docs/INTERVIEW.md`.
- **The review and confirmation.** [`InterviewReview.review()`](interview/mode/review/review.py) is the only path to
  confirmation (see the record's life). It refuses without a terminal, and it lists each key that differs from `harness.yaml`
  and stops, so a difference is never settled by the tool.
- **The revisit.** [`InterviewRevisit.show()`](interview/mode/revisit/revisit.py) prints one topic, its answers and the
  next step, with the closest ids when the id is unknown. [`InterviewRevisit.save()`](interview/mode/revisit/revisit.py)
  writes a revised answer: it writes `harness.yaml` first, with the changed key overwritten if the record names it, and then the
  record, so an invalid value changes neither file.

### The answers that flow into harness.yaml

[`InterviewKeyCarrier`](interview/answer/config/carrier.py) turns the answered technical topics of the record into the keys
of `harness.yaml`. Only the sections the wizard reads are carried, the six of
[`WizardAnswers.INTERVIEW_KEYS`](../../model/module/setup/wizard/answer/answers.py), with the list of `languages`. A write is whole or
nothing: every key is computed first, then `harness.yaml` is written once.

```mermaid
flowchart TD
    rec[(docs/INTERVIEW.md: answered topics)] --> vals[InterviewKeyCarrier.values: answered keys of the wizard's sections]
    vals --> held{Key held by harness.yaml?}
    held -- no --> write[Written to harness.yaml]
    held -- yes, same value --> kept[Left as it is]
    held -- yes, other value --> diff[Listed as differing, overwritten only if the revisit names it]
    write --> cfg[(harness.yaml)]
    kept --> cfg
    diff --> cfg
    cfg --> wiz[InterviewAnswers: kept answers, checked and shown by the wizard]
    wiz --> steps[WizardStep: the answer is not asked again, BR-F11-07]
```

1. **Compute the keys.** [`InterviewKeyCarrier.values()`](interview/answer/config/carrier.py) keeps the answered topics
   whose key is one the wizard reads, and gives each its value.
2. **Compare with the file.** [`InterviewKeyCarrier.differences()`](interview/answer/config/carrier.py) lists the keys that
   `harness.yaml` already holds with another value. Such a key is never written by a resume, and a review refuses to confirm
   while one differs.
3. **Carry the keys.** [`InterviewKeyCarrier.carry()`](interview/answer/config/carrier.py) writes the keys the file lacks,
   and only the named keys that differ. Its logs name keys and counts, never a value.
4. **Keep them in the wizard.** The wizard reads the answers as [`InterviewAnswers`](interview/answer/config/config.py), which
   keeps a valid one and shows it, so the step does not ask it again.

### Assumptions the specifications leave open

- **Keys are carried only for the sections the wizard reads.** BR-F11-07 names the wizard's steps, so the other keys stay out of
  `harness.yaml`.
- **Differences are listed, not settled.** UC-F11-04 step 6b asks, for each differing key, which value stands. This version
  lists the keys and leaves the file alone, so the person settles them by changing `harness.yaml` or by a revisit.
- **A resume writes no record.** The Proposed header line of UC-F11-04 (the date of the resume, and a "Paused on" line) is not
  built, so the resume changes only `harness.yaml`, and only the missing keys.

## 🕸️ Code graph

![graphify graph of setup](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. The [graph report](.graphify/GRAPH_REPORT.md) lists its
communities and its most connected nodes. Its most connected nodes are `PackSet`, `InterviewRecordFile`, `StepPerformer`,
`InitFlow` and `SetupStateFile`: `PackSet` holds the language packs a configuration lists, with their toolchains and
folders, `InterviewRecordFile` reads and writes the record that every interview mode works on, `StepPerformer` is the
service the run of each step awaits, `InitFlow` runs the interactive `hscaffold init`, and `SetupStateFile` holds the
state the sequence records.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/setup
```

## 📁 Structure

```text
setup/
├── README.md                 # This page
├── __init__.py
├── check/                    # The checks of the setup: folder, machine, typed credential and generated files
│   ├── credential/token/     # TokenCheck: spots a typed credential
│   ├── folder/               # FolderCheck: the folder of the setup
│   ├── machine/              # MachineCheck: the tools and the write access
│   │   └── probe/            # MachineProbe: the AsyncRunnable of git --version, and its factory
│   └── verification/         # SetupVerification: runs the doctor's checks on the generated files
├── exception/                # SESetupError family, and the interview data errors
├── generation/               # SetupGeneration: generates the project once the summary is confirmed
│   ├── completion/           # CompletionScreen: the done screen of the generation (S-F1-05)
│   ├── repository/           # RepositoryInit: the AsyncRunnable that runs git init, never a commit
│   │   └── factory/          # RepositoryInitFactory: builds one git init per project folder
│   ├── sequence/             # SetupSequence: runs the steps in order and records each one
│   │   ├── plan/             # SetupPlan: the numbered steps of the generation, from harness.yaml
│   │   └── state/            # SetupStateFile: reads, writes and removes .hscaffold/setup.json
│   └── step/
│       ├── file/             # StepRender: renders the templates of a step, overrides merged
│       │   └── writer/       # StepWriter: writes the files of a step and records them in the manifest
│       ├── performer/        # StepPerformer: performs each step by its kind, with a progress bar
│       └── run/              # StepRun: the AsyncRunnable of one step, the result in reason
│           ├── factory/      # StepRunFactory: for_step binds a factory to a step, create builds its run
│           └── performed/    # PerformedStep: the run that awaits the StepPerformer
│               └── factory/  # PerformedStepFactory: binds the performer of the generation to each step
├── init/                     # InitFlow: the whole interactive hscaffold init, from the wizard to the done screen
│   │                         # SetupLaunch: resumes first, then runs InitFlow or the replay
│   ├── replay/               # SetupReplay: replays harness.yaml without a question (UC-F1-08)
│   ├── resume/               # SetupResume: finds, refuses, shows, asks and plays an interrupted setup
│   │   └── interruption/     # SetupInterruption: resumes an interrupted setup, ending with the done screen
│   └── summary/              # SummaryBuilder: the files of the summary, and SummaryScreen (S-F1-03)
│       ├── confirmation/     # SummaryConfirmation: asks y, n or e, and writes harness.yaml on yes
│       └── preview/          # SetupPreview: builds the summary of the answers
├── interview/                # The requirements interview: flow, record, check, resume, review, revisit and keys
│   ├── answer/               # InterviewAnswers and AnswerRecorder: the answers and their record
│   │   └── config/           # InterviewKeyCarrier: the harness key an answer sets
│   ├── catalog/              # CatalogFile, and the functional and technical catalogues
│   │   ├── file.py           # InterviewFile: reads one YAML file of the interview into its model
│   │   ├── coverage/         # CoverageFile, and the technical coverage of SimpleERP
│   │   ├── fragment/         # FragmentFile: a language pack's interview fragment
│   │   └── topic/            # TopicSelection: the topics a project is asked
│   ├── exception/            # The interview data errors
│   ├── mode/                 # The modes that Interview.dispatch runs
│   │   ├── report/           # InterviewReport and its screen
│   │   ├── resume/           # InterviewResume
│   │   ├── review/           # InterviewReview
│   │   └── revisit/          # InterviewRevisit
│   ├── question/             # QuestionScreen: the question on the screen
│   │   ├── proposal/         # ProposalScan: proposes each finding of the folder, with its source
│   │   └── source/           # QuestionSource: where the questions come from
│   ├── record/               # InterviewRecordFile: reads and writes docs/INTERVIEW.md
│   └── skill/                # InterviewSkillInstall: installs the interview skill of each AI tool
└── wizard/                   # SetupWizard: the flow of hscaffold init
    ├── configuration/        # WizardConfiguration: builds harness.yaml's configuration from the wizard answers
    ├── step/                 # WizardStep: the base of the steps
    │   ├── ai/               # AiToolStep: the AI coding tools and their scope
    │   ├── host/             # GitHostStep: the git host
    │   ├── language/         # LanguageStep: the language packs
    │   │                     # ToolchainQuestion: the toolchain of a pack
    │   ├── management/       # ManagementToolStep: the project management tool
    │   ├── module/           # ModuleStep: the modules this version builds
    │   └── project/          # ProjectStep: the project name and settings
    └── welcome/              # WelcomeScreen: the first screen of hscaffold init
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
and calls `SetupLaunch`, so it holds no logic.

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
