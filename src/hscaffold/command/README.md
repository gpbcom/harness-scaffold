<p align="center">
  <h1 align="center">🧰 <code>command/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Typer" src="https://img.shields.io/badge/cli-Typer-009688">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The command line of <code>hscaffold</code></b> is a <b>Typer</b> application built by one class per command. Each
  class holds <b>no logic</b>: it parses the arguments and calls a module, so that the output and the exit codes stay
  the contract of the command line.
</p>

> [!NOTE]
> **Status:** the root command, `hscaffold --version` and `hscaffold --help`, is built by T0.05. The lifecycle
> sub-commands `upgrade`, `uninstall` and `doctor` are registered by `HscaffoldCommand.application()`, and their
> modules are in [`module/lifecycle/`](../module/lifecycle/README.md). The sub-command `interview`, built by
> T2.11, starts the requirements interview of [`module/setup/`](../module/setup/README.md). The sub-command `init`,
> built by T2.05, starts the setup wizard of the same module, and its `--config` option, built by T2.08, replays a
> saved `harness.yaml` with no question. The sub-group `rule`, built by T3.01, writes and checks the rules of a
> project: `rule new`, `rule enforce` and `rule check`, in [`rule/`](rule/rule.py). The sub-group `spec`, built by T3.05,
> creates the specifications folder from its templates with `spec init`, a page with its next free ID with `spec new`, and
> checks the specifications with `spec check`, built by T3.07, in [`spec/`](spec/spec.py). The sub-group
> `credentials`, built by T4.01, stores, shows and removes the tokens of the tools in the keyring of the system, in
> [`credential/`](credential/credentials.py). Its command name and its actions are Proposed, and may change before
> the roadmap settles them. The sub-command `hook`, built by T3.03, runs one hook of the catalogue for an AI coding
> tool, with the tool's event on the standard input, in [`hook/`](hook/hook.py). The sub-group `ticket`, built by
> T5.06, opens a ticket of the roadmap with `ticket open`, writes its plan with `ticket plan` and checks its approval
> with `ticket run`, in [`ticket/`](ticket/ticket.py). The run of the approved plan comes with T5.07. The sub-commands
> `adopt`, `board`, `release` and `qa` come in later phases of the roadmap, with the rest of
> [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).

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

This folder holds the command classes of `hscaffold`, the one command line of Harness-Scaffold. A person or a CI job
runs it from a terminal; the engine's modules do the work behind it. The folder sits in the `hscaffold` package of the
[repository layout](../../../docs/specs/03-technical/repository-layout.md), and the package is described in its
[README](../README.md).

It imports the terminal kit's [`VersionFlag`](../terminal/version_flag.py), [`ErrorReport`](../terminal/error_report.py),
[`LogSetup`](../terminal/log_setup.py), [`SecretMask`](../terminal/secret_mask.py) and
[`PackageVersion`](../terminal/package_version.py), and the lifecycle modules of [`module/lifecycle/`](../module/lifecycle/README.md)
that the three lifecycle commands call. Nothing imports it except the console script declared in
[`pyproject.toml`](../../../pyproject.toml).

| Delivers | Specification |
| --- | --- |
| One installable package with one console script, and one command class per command | [REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md) |
| The command line: stdout and exit codes are the contract | [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) |
| Logs on stderr, a stable stdout for scripts | [REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) |
| Errors that say what to do, with their exit code | [REQ-T09-06](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) |
| Non-interactive mode asks nothing, and exits with code `1` when it needs an answer | [REQ-T09-02](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) |
| Every command can run again and does nothing twice | [REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |
| Upgrade the managed files, after a preview of their changes | [UC-F3-01](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) |
| Write a rule with its page and its index entry | [UC-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md) |
| Name the enforcers of a rule, and report it | [UC-F7-02](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [BR-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md) |
| Check that every rule has its page, its index entry and an enforcer | [S-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), [UC-F7-05](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md) |
| Diagnose an installation, drift included | [UC-F3-05](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) |
| Uninstall the harness from one scope | [UC-F3-06](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) |
| Set up a new project, from the welcome screen to the generated project | [UC-F1-01](../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) |
| Replay a saved setup with `--config harness.yaml`, asking no question | [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F1-08](../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [BR-F1-03](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md) |
| Non-interactive mode asks nothing, and a folder that holds a project is refused | [REQ-T09-02](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [BR-F1-04](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md) |
| Create a specification page with its next free ID, or none at all when a step fails | [UC-F4-02](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [BR-F4-01](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md) |
| Create the specifications folder from its templates, and refuse a folder that holds foreign files | [UC-F4-01](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md) |
| Check the specifications: sections, IDs, links, navigation and flowcharts, with the line of each breach, and the exit code | [UC-F4-03](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [S-F4-01](../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) |
| Run one hook of the catalogue for an AI coding tool, or list the hooks | [REQ-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [I-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [UC-F7-04](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) |
| Open a ticket of the roadmap, write its plan as a task graph, and check its approval | [UC-F5-01](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) |
| Start the requirements interview from the command line | [UC-F11-01](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) |
| Resume, review or revisit an interview, and report its coverage | [UC-F11-04](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md), [UC-F11-05](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F11-06](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md), [S-F11-02](../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md) |

## 💼 Business logic

- **One command, one entry point.** A company installs one package and gets one `hscaffold` command, so the harness is
  the same on every machine and in CI ([REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)).
- **A command class holds no logic.** The rules live in the modules. A command only reads its arguments and calls a
  module, so the same rule gives the same answer whether a person or an agent runs it
  ([REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)).
- **An upgrade shows its changes before it writes.** `upgrade` prints the changes of every managed file first, and
  writes only after the person agrees, unless `--yes` is given or `--dry-run` writes nothing at all
  ([BR-F3-07](../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md),
  [UC-F3-01](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)).
- **Scripts can rely on the output.** Standard output and the exit codes are the contract, so a CI step or a hook can
  parse them ([I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
  Standard output is the same at every log level: `HSCAFFOLD_LOG_LEVEL` only changes what goes to stderr
  ([REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
- **Errors say what to do.** A failed run prints its message on stderr, with the exit code `1` for a failed run or
  check and `2` for a usage or configuration error, and no secret is printed
  ([REQ-T09-06](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
- **A new project is refused where a project already is.** `init` writes nothing in a folder that holds a project, and
  it asks no question when a terminal is missing: it exits with code `2` instead
  ([BR-F1-04](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md),
  [REQ-T09-02](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).
- **Running a command twice changes nothing the second time.** Every command has a second-run test in
  [`tests/command/`](../../../tests/command/test_second_run.py)
  ([REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **One hook catalogue, the same on every system.** A hook runs through the `hscaffold` binary, never a shell script,
  so an edit is formatted and checked the same way in PowerShell, `cmd`, `bash` and `zsh`
  ([REQ-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md),
  [NFR-PLAT-01](../../../docs/specs/05-non-functional/platforms.md)).
- **Typer for the command line** ([D2](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md)), and
  the name `hscaffold` ([D16](../../../docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    shell[Terminal] --> script[hscaffold console script]
    script --> main[HscaffoldCommand.main]
    main --> mask[SecretMask]
    main --> logs[LogSetup.configure, stderr]
    main --> guard[ErrorReport.guard]
    guard --> app[HscaffoldCommand.application]
    app --> root[Root callback, --version]
    app --> rule[RuleCommand.new, enforce, check]
    rule --> rulenew[RuleCreation.create]
    rule --> ruleenforce[RuleEnforcement.enforce]
    rule --> rulecheck[RuleCheckFlow.check]
    app --> spec[SpecCommand.add_to, spec group]
    spec --> specinit[SpecInitCommand.init]
    specinit --> specfolder[SpecFolder.init in module/spec/folder]
    spec --> speccheck[SpecCheckCommand.check]
    speccheck --> specchk[SpecCheck.check in module/spec/check]
    app --> credentials[CredentialsCommand.register, credentials group]
    credentials --> credset[CredentialsCommand.set_credential]
    credentials --> credshow[CredentialsCommand.show_credential]
    credentials --> credremove[CredentialsCommand.remove_credential]
    credset --> credstore[CredentialStore in src/hscaffold/credential]
    credshow --> credstore
    credremove --> credstore
    app --> ticket[TicketCommand.register, ticket group]
    ticket --> ticketopen[TicketCommand.open_ticket]
    ticketopen --> opening[TicketOpening.open_ticket in module/ticket/opening]
    ticket --> ticketplan[TicketCommand.plan_ticket]
    ticketplan --> planning[TicketPlanning.plan in module/ticket/plan]
    ticket --> ticketrun[TicketCommand.run_ticket]
    ticketrun --> gate[PlanApprovalGate.answer in module/ticket/plan/approval]
    app --> hook[HookCommand.hook]
    hook --> hookflow[HookFlow.answer in module/rule/hook/flow]
    hookflow --> hookdecision[Allow, refuse or report]
    hookdecision -->|exit 0 or 2| exit
    app --> upgrade[UpgradeCommand.upgrade]
    app --> uninstall[UninstallCommand.uninstall]
    app --> doctor[DoctorCommand.doctor]
    app --> initcmd[InitCommand.init]
    initcmd --> launch[SetupLaunch.launch in module/setup/flow/launch]
    launch -->|no --config| wizard[SetupWizard.init in module/setup/wizard]
    launch -->|--config FILE| replay[SetupReplay.replay in module/setup/flow/replay]
    app --> interview[InterviewCommand.interview]
    interview --> dispatch[Interview.dispatch]
    dispatch --> interviewmod[module/setup/interview]
    dispatch --> report[InterviewReport.report, no terminal]
    dispatch --> conflict[SEInterviewOptionsConflict, exit 2]
    upgrade --> upgrademod[module/lifecycle/upgrade]
    uninstall --> uninstallmod[module/lifecycle/uninstall]
    doctor --> doctormod[module/lifecycle/doctor]
    guard -->|SE exception| report[stderr message, exit 1 or 2]
    main --> exit[sys.exit with the code]
```

1. **The console script.** `pyproject.toml` declares `hscaffold` as
   `hscaffold.command.hscaffold:HscaffoldCommand.main`, a static method, because nothing sits at module level
   and no method is a class method ([D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md), [`pyproject.toml`](../../../pyproject.toml)).
2. **The static method.** `HscaffoldCommand.main` builds one `HscaffoldCommand` and one `SecretMask`, configures logging
   with `LogSetup`, which sends logs to stderr at `HSCAFFOLD_LOG_LEVEL` (`WARNING` by default), then runs the Typer
   application through `ErrorReport.guard` and exits with its code, in [`hscaffold.py`](hscaffold.py).
   The class holds no logic of its own: it only calls these modules.
3. **The application.** `HscaffoldCommand.application()` builds the Typer application and registers its root callback,
   `_root`, and three sub-commands, in [`hscaffold.py`](hscaffold.py). Each one adds itself with
   `LifecycleCommand.register(app)`, under its `NAME` and its `HELP`:
   - `UpgradeCommand`, as `upgrade`;
   - `UninstallCommand`, as `uninstall`;
   - `DoctorCommand`, as `doctor`;
   - `InitCommand`, as `init`, in [`init/`](init/init.py), a sub-folder of its own because this folder reached its five files;
   - `InterviewCommand`, as `interview`.

   With no argument, Typer prints the help, in plain text when `ModeProbe.help_markup()` finds plain mode (no terminal,
   `NO_COLOR`, `TERM=dumb`).
4. **The guard.** `ErrorReport.guard` runs the application and returns `0` when it returns. An `SE` exception is
   written to stderr by `ErrorReport.write`, which returns its exit code: `1` for a failed run or check, `2` for a
   usage or configuration error ([`error_report.py`](../terminal/error_report.py)).
5. **The root callback.** `_root` declares the `--version` option, eager so that it is handled first, and hands its
   value to `VersionFlag.show`, in [`hscaffold.py`](hscaffold.py). `VersionFlag.show` writes
   `hscaffold <version>` to standard output and ends the command, in [`version_flag.py`](../terminal/version_flag.py).
6. **The version.** `PackageVersion.read` returns the version of the installed `harness-scaffold` distribution from
   its metadata, in [`package_version.py`](../terminal/package_version.py). It is no command, so it sits in the
   terminal kit beside `VersionFlag`.
7. **The lifecycle commands.** The three command classes subclass `LifecycleCommand`, in
   [`lifecycle.py`](lifecycle.py). Each one has one public method, which takes its Typer options and is given to Typer
   by `callback()`. It calls its module with the `ScopeRoots` of the project folder and the home folder (`_roots()`),
   then `_leave()` logs the code the module returns at `INFO` and ends the command with `ctx.exit` and that code
   ([`upgrade.py`](upgrade.py), [`uninstall.py`](uninstall.py), [`doctor.py`](doctor.py)).
   - **`upgrade`** takes `--scope`, `--dry-run` and `--yes`, and calls `Upgrade` in
     [`module/lifecycle/upgrade/`](../module/lifecycle/upgrade/upgrade.py). Without `--scope` it upgrades the scopes that `harness.yaml` lists.
   - **`uninstall`** takes `--scope`, `--dry-run`, `--yes` and `--purge-overrides`, and calls `Uninstall` in
     [`module/lifecycle/uninstall/`](../module/lifecycle/uninstall/uninstall.py). The scope is required by the
     module, so the command passes it on as given.
   - **`doctor`** takes `--scope` and `--drift-only`, and calls `Doctor` in
     [`module/lifecycle/doctor/`](../module/lifecycle/doctor/doctor.py). Without `--scope` it diagnoses both scopes (each one that has a manifest).
     `Doctor.doctor()` is a coroutine, as it reads the version of each AI coding tool through an `AsyncRunnable`, so
     the command runs it once with `asyncio.run`.
8. **The exit codes.** Each lifecycle command exits with the code of its module, which is the same contract for the three:
   - `0`: the command is done, or the installation is healthy;
   - `1`: a file was skipped, or a problem was found;
   - `2`: a usage or configuration error.

   A non-interactive run that needs an answer exits with `1` (UC-F3-01 A4, UC-F3-06 A4), and follows [REQ-T09-02](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md).
13. **The spec group.** [`SpecCommand`](spec/spec.py) is not a `LifecycleCommand`: it holds no logic, and its method
   `add_to` builds a Typer group named `spec` with its help, registers `SpecInitCommand` and `SpecNewCommand` in it, and
   adds the group to the application ([`spec.py`](spec/spec.py)). Its sub-command `new`, [`SpecNewCommand`](spec/new.py),
   takes the argument `<kind>` and the options `--owner`, `--title`, `--batch` and `--folder`. Its method `new` calls
   `SpecPageCreation` in [`module/spec/page/`](../module/spec/page/creation.py) and prints each created page as
   `<ID> <path>`, and `_leave()` ends the command with the code it returns. Its sub-command `init`, [`SpecInitCommand`](spec/init.py),
   which takes the option `--folder PATH` (`docs/specs` when omitted) and the option `--yes`, which writes without asking.
   Its method `init` calls `SpecFolder` in [`module/spec/folder/`](../module/spec/folder/folder.py) with the
   project roots, the version, the folder and the `--yes` flag, then `_leave()` ends the command with the code it returns.
   The command holds no logic: `SpecFolder` decides what is written, and the templates and the refusals are in the module
   ([UC-F4-01](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).
   Its exit codes are:
   - `0`: the folder is created, or there is nothing to do;
   - `1`: a module that is off, a foreign file, a template error, a drifted file left unwritten, or a failed write;
   - `2`: a missing or invalid `harness.yaml`, an invalid folder, or a usage error.
14. **The check command.** [`SpecCheckCommand`](spec/check.py) is registered by `SpecCommand.add_to` beside `init` and
   `new`, and takes the option `--folder` (`docs/specs` when omitted). Its method `check` calls `SpecCheck` in
   [`module/spec/check/`](../module/spec/check/check.py) with the project roots and the folder, then `_leave()` ends the
   command with the code it returns. It prints nothing for a clean folder, and one line per breach otherwise, as the module
   reports them ([UC-F4-03](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md),
   [S-F4-01](../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)). Its exit
   codes are:
   - `0`: no breach;
   - `1`: one breach or more, or a module that is off;
   - `2`: no usable `harness.yaml`, a folder that is missing or invalid, or an unreadable page.
9. **The init command.** [`InitCommand`](init/init.py) subclasses `LifecycleCommand`, takes one optional argument,
   `FOLDER` (the current folder when omitted), and the option `--config FILE`. Its method `init` builds `SetupLaunch` in
   [`module/setup/flow/launch/`](../module/setup/flow/launch/launch.py) with the folder, the file and the version, and
   runs its coroutine `launch()` once with `asyncio.run`, then `_leave()` ends the command with the code the launch
   returns. `SetupLaunch.launch()` runs in this order:
   - first, [`SetupInterruption`](../module/setup/flow/interruption/interruption.py) resumes a setup that an earlier run left
     in `.hscaffold/setup.json`, before any question. A refused resume (a missing or changed `harness.yaml`) exits `1`,
     a resume the person declines changes nothing and exits `0`, and a resumed setup ends with the done screen;
   - then, without `--config`, [`InitFlow`](../module/setup/flow/init/flow.py) runs the interactive setup. The
     wizard ([`SetupWizard`](../module/setup/wizard/wizard.py)) asks the steps and keeps the answers in memory. The
     summary is built from them by [`WizardConfiguration`](../module/setup/wizard/configuration/configuration.py) and
     [`SetupPreview`](../module/setup/summary/preview/preview.py), and [`SummaryConfirmation`](../module/setup/summary/confirmation/confirmation.py)
     asks for the confirmation. Each edit runs the chosen step and shows the summary again, until the person answers yes
     or no. On yes, `harness.yaml` is saved and [`SetupGeneration`](../module/setup/generation/generation.py) generates
     the files, one step at a time, then shows the done screen. Nothing is written before the summary is confirmed
     ([BR-F1-01](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md));
   - or, with `--config`, [`SetupReplay`](../module/setup/flow/replay/replay.py) runs, which asks no question
     ([BR-F1-03](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)),
     with or without a terminal.

   The command holds no logic: the terminal check, the folder check, the steps and the Ctrl+C handling are all in the
   modules. Its exit codes are:
   - `0`: the setup is done, a resume the person declined, a healthy replay, a folder already set up from the file, or
     a person who answers no at the summary (nothing is written);
   - `1`: a folder that holds a project, a refused resume, a failed step, or a generation with problems (the files are kept);
   - `2`: a refused file (missing, not YAML, an unknown key or an invalid value), or, for the wizard, no terminal to ask on
     or an invalid interview answer;
   - `130`: the person pressed Ctrl+C. Before the summary is confirmed nothing was written; during the generation the
     finished steps are kept, and the next run resumes them.
10. **The interview.** [`InterviewCommand`](interview/interview.py) subclasses `LifecycleCommand` and takes five
   options: `--tool`, which names one AI coding tool of `harness.yaml` (every configured one when it is omitted), and
   four modes, `--report`, `--resume`, `--review` and `--topic <id>`. Its method `interview` builds `Interview` in
   [`module/setup/interview/`](../module/setup/interview/interview.py) with the `ScopeRoots` of the project, the
   version and the tool, calls its `dispatch` with the four mode values, then `_leave()` ends the command with the code
   it returns. The command holds no logic: `dispatch` picks the mode, and each mode is a module of its own
   ([`interview.py`](../module/setup/interview/interview.py)):
   - **no mode** starts the interview (UC-F11-01), and needs a terminal;
   - **`--report`** prints the coverage report of [S-F11-02](../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)
     and needs no terminal: it changes nothing, and exits `0` when the record is confirmed or can be confirmed, `1`
     when it cannot be confirmed yet;
   - **`--resume`** resumes an interrupted interview ([UC-F11-04](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)), and needs a terminal;
   - **`--review`** reviews and confirms the record ([UC-F11-05](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)), and needs a terminal;
   - **`--topic <id>`** revisits one topic after a change ([UC-F11-06](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)), and needs a terminal.

   The options cannot be combined: two or more at once raise `SEInterviewOptionsConflict` before anything is read or
   written, and exit with `2`. Without a terminal, a mode that needs one raises `SETerminalNonInteractiveError`, which
   `ErrorReport` turns into its usage exit code, `2`.
11. **The rule group.** [`RuleCommand`](rule/rule.py) subclasses `LifecycleCommand` and registers a Typer group named
   `rule`, with three sub-commands, each given one method of the class:
   - `new TITLE`, with `--statement`, `--why`, `--check` and `--non-interactive`, calls `RuleCreation` of
     [`module/rule/index/`](../module/rule/index/creation.py) (UC-F7-01);
   - `enforce ID`, with `--kind`, `--path`, `--what` and `--remove`, calls `RuleEnforcement` of
     [`module/rule/registry/`](../module/rule/registry/enforcement.py) (UC-F7-02);
   - `check`, with `--only ID`, calls `RuleCheckFlow` of [`module/rule/check/`](../module/rule/check/flow.py),
     which prints the report of [S-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).
     `RuleCheckFlow.check` is a coroutine, as it proves each rule on its examples through the async enforcer runs, so the
     command runs it once with `asyncio.run`, as `doctor` and `init` do.

   Each method passes the project root (`_roots().project`) to its module and ends with `_leave()`, which logs the
   returned code at `INFO` and exits with it. The exit codes are `0` for a rule written, an enforcer named or a passing
   check, `1` for a failing check, and `2` for a usage or configuration error, such as a missing `--statement` with
   `--non-interactive` or the rules module switched off. The group holds no logic: the verdicts of
   [BR-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
   live in `RuleCheck`, and the gap check of UC-F7-05 is not a sub-command yet.
12. **The toolset.** `UpgradeCommand` and `DoctorCommand` take a `Toolset` in their constructor, so that a test can pass
   its own, and the module builds the default one when none is given. `HscaffoldCommand` takes the version reader, a
   probe and a logger, and `UninstallCommand` takes no toolset.
14. **The credentials group.** [`CredentialsCommand`](credential/credentials.py) holds no logic. Its `register` method
   builds a Typer group named `credentials`, with three sub-commands, and adds it to the application that
   `HscaffoldCommand.application()` builds. Each sub-command calls one method of `CredentialStore`, in
   [`credential/`](../credential/store.py), which reads the environment first and then the keyring, and never logs a
   token ([REQ-T08-01](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md),
   [REQ-T08-02](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
   - `set NAME` asks for the token with a hidden Typer prompt, so that it is never an option or an argument and is never
     echoed;
   - `show NAME` prints the token masked, with its source and the name of its variable;
   - `remove NAME` removes the token from the keyring, and does nothing on a second run
     ([REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

   The names are `github`, `gitlab`, `bitbucket` and `jira`. The exit codes are `0` on success, `1` for a missing
   credential or an unusable keyring, and `2` for an unknown name or an empty token. The class follows
   [REQ-T01-06](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md),
   and its sub-folder `credential/` exists because `command/` already holds five Python files.
15. **The ticket group.** [`TicketCommand`](ticket/ticket.py) subclasses `LifecycleCommand` and holds no logic. Its
   `register` method builds a Typer group named `ticket`, with three sub-commands, and adds it to the application that
   `HscaffoldCommand.application()` builds. Each sub-command calls one module, and `_leave()` ends the command with the
   code the module returns:
   - `open ID` calls `TicketOpening` in [`module/ticket/opening/`](../module/ticket/opening/opening.py), which writes the
     `TICKET.md` of a ticket of the roadmap (UC-F5-01). Its coroutine `open_ticket` runs once with `asyncio.run`;
   - `plan ID` calls `TicketPlanning` in [`module/ticket/plan/`](../module/ticket/plan/planning.py), which writes the
     `PLAN.md` of the ticket as a task graph, awaiting approval (UC-F5-02). Its coroutine `plan` runs once with
     `asyncio.run`;
   - `run ID` calls `PlanApprovalGate` in [`module/ticket/plan/approval/`](../module/ticket/plan/approval/gate.py), which
     answers whether the plan of the ticket is approved (UC-F5-03). Its method `answer` is synchronous, and the run of the
     approved plan comes with T5.07.

   The exit codes are:
   - `0`: the file is written, or it is already there (`open` and `plan`);
   - `1`: a failed check, or a plan that cannot run. `ticket run` always exits `1` until T5.07: its gate answers
     whether the plan is approved, but nothing is built yet, so an approved plan also returns `1`;
   - `2`: an unknown ticket or an invalid input.

## 🕸️ Code graph

![graphify graph of commands](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `LifecycleCommand` (19 edges), the base of
the lifecycle commands, `HscaffoldCommand` (16), which registers the application, `RuleCommand` (10), the rule group,
`TicketCommand` (10), the ticket group, and `CredentialsCommand` (8), with `SpecCheckCommand` (7) beside `SpecNewCommand` (7);
the [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command
```

## 📁 Structure

```text
src/hscaffold/command/
├── README.md                   # This page
├── __init__.py                 # Makes the folder a package
├── hscaffold.py                # HscaffoldCommand: the Typer application, its root callback, its sub-commands and the console-script entry
├── lifecycle.py                # LifecycleCommand: the base of the three sub-commands, their roots, exit and registration
├── upgrade.py                  # UpgradeCommand: the upgrade sub-command, with --scope, --dry-run and --yes
├── uninstall.py                # UninstallCommand: the uninstall sub-command, with --scope, --dry-run, --yes and --purge-overrides
├── doctor.py                   # DoctorCommand: the doctor sub-command, with --scope and --drift-only
├── init/                       # The init sub-command, in its own folder
│   ├── __init__.py             # Makes the folder a package
│   └── init.py                 # InitCommand: the init sub-command, with the optional FOLDER argument
├── interview/                  # The interview sub-command, in its own folder
│   ├── __init__.py             # Makes the folder a package
│   └── interview.py            # InterviewCommand: the interview sub-command, with --tool, --report, --resume, --review and --topic
├── spec/                       # The spec group, in its own folder
│   ├── __init__.py             # Makes the folder a package
│   ├── spec.py                 # SpecCommand: the spec group, which registers its sub-commands on the application
│   ├── check.py                # SpecCheckCommand: the spec check sub-command, with --folder, calling SpecCheck
│   ├── init.py                 # SpecInitCommand: the spec init sub-command, with --folder and --yes
│   └── new.py                  # SpecNewCommand: the spec new sub-command, with <kind>, --owner, --title, --batch and --folder
├── credential/                 # The credentials group, in its own folder, as commands/ holds five files
│   ├── __init__.py             # Makes the folder a package
│   └── credentials.py          # CredentialsCommand: the credentials group, with set, show and remove, and a hidden token prompt
├── hook/                       # The hook sub-command, in its own folder
│   ├── __init__.py             # Makes the folder a package
│   └── hook.py                 # HookCommand: the hook sub-command, with NAME, --list, --tool and --mode, calling HookFlow
├── ticket/                     # The ticket group, in its own folder
│   ├── __init__.py             # Makes the folder a package
│   └── ticket.py               # TicketCommand: the ticket group, with open, plan and run, calling the ticket modules
└── .graphify/                  # The code graph of this folder, drawn by readmes.py
```

## 🚀 Usage

After `uv sync`, from the repository root:

```bash
uv run hscaffold --version
uv run hscaffold --help
uv run hscaffold upgrade --scope project --dry-run
uv run hscaffold uninstall --scope global --yes --purge-overrides
uv run hscaffold doctor --drift-only
uv run hscaffold init ./my-project
uv run hscaffold init --config harness.yaml
uv run hscaffold interview --tool claude-code
uv run hscaffold interview --report
uv run hscaffold interview --resume
uv run hscaffold interview --review
uv run hscaffold interview --topic FT-09
uv run hscaffold spec init
uv run hscaffold spec init --folder docs/specs --yes
uv run hscaffold spec new br --owner F4 --title "Retry a failed write"
uv run hscaffold spec new --batch pages.json
uv run hscaffold spec check
uv run hscaffold spec check --folder docs/specs
uv run hscaffold credentials set github
uv run hscaffold credentials show github
uv run hscaffold credentials remove github
uv run hscaffold ticket open T5.06
uv run hscaffold ticket plan T5.06
uv run hscaffold ticket run T5.06
HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version
uv run hscaffold hook --list
uv run hscaffold hook format-edited --tool claude --mode local
uv run hscaffold hook check-touched --tool claude --mode ci
```

`hook <name>` runs one hook of the catalogue. The name is `format-edited` or `check-touched`, and an unknown name is refused.
The AI coding tool sends its event on the standard input, and the hook reads it there, so the command needs no file
argument. `--tool` names the tool that sends the event (`claude` by default), and `--mode` is `local` (the default) or
`ci`. `--list` prints each hook with its module and exits. The exit codes are `0` to allow the action, and `2` to send
failures back to the agent, which the tool shows, or for an unknown hook. A message is written on the standard error.
The command holds no logic: `HookCommand` reads its options and calls `HookFlow.answer` of
[`module/rule/hook/flow.py`](../module/rule/hook/flow.py), which runs the hook, and the exit code is the one of that flow
([I-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)).
Because the hook is the `hscaffold` binary and no shell script, it runs the same on Windows, macOS and Linux
([NFR-PLAT-01](../../../docs/specs/05-non-functional/platforms.md)).

`spec init` creates the specifications folder, `docs/specs` when `--folder` is omitted, and asks before it writes unless
`--yes` is given or no terminal is attached. Its exit codes are `0` when the folder is created or nothing is to do, `1` for a failed or refused
write, and `2` for a missing or invalid `harness.yaml`, an invalid folder or a usage error.

`spec new <kind> --owner <owner> --title "<title>" [--batch <file.json>] [--folder <path>]` creates one page of the kind
`<kind>` (`uc`, `fl`, `br`, `e`, `s`, `req`, `i`, `d` or `q`) under its owner, `F<n>` or `T<nn>`, with the next free ID of
that kind and owner. `--owner` is omitted for `d` and `q`. `--batch` names a JSON file of one object per page (kind, owner,
title), relative to the project root, and takes no `<kind>` or `--title`. `--folder` names the specifications folder,
`docs/specs` when omitted. On success it prints one line per page, `<ID> <path>`, the path relative to the project root
with `/` separators, and exits with `0`. Its exit codes are `2` for an unknown kind, an invalid owner or a missing owner
folder, a missing title, a bad batch file or an invalid folder, and `1` for a module that is off, a page that already exists, a failed write, a
README or navigation that cannot be read or parsed, an unreadable record or a timed-out ID lock. A failed run writes no
file and takes no ID.

`spec check [--folder <path>]` checks the pages of the specifications folder, `docs/specs` when `--folder` is omitted. It
writes no file. Each breach is one line, `FAIL  <page>  line <line>  <check>  <message>`, and a clean folder prints
nothing in plain mode. Its exit codes are `0` with no breach, `1` with one breach or more or a module that is off, and `2`
when the check cannot run: no usable `harness.yaml`, a folder that is missing or invalid, or a page that cannot be read as
UTF-8.

`credentials` stores the token of one tool, `github`, `gitlab`, `bitbucket` or `jira`, in the keyring of the system.
`set` asks for the token with no echo, and the token is never an option or an argument. `show` prints it masked, with its
source and its variable, and an environment variable overrides the keyring in CI
([REQ-T08-02](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
`remove` deletes the token, and a second run does nothing. The exit codes are `0` on success, `1` for a missing credential
or an unusable keyring, and `2` for an unknown name or an empty token.

The interview modes are told apart by their options, and they cannot be combined:

| Command | Needs a terminal | Exit code |
| --- | --- | --- |
| `hscaffold interview` | Yes | `0` when done, `2` without a terminal |
| `hscaffold interview --report` | No, it changes nothing | `0` when the record can be confirmed, `1` when not yet |
| `hscaffold interview --resume` | Yes | As the resumed run, `2` without a terminal |
| `hscaffold interview --review` | Yes | As the review, `2` without a terminal |
| `hscaffold interview --topic <id>` | Yes | As the revisit, `2` without a terminal |
| `hscaffold interview --report --resume` (any two of the four modes) | Not applicable | `2`, nothing read or written |

The exit code of `--report` says whether the record can be confirmed: `0` means it is confirmed or ready to confirm, and
`1` means it cannot be confirmed yet. The exit code does not tell a confirmed record from one ready to confirm. The
`not confirmed` line of the report does, so a script that needs to know whether the record is confirmed reads that line
as well as the exit code.

`--version` prints `hscaffold <version>` and exits with code `0`. `--help` prints the help of the command line. With
`HSCAFFOLD_LOG_LEVEL=DEBUG`, the logs of the run appear on stderr, and the line on stdout is the same as without it.

## ✅ Testing

```bash
uv run pytest tests/command -n 2
```

The tests in [`tests/command/`](../../../tests/command) run the console script as a child process, check the root
command and the version reader, and run `--version` and `--help` twice to check that the second run changes nothing.
The tests of the credentials group are in [`tests/command/credential/`](../../../tests/command/credential).

## 📖 Related documentation

- [module/lifecycle](../module/lifecycle/README.md), the modules that the three lifecycle commands call.
- [UC-F4-01, create the specifications folder](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md),
  the use case that `hscaffold spec init` delivers, and [module/spec](../module/spec/README.md), the folder module it calls.
- [UC-F4-02, create a page with its next free ID](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md),
  the use case that `hscaffold spec new` delivers, with [BR-F4-01](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
  and [BR-F4-02](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md).
- [module/setup](../module/setup/README.md), the setup launch, wizard and replay that `hscaffold init` starts, with
  [UC-F1-08](../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md)
  for `--config`, and
  [UC-F1-01](../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), and the
  requirements interview that `hscaffold interview` starts, with
  [UC-F11-01](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)
  and [D30](../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md).
- [t01-engine-core](../../../docs/specs/03-technical/t01-engine-core/README.md), the technical capability of the engine,
  with [REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md),
  [REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) and
  [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md),
  [REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md).
- [t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md), with
  [REQ-T09-02](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) and
  [REQ-T09-06](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).
- [f03-harness-lifecycle](../../../docs/specs/02-functional/f03-harness-lifecycle/README.md), with
  [UC-F3-01](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md),
  [UC-F3-05](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md),
  [UC-F3-06](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) and
  [BR-F3-07](../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md).
- [D2, Python with Rich and Typer](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and
  [D16, the names Harness-Scaffold and hscaffold](../../../docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).
- [UC-F4-03, check the specifications](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md),
  with its report [S-F4-01](../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md),
  and [module/spec/check](../module/spec/check/check.py), the checks that `spec check` calls.
- [module/ticket](../module/ticket/README.md), the ticket modules that `ticket open`, `ticket plan` and `ticket run` call,
  with [UC-F5-01](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md),
  [UC-F5-02](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and
  [UC-F5-03](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md).
- [I-T01-01, the command line](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), whose
  `ticket` row lists the same exit codes.
- [Repository layout](../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
