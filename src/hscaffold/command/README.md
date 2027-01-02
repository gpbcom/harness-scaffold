<p align="center">
  <h1 align="center">🧰 <code>command/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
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
> sub-commands `upgrade`, `uninstall`, `doctor` and `whoami` are registered by `HscaffoldCommand.application()`, and their
> modules are in [`module/lifecycle/`](../module/lifecycle/README.md). The sub-command `interview`, built by
> T2.11, starts the requirements interview of [`module/setup/`](../module/setup/README.md). The sub-command `init`,
> built by T2.05, starts the setup wizard of the same module, and its `--config` option, built by T2.08, replays a
> saved `harness.yaml` with no question. The sub-group `rule`, built by T3.01, writes and checks the rules of a
> project: `rule new`, `rule enforce`, `rule check`, `rule budget` and `rule add`, in [`rule/`](rule/rule.py). `rule check` also
> checks the byte budget of what every session loads, and `rule budget` prints that measure. `rule add` saves a drafted
> rule once it proves itself on its examples and the person approves it. The sub-group `rule pack`, built by T3.26, adds,
> turns off, updates and removes the rule packs of a project, in [`rule/pack.py`](rule/pack.py); its command names are
> Proposed, and may change before the roadmap settles them. The sub-group `rule lesson`, built by T9.63, records the
> lessons of the harness the day they are met and closes them with their proof: `rule lesson add`, `rule lesson update`
> and `rule lesson list --open`, in [`rule/lesson.py`](rule/lesson.py). The sub-group `spec`, built by T3.05,
> creates the specifications folder from its templates with `spec init`, a page with its next free ID with `spec new`, and
> checks the specifications with `spec check`, built by T3.07, in [`spec/`](spec/spec.py). `spec new` takes the option
> `--variant list`, which makes a list view of a screen, and `spec init` also installs the GUI templates when a graphical interface is declared. The sub-command `spec impact`,
> built by T3.35, lists what cites one or several IDs, in [`spec/impact.py`](spec/impact.py): its name and its options are
> Proposed in [UC-F4-10](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md).
> The sub-group `spec change`, built by T3.37, proposes a change to the specifications as a delta, and checks, merges and
> archives it with `new`, `check`, `merge` and `archive`, in [`spec/change.py`](spec/change.py). It works only when
> `specs.change-format` is `delta` ([UC-F4-11](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md), [BR-F4-11](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md)).
> The sub-group `spec gui`, built by T3.10, has two sub-commands, registered by `SpecMockupsCommand.register`. `spec gui mockups`
> draws the mock-ups of the screens, in [`spec/mockups.py`](spec/mockups.py). It draws one HTML mock-up per state of each
> screen, for a project that declares a graphical interface ([UC-F10-03](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md)).
> `spec gui screenshots`, built by T3.11, takes the screenshots of those mock-ups with a headless browser, in
> [`spec/gui/screenshots.py`](spec/gui/screenshots.py) ([UC-F10-04](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)).
> The sub-group `spec retro`, built by T3.08, runs the six commands that specify existing
> code from the code, in [`spec/retro.py`](spec/retro.py). The sub-group
> `credentials`, built by T4.01, stores, shows and removes the tokens of the tools in the keyring of the system, in
> [`credential/`](credential/credential.py). Its command name and its actions are Proposed, and may change before
> the roadmap settles them. The sub-command `hook`, built by T3.03, runs one hook of the catalogue for an AI coding
> tool, with the tool's event on the standard input, in [`rule/hook.py`](rule/hook.py). The sub-command `status-line` prints
> the status line of the branch, the running tickets and the board, in [`rule/status.py`](rule/status.py). The sub-group `ticket`, built by
> T5.06, opens a ticket of the roadmap with `ticket open`, writes its plan with `ticket plan` and checks its approval
> with `ticket run`, in [`ticket/`](ticket/ticket.py). `ticket plan`, `ticket approve` and `ticket run` take references
> to a group of tickets, built by T5.11: a ticket, an epic, a phase, or several at once, and one ticket ID behaves as
> before. `ticket approve <refs>` approves the plans that pass their check, after the person confirms. The run of the approved plan, `ticket run`, is built by T5.07: it
> runs the waves of the plan and leaves the files uncommitted. The sub-commands `ticket review ID --start|--end`, which time
> the person's code review ([UC-F5-07](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)),
> and `ticket status [REFS] [--watch] [--stopped --run <ID> --reason <text>]`, which print or follow the progress of the runs
> ([UC-F5-10](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md),
> [REQ-T06-29](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md)),
> are built by T9.54 in [`ticket/ticket.py`](ticket/ticket.py). The sub-group `board`, built by T6.05, gives each branch
> its verdict with `board branches` and deletes the finished ones with `board prune`, in [`board/`](board/board.py). The
> command `board create [--dry-run]`, built by T6.01, puts the roadmap on the project-management tool, in
> [`board/create.py`](board/create.py). The command `board publish [--title <title>] [--body-file <file>]`, built by T6.04,
> pushes the current branch and opens or labels its automerge pull request through the Git host adapter, in
> [`board/publish.py`](board/publish.py), and refuses the long-lived and non-GitFlow branches before any push
> ([UC-F6-04](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md),
> [BR-F6-01](../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)). The
> top-level command `release`, built by T6.06, cuts a version with `hscaffold release [<version>] [--dry-run]`, and its
> hidden `--local` option is the one the host's release job runs. It is registered by `BoardCommand`, in
> [`board/release.py`](board/release.py).
> The command `gantt [--check] [--calibrate P<n> [--write]] [--pilots P<n>]`, built by T9.58, draws the parallel plan of
> the roadmap, checks it, calibrates the hours of a phase or lists its pilots, in
> [`board/gantt/`](board/gantt/README.md), beside `board/sync/`.
> Only these four commands of the group are built, and their names are Proposed, so they may change before the roadmap
> settles them. The sub-group `telemetry`, built by T9.14, turns the anonymous usage telemetry on with
> `telemetry on` and off with `telemetry off`, in [`telemetry/`](telemetry/telemetry.py). The sub-command `adopt` scans an existing project and stops after the scan, with its `--scan-only` option, and
> `adopt --from bmad|openspec` imports a BMAD or OpenSpec project into the specifications (T7.11), in
> [`adoption/`](adoption/adopt.py). The extraction and the installation are not built yet. The sub-command `release` comes in a later phase of the roadmap, with the rest of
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

It imports the terminal kit's [`ErrorReport`](../core/terminal/error/report.py),
[`LogSetup`](../core/terminal/log/setup.py), [`SecretMask`](../core/terminal/log/mask.py),
[`ModeProbe`](../core/terminal/output/mode/mode.py) and [`PackageVersion`](../core/terminal/version/version.py), the
[`CredentialStore`](../core/credential/store.py), the `ExitCode` of [`core/exception/`](../core/exception/README.md),
the enums and `ScopeRoots` of the models, the `AdapterLookup` of `extension/`, and the flows of `module/`: lifecycle,
setup, rule, spec, ticket and board. Nothing imports it except the console script declared in
[`pyproject.toml`](../../../pyproject.toml) and the entry script of the frozen build in
[`packaging/`](../../../packaging/README.md).

| Delivers | Specification |
| --- | --- |
| One installable package with one console script, and one command class per command | [REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md) |
| The command line: stdout and exit codes are the contract | [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) |
| Logs on stderr, a stable stdout for scripts | [REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) |
| Telemetry off until the person turns it on, then only the command name, its outcome, the version and the system | [REQ-T01-08](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) |
| Telemetry is a choice, and off by default | [D50](../../../docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md) |
| Errors that say what to do, with their exit code | [REQ-T09-06](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) |
| Non-interactive mode asks nothing: a text or choice prompt stops with code `2`, and an upgrade or an uninstall that needs a confirmation writes nothing and exits with `1` | [REQ-T09-02](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) |
| Every command can run again and does nothing twice | [REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |
| Upgrade the managed files, after a preview of their changes | [UC-F3-01](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) |
| Write a rule with its page and its index entry | [UC-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md) |
| Save a drafted rule from the chat, once it proves itself and the person approves it | [UC-F7-08](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), [REQ-T08-07](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), [D40](../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md) |
| Name the enforcers of a rule, and report it | [UC-F7-02](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [BR-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md) |
| Check that every rule has its page, its index entry and an enforcer | [S-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), [UC-F7-05](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md) |
| Keep what every session loads under its byte budget, and measure it with `rule budget` | [UC-F7-07](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) |
| Add, turn a rule off, update or remove the rule packs of a project, after a preview | [UC-F7-09](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), [BR-F7-06](../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [BR-F7-08](../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md) |
| Scan an existing project and stop after the scan (built, T7.01). Adopting it after the person's answer, without `--scan-only`, is to come. The import of a BMAD or OpenSpec project with `--from bmad\|openspec` is built (T7.11), [UC-F2-08](../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md) | [UC-F2-01](../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md) |
| Diagnose an installation, drift included | [UC-F3-05](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) |
| Mark a file of an AI tool's folder team-owned with `own add <path>`, or take it out of the manifest with `own remove <path>`, once the person confirms. A team-owned file is never rewritten | [REQ-T07-10](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md) |
| Uninstall the harness from one scope | [UC-F3-06](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) |
| Claim a ticket for yourself, hand it over to another person, release it, or release the claims left idle for too long | [UC-F9-03](../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F9-06](../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), [S-F9-02](../../../docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md) |
| Tell who you are on the project, from your verified account, or record the id you state on a host with no accounts | [UC-F9-02](../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), [D44](../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) |
| Set up a new project, from the welcome screen to the generated project | [UC-F1-01](../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) |
| Replay a saved setup with `--config harness.yaml`, asking no question | [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F1-08](../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [BR-F1-03](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md) |
| Non-interactive mode asks nothing, and a folder that holds a project is refused | [REQ-T09-02](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [BR-F1-04](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md) |
| Create a specification page with its next free ID, or none at all when a step fails | [UC-F4-02](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [BR-F4-01](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md) |
| Create the specifications folder from its templates, and refuse a folder that holds foreign files | [UC-F4-01](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md) |
| Check the specifications: sections, IDs, links, navigation and flowcharts, with the line of each breach, and the exit code | [UC-F4-03](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [S-F4-01](../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) |
| Specify existing code from the code: list its items, write the coverage pages, check them, create the pages, gate the code a change adds, and collect the findings of a run | [UC-F4-05](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F4-06](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [UC-F4-07](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md) |
| Propose a change to the specifications as a delta, and check, merge and archive it, only when `specs.change-format` is `delta`; in place editing stays the default | [UC-F4-11](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md), [BR-F4-11](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md) |
| List every page, ticket, task, test and file that cites one or several IDs, as text or JSON, without changing a file | [UC-F4-10](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md), [BR-F4-02](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md) |
| Run one hook of the catalogue for an AI coding tool, or list the hooks | [REQ-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [I-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [UC-F7-04](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) |
| Print the status line: the branch, the running tickets and the board's counts, without the network | [REQ-T13-06](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md) |
| Give each branch its verdict, and print the verdicts of the local and remote branches | [UC-F6-05](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) |
| Delete the branches whose verdict allows it, after a backup bundle, never the main or the development branch | [UC-F6-05](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [BR-F6-04](../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) |
| Cut a release: the next version or the one given, the changes since the last tag, and the release on the host or its files written here | [UC-F6-06](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [FL-F6-02](../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md) |
| Change the long-lived branches only through pull requests | [BR-F6-01](../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) |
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
- **A rule pack changes only with the person's approval.** `rule pack add` and `rule pack update` fetch the pack, show
  its rules and the bytes they add, and write nothing until the person answers yes or passes `--yes`. A pack rule that
  does not prove itself on its examples stops the install, and a rule is turned off only with its reason
  ([UC-F7-09](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md),
  [BR-F7-06](../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).
- **The person chooses the workflow pack of a ticket.** `ticket plan ID --workflow <pack>` plans the ticket with the named
  pack, such as `quick` or `thorough`. Without the option, the pack is proposed from the ticket's size, and the person is
  asked in a terminal, the recommended option first. A ticket keeps `default`, or the pack that `orchestrator.workflow`
  pins, unless the person confirms ([UC-F5-12](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md),
  [BR-F5-12](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md),
  [REQ-T06-15](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md)).
  A named pack that is missing or fails its check ends the command with a message naming the pack and a non-zero exit
  code, and nothing is planned. A pack names no provider, tool or model ([BR-F5-13](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).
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
- **A drafted rule is saved only with the person's approval.** `rule add` proves the draft on its examples, shows the
  preview, and writes nothing until the person answers yes or passes `--yes`. Only a person may pass `--yes`: an agent
  that does is refused ([UC-F7-08](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md),
  [REQ-T08-07](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)).
- **Running a command twice changes nothing the second time.** Every command has a second-run test in
  [`tests/command/`](../../../tests/command/test_second_run.py)
  ([REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **One hook catalogue, the same on every system.** A hook runs through the `hscaffold` binary, never a shell script,
  so an edit is formatted and checked the same way in PowerShell, `cmd`, `bash` and `zsh`
  ([REQ-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md),
  [NFR-PLAT-01](../../../docs/specs/05-non-functional/platforms.md)).
- **Adopting scans first and writes nothing before the person answers.** `adopt` names what the scan found and
  stops with exit code `0` under `--scan-only`, which never asks. It exits with `1` when nothing is found, `2` for a
  usage error and `130` when cancelled ([UC-F2-01](../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md),
  [S-F2-01](../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md)).
- **Adopting installs the harness only after a confirmation, and `--dry-run` writes nothing.** Without `--yes`, `adopt`
  asks once before it writes; `--yes` confirms the installation without a question, and is refused for an agent, since
  an agent never takes the actions reserved to a person ([REQ-T08-04](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
  `--dry-run` prints the preview of the new and the replaced files, with the path of each backup, and writes nothing. A
  replaced file is backed up with the same bytes before it changes, and a second run changes no file
  ([UC-F2-07](../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md),
  [BR-F2-01](../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md),
  [S-F2-03](../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md)).
  The exit code is `0` when the harness is installed and the doctor passed, or when nothing changed. It is non-zero when
  the doctor failed, when a backup or a write failed, and when the run was cancelled. Running it again is safe, as
  [REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
  requires.
- **Importing is opt-in and asks before it writes.** `adopt --from bmad` or `adopt --from openspec` (the
  `ImportSource` values, read by Typer as an option) imports that project after the adoption steps. It previews the
  pages and asks once before any page is written. With no terminal to ask on, the preview is printed, nothing is written
  and the exit code is `1`.
  Without `--from`, `adopt` does what it did (T7.11, [UC-F2-08](../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md),
  [BR-F2-01](../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)).
- **Carrying the open tickets over is opt-in with `--tickets`, and runs alone.** `adopt --tickets` moves the open
  tickets of another harness onto the engine, at the step each one reached. It skips the scan, the question and the
  adoption steps, whatever else was given, and a live run refuses it unless `--dry-run` is also given, which writes
  nothing. Without a confirmation the run writes nothing, and it backs up each file it changes first
  ([UC-F2-10](../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md),
  [BR-F2-09](../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md),
  [D69](../../../docs/specs/06-decisions/product/d69-a-seamless-move-of-simpleerp-onto-the-engine.md)). The steps are in
  [`module/adoption/`](../module/adoption/README.md#carrying-the-open-tickets-of-another-harness-over-t980).
- **Typer for the command line** ([D2](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md)), and
  the name `hscaffold` ([D16](../../../docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    shell[Terminal] --> script[hscaffold console script]
    script --> main[HscaffoldCommand.main]
    main --> mask[SecretMask]
    main --> logs[LogSetup.configure, stderr]
    main --> telemetry[Telemetry.guard, queues the event]
    telemetry --> guard[ErrorReport.guard]
    guard --> app[HscaffoldCommand.application]
    app --> root[Root callback, --version]
    app --> company[CompanyCommand.register, company group]
    company --> companyupdate[CompanyCommand.update, --rollback]
    companyupdate --> companymod[CompanyUpdate.update in module/lifecycle/company/update]
    companymod --> leave
    app --> upgrade[UpgradeCommand.upgrade]
    upgrade --> upgrademod[Upgrade in module/lifecycle/upgrade]
    app --> uninstall[UninstallCommand.uninstall]
    uninstall --> uninstallmod[Uninstall in module/lifecycle/uninstall]
    app --> doctor[DoctorCommand.doctor]
    doctor --> doctormod[Doctor in module/lifecycle/doctor]
    app --> initcmd[InitCommand.init]
    initcmd --> launch[InitFlow.launch in module/setup/init]
    launch --> resume[SetupResume.resume]
    launch -->|no --config| wizard[InitFlow.init: wizard, summary, generation]
    launch -->|--config FILE| replay[SetupReplay.replay in module/setup/init/replay]
    app --> interview[InterviewCommand.interview]
    interview --> dispatch[Interview.dispatch in module/setup/interview]
    dispatch --> interviewmod[Start, resume, review or revisit]
    dispatch --> interviewreport[InterviewReport, no terminal needed]
    dispatch --> conflict[SEInterviewOptionsConflict, exit 2]
    app --> rule[RuleCommand.new, enforce, check, budget, add]
    rule --> ruleadd[RuleAddition.add_draft in module/rule/draft/addition]
    ruleadd --> addapprove[Prove, preview, then save on approval]
    rule --> rulenew[RuleIndexFile.create in module/rule/index]
    rule --> ruleenforce[RuleEnforcement.enforce in module/rule/enforcer/registry]
    rule --> rulecheck[RuleCheck.check in module/rule/check]
    rule --> rulebudget[RuleBudget.report in module/rule/budget]
    rule --> pack[RulePackCommand.add, off, update, remove]
    pack --> packinstall[RulePackInstall.add or update in module/rule/pack/install]
    pack --> packremoval[RulePackRemoval.off or remove in module/rule/pack/removal]
    app --> credentials[CredentialsCommand.register, credentials group]
    credentials --> credset[set_credential]
    credentials --> credshow[show_credential]
    credentials --> credremove[remove_credential]
    credset --> credstore[CredentialStore in core/credential]
    credshow --> credstore
    credremove --> credstore
    app --> hook[HookCommand.hook]
    hook --> hookflow[HookFlow.answer in module/rule/hook/flow]
    hookflow --> hookdecision[Allow, refuse or report]
    app --> adopt[AdoptCommand.adopt]
    adopt --> adoptflow[AdoptFlow.adopt in module/adoption/flow]
    adoptflow --> adoptscan[Scan, then stop with --scan-only]
    adoptflow --> adoptimport[Import with --from, last, T7.11]
    adoptflow --> adoptcarry[Carry the open tickets with --tickets, T9.80]
    app --> status[StatusLineCommand.status_line]
    status --> statusdraw[StatusLine.draw in module/rule/status/line]
    statusdraw --> leave
    app --> spec[SpecCommand.register, spec group]
    spec --> specinit[SpecCommand.init]
    specinit --> specfolder[SpecFolder.init in module/spec/folder]
    spec --> specnew[SpecCommand.new]
    specnew --> specpage[SpecPageCreation.new in module/spec/page]
    spec --> speccheck[SpecCommand.check]
    speccheck --> specchk[SpecCheck.check in module/spec/check]
    spec --> specimpact[SpecImpactCommand.impact]
    specimpact --> specimpactmod[SpecImpact.impact in module/spec/impact]
    spec --> specchange[SpecChangeCommand.register, change group]
    specchange --> changecmds[new, check, merge and archive]
    changecmds --> changemods[SpecChangeCreation, SpecChangeCheck, SpecChangeMerge and SpecChangeArchive in module/spec/change]
    changecmds --> leave
    spec --> retro[RetroCommand.register, retro group]
    retro --> retrocmds[inventory, skeleton, new, check, gate and findings, each calling module/spec]
    retrocmds --> leave
    spec --> gui[SpecMockupsCommand.register, gui group]
    gui --> mockups[SpecMockupsCommand.mockups]
    mockups --> mockupmod[SpecMockups.mockups in module/spec/mockup]
    mockups --> leave
    spec --> generate[SpecGenerateCommand.register, generate command]
    generate --> generatemod[SpecGeneration.generate in module/spec/generation]
    generatemod --> leave
    gui --> screenshots[SpecScreenshotsCommand.screenshots]
    screenshots --> screenshotmod[SpecScreenshots.screenshots in module/spec/screenshot]
    screenshots --> leave
    app --> ticket[TicketCommand.register, ticket group]
    ticket --> ticketopen[TicketCommand.open_ticket]
    ticketopen --> opening[TicketOpening.open_ticket in module/ticket/opening]
    ticket --> ticketplan[TicketCommand.plan_ticket]
    ticketplan --> planning[TicketPlanning.plan in module/ticket/plan]
    ticket --> ticketrun[TicketCommand.run_ticket]
    ticketrun --> runfactory[TicketRunFactory.create in module/ticket/run/factory]
    runfactory --> runexec[TicketRun.execute, wave by wave in module/ticket/run]
    upgrademod --> leave[LifecycleCommand._leave, ctx.exit with the code]
    uninstallmod --> leave
    doctormod --> leave
    launch --> leave
    interviewmod --> leave
    rulecheck --> leave
    addapprove --> leave
    hookdecision --> leave
    specchk --> leave
    runexec --> leave
    app --> board[BoardCommand.register, board group]
    board --> boardbranches[BranchesCommand.branches]
    boardbranches --> listing[BranchListing.branches in module/board/branch/listing]
    board --> boardprune[BranchesCommand.prune]
    boardprune --> pruneflow[BranchPrune.prune in module/board/branch/prune]
    board --> boardpublish[PublishCommand.publish]
    boardpublish --> publication[BranchPublication.publish in module/board/publication]
    board --> boardschedule[ScheduleCommand.schedule]
    boardschedule --> schedguide[BoardSchedule.show in module/board/schedule]
    app --> rootcb[root callback]
    rootcb --> mark[ScheduledMark.apply in module/board/schedule/mark]
    listing --> leave
    pruneflow --> leave
    publication --> leave
    app --> claim[ClaimCommand.register, claim group]
    claim --> claimtake[ClaimCommand.take, one or more tickets]
    claimtake --> claimmod[TicketClaim.take in module/board/claim]
    claim --> claimhand[ClaimCommand.handover, --to HANDLE]
    claimhand --> claimmod
    claim --> claimrelease[ClaimCommand.release]
    claimrelease --> claimmod
    claim --> claimidle[ClaimCommand.idle]
    claimidle --> claimmod
    claimmod --> leave
    guard -->|SE exception| errout[ErrorReport.write: stderr message, exit 1 or 2]
    main --> exit[sys.exit with the code]
```

The steps below follow the order in which a run goes: the entry, the application, the guard, the root callback, then
each command in the order `HscaffoldCommand.application()` registers it.

1. **The console script.** `pyproject.toml` declares `hscaffold` as
   `hscaffold.command.hscaffold:HscaffoldCommand.main`, a static method, because nothing sits at module level
   and no method is a class method ([D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md), [`pyproject.toml`](../../../pyproject.toml)).
   The frozen build of [`packaging/`](../../../packaging/README.md) calls the same method.
2. **The static method.** `HscaffoldCommand.main` builds one `SecretMask`, configures logging with `LogSetup`, which
   sends logs to stderr at `HSCAFFOLD_LOG_LEVEL` (`WARNING` by default), builds one `HscaffoldCommand`, then runs the
   Typer application through `ErrorReport.guard` and exits with its code, in [`hscaffold.py`](hscaffold.py).
   The class holds no logic of its own: it only calls these modules. Its constructor takes a `PackageVersion`, a
   `ModeProbe` and a logger, so that a test can pass its own.
3. **The application.** `HscaffoldCommand.application()` builds the Typer application, with no completion
   and the help shown when no argument is given, and registers its root callback, `_root`, then its commands, in
   [`hscaffold.py`](hscaffold.py). Each one adds itself with its `register(app)`, under its `NAME` and its `HELP`:
   - `UpgradeCommand`, as `upgrade`, in [`lifecycle/upgrade.py`](lifecycle/upgrade.py);
   - `UninstallCommand`, as `uninstall`, in [`lifecycle/uninstall.py`](lifecycle/uninstall.py);
   - `DoctorCommand`, as `doctor`, in [`lifecycle/doctor.py`](lifecycle/doctor.py);
   - `OwnCommand`, as the group `own`, in [`lifecycle/own.py`](lifecycle/own.py), whose `add <path>` and `remove <path>`
     sub-commands call `OwnFlow` in [`module/lifecycle/own/`](../module/lifecycle/own/own.py), each run once with
     `asyncio.run`, since the refusal of the engine's own repository awaits its Git command;
   - `WhoamiCommand`, as `whoami`, in [`whoami.py`](whoami.py);
   - `InitCommand`, as `init`, in [`setup/init.py`](setup/init.py);
   - `InterviewCommand`, as `interview`, in [`setup/interview.py`](setup/interview.py);
   - `RuleCommand`, as the group `rule`, in [`rule/rule.py`](rule/rule.py);
   - `RulePackCommand`, as the group `pack` under `rule`, in [`rule/pack.py`](rule/pack.py);
   - `CredentialsCommand`, as the group `credentials`, in [`credential/credential.py`](credential/credential.py);
   - `HookCommand`, as `hook`, in [`rule/hook.py`](rule/hook.py);
   - `SpecCommand`, as the group `spec`, in [`spec/spec.py`](spec/spec.py);
   - `TicketCommand`, as the group `ticket`, in [`ticket/ticket.py`](ticket/ticket.py);
   - `BoardCommand`, as the group `board`, in [`board/board.py`](board/board.py);
   - `ClaimCommand`, as the group `claim`, in [`claim.py`](claim.py), whose `take`, `handover`, `release` and `idle`
     sub-commands call `TicketClaim` in [`module/board/claim/`](../module/board/claim/claim.py). Each sub-command runs
     the coroutine of `TicketClaim` once with `asyncio.run`, since the claims await the Git host;
   - `CompanyCommand`, as the group `company`, in [`company.py`](lifecycle/company/company.py), whose `update`
     sub-command calls `CompanyUpdate` in [`module/lifecycle/company/update/`](../module/lifecycle/company/update/update.py).

   With no argument, Typer prints the help, in plain text when `ModeProbe.help_markup()` finds plain mode (no terminal,
   `NO_COLOR`, `TERM=dumb`). Each group does the same.
4. **The guard.** `ErrorReport.guard` calls the application with the program name and returns `0` when it returns. An
   `SE` exception is written to stderr by `ErrorReport.write`, which returns its exit code: `1` for a failed run or
   check, `2` for a usage or configuration error ([`report.py`](../core/terminal/error/report.py)). What really happens was run, with `HscaffoldCommand.main()` in a child
   process: a passing command (`--version`) and a usage error from Click (`hook nosuch`) end in a `SystemExit` that
   Typer raises inside the application, with code `0` and `2`, so `guard` never returns for them. An `SE` exception
   (`ticket run T0.01` with no `harness.yaml`, `credentials show github` with no token) is caught by `guard`, and
   `main`'s own `sys.exit` raises `SystemExit` with the `ExitCode` (`2` and `1`).
5. **The root callback.** `_root` declares the `--version` option, eager so that it is handled first, and hands its
   value to `PackageVersion.show`, in [`hscaffold.py`](hscaffold.py). `PackageVersion.show` writes
   `hscaffold <version>` to standard output and ends the command, in [`version.py`](../core/terminal/version/version.py).
   `PackageVersion.read` returns the version of the installed `harness-scaffold` distribution from its metadata. It is
   no command, so it sits in the terminal kit.
6. **How a sub-command runs.** Every command class but `CredentialsCommand` subclasses `LifecycleCommand`, in
   [`lifecycle.py`](lifecycle/lifecycle.py). The base holds three methods:
   - `register(app)` adds the command to the application, under its `NAME` and `HELP`, with the method `callback()`
     returns (a group overrides `register` and adds a Typer group instead);
   - `_roots()` gives the `ScopeRoots` of the current folder, for the project, and of the home folder, for the global
     scope;
   - `_leave(ctx, code)` logs the exit code at `INFO` and ends the command with `ctx.exit` and that code.

   Each class has one public method per command, whose Typer options are its parameters. It calls its module and hands
   the code the module returns to `_leave`.
7. **`upgrade`.** [`UpgradeCommand.upgrade`](lifecycle/upgrade.py) takes `--scope` (`project` or `global`, both when
   omitted), `--dry-run` and `--yes`, and calls `Upgrade.upgrade()` in
   [`module/lifecycle/upgrade/`](../module/lifecycle/upgrade/upgrade.py) with the roots, the installed version, the scope,
   the two flags and the adapter lookup. It prints the changes of every managed file first, and writes only after the
   person agrees, unless `--yes` is given. `--dry-run` writes nothing. `Upgrade.upgrade()` is a coroutine, since the refusal
   of the engine's own repository awaits its Git command: the command runs it once with `asyncio.run` and leaves with
   the code it returns.
8. **`uninstall`.** [`UninstallCommand.uninstall`](lifecycle/uninstall.py) takes `--scope`, `--dry-run`, `--yes` and
   `--purge-overrides` (the overrides folder goes too), and calls `Uninstall.uninstall()` in
   [`module/lifecycle/uninstall/`](../module/lifecycle/uninstall/uninstall.py). The command passes the scope on as given,
   `None` included, and the module refuses it with `SELifecycleScopeMissing`. Unlike its two siblings it takes no lookup
   and no version, and it reads no `harness.yaml`. `Uninstall.uninstall()` is a coroutine, since the refusal of the
   engine's own repository awaits its Git command: the command runs it once with `asyncio.run`.
9. **`doctor`.** [`DoctorCommand.doctor`](lifecycle/doctor.py) takes `--scope` (both scopes when omitted) and
   `--drift-only` (report only the managed files that drifted), and calls `Doctor` in
   [`module/lifecycle/doctor/`](../module/lifecycle/doctor/doctor.py). `Doctor.doctor()` is a coroutine, so the command
   runs it once with `asyncio.run`. `UpgradeCommand`, `DoctorCommand` and `InterviewCommand` take an `AdapterLookup` in
   their constructor, so that a test can pass its own, and hand it to their module.

   The exit codes, read from the modules:
   - `upgrade`: `0` when every scope is up to date, was written, was declined or was a dry run; `1` when a drifted file
     was skipped, when `--yes` kept the team's text at an overlap, when there is no terminal to ask on and no `--yes`
     (nothing is written), or on a failed backup, an unreadable manifest or an unwritable file; `2` when `harness.yaml`
     is missing or invalid (`SELifecycleConfigRefused`). With several scopes the highest code wins;
   - `uninstall`: `0` when everything was removed, nothing is installed, the run was a dry run or the person declined;
     `1` when a file was kept, when there is no terminal and no `--yes`, or for a path outside the scope or an unreadable
     manifest; `2` when no `--scope` is given;
   - `doctor`: `0` when no check failed, `1` when one failed (an unreadable manifest, drift, a tool problem), `2`
     when `harness.yaml` is present but unusable, or when nothing is installed in the scope asked for (checked by a run:
     `doctor --scope project` in an empty folder prints the report and exits `2`).

   A confirmation with nobody to answer gives `ConfirmAnswer.UNATTENDED`, which is the `1` above (UC-F3-01 A4, UC-F3-06
   A4). A text or choice prompt instead raises `SETerminalNonInteractiveError`, exit `2`
   ([REQ-T09-02](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).
10. **`whoami`.** [`WhoamiCommand.whoami`](whoami.py) takes `--set`, the handle to record as the person at the machine,
    and shows the person the machine resolves to when it is omitted. It calls `Whoami.whoami(handle)` in
    [`module/lifecycle/whoami/`](../module/lifecycle/whoami/whoami.py), with the adapter lookup of its constructor,
    so that a test can pass its own. It writes nothing but `team.me` in the personal settings. `Whoami.whoami(handle)`
    is a coroutine, since the verified account comes from the Git host: the command runs it once with `asyncio.run`.

    The exit codes, read from the module:
    - `0` when a person is known: shown, or recorded with `--set`;
    - `1` when nobody is known, with the next step printed: the machine states nobody, or the host cannot tell which
      account the credential uses;
    - `2` when `harness.yaml` is refused or has no team section, when the handle is the id of no active person, or
      when the host denies that the handle is the user (the verified account is another person's).

    A host failure is raised by the module and not caught there.

11. **`init`.** [`InitCommand`](setup/init.py) takes one optional argument, `FOLDER` (the current folder when omitted),
    and the option `--config FILE`. Its method `init` builds `InitFlow` in
    [`module/setup/init/`](../module/setup/init/init.py) with the folder, the file and the version, and runs its
    coroutine `launch()` once with `asyncio.run`, then `_leave()` ends the command with the code the launch returns.
    `InitFlow.launch()` first makes Ctrl+C raise `KeyboardInterrupt` again, then runs in this order:
    - first, [`SetupResume`](../module/setup/init/resume/resume.py) resumes a setup that an earlier run left
      in `.hscaffold/setup.json`, before any question. A refused resume (a missing or changed `harness.yaml`) exits `1`,
      a resume the person declines changes nothing and exits `0`, and a resumed setup ends with the done screen. A folder
      with a manifest and no state to resume raises `SESetupResumeFinished` (`1`);
    - then, without `--config`, `InitFlow.init()` runs the interactive setup. The
      wizard ([`SetupWizard`](../module/setup/wizard/wizard.py)) asks the steps and keeps the answers in memory. The
      configuration is built from them by `SetupWizard.build_config`, and
      [`SummaryFlow`](../module/setup/init/summary/summary.py) sums it up (`summarise`), shows it and asks for the
      confirmation (`confirm`). Each edit runs the chosen step and shows the summary again, until the person answers yes
      or no. On yes, `harness.yaml` is saved and [`SetupGeneration`](../module/setup/generation/generation.py)
      generates the files, one step at a time, then shows the done screen. The project folder is created before the
      summary, and removed again, with the parents it made, unless the answer is yes. Nothing is written before the
      summary is confirmed
      ([BR-F1-01](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md));
    - or, with `--config`, [`SetupReplay`](../module/setup/init/replay/replay.py) runs, which asks no question
      ([BR-F1-03](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)),
      with or without a terminal.

    The command holds no logic: the terminal check, the folder check, the steps and the Ctrl+C handling are all in the
    modules. Its exit codes are:
    - `0`: the setup is done, a resume the person declined, a healthy replay, a folder already set up from the file, or
      a person who answers no at the summary (nothing is written). With `--config`, a folder already set up from the
      file prints that and exits `0`;
    - `1`: a folder that holds a project (and, for the wizard, one that is already set up), a refused resume, a failed
      step, or a generation with problems (the files are kept);
    - `2`: a refused file (missing, not YAML, an unknown key or an invalid value), a `--config` that is not the folder's
      own `harness.yaml`, an unknown language, AI tool or toolchain, or, for the wizard, no terminal to ask on or an
      invalid interview answer;
    - `130`: the person pressed Ctrl+C. Before the summary is confirmed nothing was written; during the generation the
      finished steps are kept, and the next run resumes them.
12. **`interview`.** [`InterviewCommand`](setup/interview.py) takes five options: `--tool`, which names one AI coding
    tool (an `AiToolId`, and every configured one of `harness.yaml` when it is omitted), and four modes, `--report`,
    `--resume`, `--review` and `--topic <id>`. Its method `interview` builds `Interview` in
    [`module/setup/interview/`](../module/setup/interview/interview.py) with the `ScopeRoots` of the project, the
    version, the tool and the lookup, calls its `dispatch` with the four mode values, then `_leave()` ends the command
    with the code it returns. The command holds no logic: `dispatch` picks the mode, and each mode is a module of its own:
    - **no mode** starts the interview (UC-F11-01), and needs a terminal;
    - **`--report`** prints the coverage report of [S-F11-02](../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)
      and needs no terminal: it changes nothing, and exits `0` when the record is confirmed or can be confirmed, `1`
      when it cannot be confirmed yet, or when the record is missing, conflicted or unparsable;
    - **`--resume`** resumes an interrupted interview ([UC-F11-04](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)), needs a terminal, and exits `0` once it has shown the coverage and the next question;
    - **`--review`** reviews and confirms the record ([UC-F11-05](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)), needs a terminal, and exits `0` when the record is confirmed, was already confirmed or stays in review by the person's choice, and `1` when it is not yet confirmable, when keys differ from `harness.yaml` or when no name is given;
    - **`--topic <id>`** revisits one topic after a change ([UC-F11-06](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)), needs a terminal, shows the topic and exits `0`, and `2` for a topic the record lacks.

    The options cannot be combined: two or more at once raise `SEInterviewOptionsConflict` before anything is read or
    written, and exit with `2`. Without a terminal, a mode that needs one raises `SETerminalNonInteractiveError`, which
    `ErrorReport` turns into its usage exit code, `2`. A missing record is `SEInterviewRecordMissing`, exit `1`, and a
    `--tool` that `harness.yaml` does not list is `SEInterviewToolMissing`, exit `2`.
13. **`rule`.** [`RuleCommand`](rule/rule.py) registers a Typer group named `rule`, with five sub-commands, each given
    one method of the class:
    - `new TITLE`, with `--statement`, `--why`, `--check` and `--non-interactive`, calls `RuleIndexFile.create` of
      [`module/rule/index/`](../module/rule/index/index.py) (UC-F7-01);
    - `enforce ID`, with `--kind`, `--path`, `--what` and `--remove` (the path of the enforcer to remove), calls
      `RuleEnforcement.enforce` of [`module/rule/enforcer/registry/`](../module/rule/enforcer/registry/registry.py)
      (UC-F7-02);
    - `check`, with `--only ID`, calls `RuleCheck` of [`module/rule/check/`](../module/rule/check/check.py),
      which prints the report of [S-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).
      `RuleCheck.check` is a coroutine, so the command runs it once with `asyncio.run`, as `doctor` and `init` do.
      The check also measures the byte budget of what every session loads, so a budget breach fails it too.
    - `budget`, with no option, calls `RuleBudget.report` of [`module/rule/budget/`](../module/rule/budget/budget.py)
      (UC-F7-07, [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)). It
      prints the bytes of the index and of all the files every session loads, each against its limit, marked
      `(default)` when the limit is the default, with the three largest files when a limit is exceeded. It also
      lists a missing or unreadable file and a raised limit that has no `rules.budget.reason`. It writes no file and
      starts no process.
    - `add DRAFT`, with `--yes`, calls `RuleAddition.add_draft` of
      [`module/rule/draft/`](../module/rule/draft/addition.py) (UC-F7-08). `DRAFT` is the YAML file of the drafted
      rule. The module proves the draft on its examples, shows the preview, and writes only once the person has
      approved it, by answering the question or with `--yes`. `add_draft` is a coroutine, so the command runs it once
      with `asyncio.run`. The exit codes are `0` once the rule is saved; `1` when the rule does not prove itself, the
      person declines, there is no terminal to ask, a saved rule has a finding, or an agent passes `--yes`; and `2`
      when the draft cannot be read (the usage code).

    Each method passes the project root (`_roots().project`) to its module and ends with `_leave()`. The exit codes are
    `0` for a rule written, a rule that passes after `enforce`, a passing check, or a budget within its limits; `1` for
    a failing check, for an `enforce` after which the rule still fails, for a rule page that already exists, or for a
    malformed index or an unreadable rule, an enforcer path that does not exist, or an `enforce` on a registry that
    names a rule missing from the index, and for a budget that is exceeded or has a finding; and `2` for a usage or
    configuration error, such as a
    missing `--statement` with `--non-interactive`, a statement that is too long, the rules module switched off, a
    `harness.yaml` that cannot be used, an unreadable registry, an unknown rule or an unknown enforcer kind. The
    group holds no logic: the verdicts of
    [BR-F7-01](../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
    live in `RuleCheck`, the byte budget of UC-F7-07 in `RuleBudget`, and the gap check of UC-F7-05 is not a
    sub-command yet.
14. **`credentials`.** [`CredentialsCommand`](credential/credential.py) is the one command that is no
    `LifecycleCommand`: it calls no `_leave`, since the store raises its errors and `ErrorReport` turns them into the
    exit code. Its `register` method builds a Typer group named `credentials`, with three sub-commands, and adds it to
    the application. Its constructor takes a `CredentialStore`, a default one when none is given. Each sub-command calls
    one method of `CredentialStore`, in [`core/credential/`](../core/credential/store.py), which reads the environment
    first and then the keyring, and never logs a token
    ([REQ-T08-01](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md),
    [REQ-T08-02](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
    - `set NAME`, `CredentialsCommand.set_credential`, asks for the token with a hidden Typer prompt, so that it is never
      an option or an argument and is never echoed;
    - `show NAME`, `show_credential`, prints the token masked, with its source and the name of its variable;
    - `remove NAME`, `remove_credential`, removes the token from the keyring, and does nothing on a second run
      ([REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

    `NAME` is a `CredentialName`: `bitbucket`, `github`, `gitlab`, `jira`, `linear`, `notion`, `shortcut`, `trello` or
    `trello-key`. The exit codes are `0` on success, `1` for a missing credential or an unusable keyring, and `2` for an
    empty token or one that cannot be sent in a request. An unknown name is refused by Typer's check of the enum, as a
    usage error. The class follows
    [REQ-T01-06](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md).
15. **`hook`.** [`HookCommand.hook`](rule/hook.py) takes the optional argument `NAME`, a `HookName` with six hooks:
    `check-touched`, `format-edited`, `guard-git`, `guard-ownership`, `guard-role` and `sync-branches`. It also takes
    `--list`, `--tool` (`claude-code` by default, and `claude` is an alias of it) and `--mode` (`local` by default, or
    `ci`). It calls `HookFlow.answer` of [`module/rule/hook/flow.py`](../module/rule/hook/flow.py), whose code it hands
    to `_leave`. The AI coding tool sends its event on the standard input, and the hook reads it there. `--list` writes
    one line per hook, with its module and, for each tool of the `harness.yaml` of the folder, the event the tool sends
    for that hook, or `not available`. A tool without a status line gets one more line saying so, and the command exits
    `0`. The exit codes are `0` to allow the action and `2` to refuse or report, the messages going to the standard
    error. A guard refuses what it cannot read, and the other hooks allow it. A project whose settings switch the
    module of a hook off gets `0`. A name outside the catalogue is refused by Typer, and a missing name without `--list`
    raises `SEHookUnknownError`, which exits `2` too
    ([I-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md),
    [REQ-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
16. **`spec`.** [`SpecCommand`](spec/spec.py) registers a Typer group named `spec`, with the sub-commands `init`, `new`
    and `check`, each given one method of the class and ending with `_leave()`, and the sub-command `impact` and the
    groups `retro` and `change`, each registered by its own class:
    - `init`, with `--folder` (`docs/specs` when omitted) and `--yes`, calls `SpecFolder.init()` in
      [`module/spec/folder/`](../module/spec/folder/folder.py) with the roots, the version, the folder and the flag, and
      creates the specifications folder from the templates. It asks before it writes unless `--yes` is given or no
      terminal is attached
      ([UC-F4-01](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).
      Its exit codes are `0` (the folder is created, or there is nothing to do), `1` (a module that is off, a foreign
      file, a template error, a drifted file left unwritten, or a failed write) and `2` (a missing or invalid
      `harness.yaml`, an invalid folder, or a usage error);
    - `new`, with the argument `<kind>` and the options `--owner`, `--title`, `--batch`, `--folder` and `--variant`, calls
      `SpecPageCreation.new` in [`module/spec/page/`](../module/spec/page/creation.py) and prints each created page as
      `<ID> <path>`. A failed run writes no file and takes no ID. Its exit codes are `0`, `2` (an unknown kind, a
      malformed owner or an owner with no folder, a missing title, a bad batch file, an invalid folder, a screen with no
      graphical interface declared under `gui.interfaces`, or an unknown variant) and `1` (a
      module that is off, a page that already exists, a failed write, an unparsable Contents or navigation, an
      unreadable record or a lock timeout);
    - `check`, with `--folder` and `--format`, calls `SpecCheck.check()` in [`module/spec/check/`](../module/spec/check/check.py). It
      prints nothing for a clean folder, and one line per breach otherwise, as the module reports them
      ([UC-F4-03](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md),
      [S-F4-01](../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)).
      With `--format text|json` (`text` by default), it prints the breaches as lines, or one JSON object with
      `findings` and `questions`. No semantic check is built yet, so `spec check` asks nothing and `questions` is always
      `[]`; the clarification flow that asks in a terminal and never in `json` is in place, and the checks come with
      T3.33 to T3.36. A question never changes the exit code ([BR-F4-08](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
      Its exit codes are `0` (no breach), `1` (one breach or more, or a module that is off) and `2` (no usable
      `harness.yaml`, a folder that is missing or invalid, an unreadable page, or a format that is neither `text` nor `json`).
    - `impact`, with the arguments `ID...` (one or more) and the options `--format` (`text` by default, or
      `json`) and `--folder` (`docs/specs` when omitted), is registered by `SpecCommand.register()` through
      `SpecImpactCommand` in [`spec/impact.py`](spec/impact.py). It calls `SpecImpact.impact()` in
      [`module/spec/impact/`](../module/spec/impact/impact.py), prints the citing items sorted by kind, path and line, and
      only reads. Its exit codes are `0` (the list is printed, an empty one included), `1` (a module that is off or a
      record of IDs that cannot be read) and `2` (an ID that is not allocated, no usable `harness.yaml`, a folder that is
      missing or invalid, a page that is not UTF-8, or a usage error). The name and the options are Proposed in
      [UC-F4-10](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md);
    - `change`, registered by `SpecChangeCommand.register()` in [`spec/change.py`](spec/change.py), is a group of four
      sub-commands, each one method of the class, which calls one module of
      [`module/spec/change/`](../module/spec/change) and ends with `_leave()`. The group works only when
      `specs.change-format` is `delta`: with the key absent, no command changes, and a page is edited in place
      ([BR-F4-11](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md)):
      - `new`, with the argument `<ticket>` and the option `--folder`, creates the change folder of a ticket with its
        proposal, through `SpecChangeCreation` in [`module/spec/change/creation/`](../module/spec/change/creation/creation.py).
        Its exit codes are `0` (done, or nothing to do), `1` (the format is not `delta`, or a failed write) and `2` (a
        missing argument, a malformed ticket or no usable `harness.yaml`);
      - `check`, with the argument `<ticket>` and the option `--folder`, checks the proposal against the living pages,
        through `SpecChangeCheck` in [`module/spec/change/check/`](../module/spec/change/check/check.py). Its exit codes
        are `0` (no finding), `1` (the format is not `delta`, a problem or a finding) and `2` (a missing argument, a
        malformed ticket, a missing proposal or no usable `harness.yaml`);
      - `merge`, with the argument `<ticket>` and the options `--folder`, `--yes` and `--dry-run`, merges the proposal into
        the living pages, through `SpecChangeMerge` in [`module/spec/change/merge/`](../module/spec/change/merge/merge.py).
        It asks before it writes unless `--yes` is given, and `--dry-run` shows what would be written and writes nothing.
        Its exit codes are `0` (done, nothing to do, after a dry run, or the merge declined), `1` (the format is not
        `delta`, a problem, a changed living page, nobody to confirm, or a failed write) and `2` (a missing argument, a
        malformed ticket, a missing proposal or no usable `harness.yaml`);
      - `archive`, with the argument `<ticket>`, archives the merged proposal, through `SpecChangeArchive` in
        [`module/spec/change/archive/`](../module/spec/change/archive/archive.py). Its exit codes are `0` (done, or
        nothing to do), `1` (the format is not `delta`, or a failed write) and `2` (a missing argument, a malformed
        ticket, a missing proposal or no usable `harness.yaml`);
    - `gui`, registered by `SpecMockupsCommand.register()` in [`spec/mockups.py`](spec/mockups.py), is a group of one
      command, `mockups`. The command holds no logic: it calls `SpecMockups.mockups()` in
      [`module/spec/mockup/`](../module/spec/mockup/mockup.py) with the roots, the version, the folder and the options,
      and ends with `_leave()`. It draws one HTML mock-up per state of each screen page, in the folder of the mock-ups, and
      keeps the ones already written unless `--force` is given
      ([UC-F10-03](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md)).
      Its options are:
      - `--screen <ID>`, the only screen to draw, such as `S-F1-01`, every screen when omitted;
      - `--state <state>`, the only state to draw, every state when omitted;
      - `--persona <ID>`, the only persona to draw for, every persona when omitted;
      - `--interface <name>`, the only graphical interface to draw for, every one when omitted;
      - `--force`, to draw again the mock-ups already written;
      - `--format text|json`, the format of the report, `text` when omitted;
      - `--folder <path>`, the specifications folder, `docs/specs` when omitted.
      Its exit codes are `0` (every mock-up is written or kept, or the capability is off), `1` (a failed state, or sample
      data that looks like a real person's, as [BR-F10-06](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
      forbids) and `2` (no browser, no usable `harness.yaml`, or a usage error).
    - `generate`, registered by `SpecGenerateCommand.register()` in [`spec/generation/generate.py`](spec/generation/generate.py),
      is a command with no sub-command. The command holds no logic: it calls `SpecGeneration.generate()` in
      [`module/spec/generation/`](../module/spec/generation/generation.py) with the roots, the record and the folder, and
      ends with `_leave()`. It writes the specification pages from the confirmed interview record ([UC-F4-04](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md),
      [BR-F11-06](../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).
      Its options are:
      - `--from <record>`, the interview record, `docs/INTERVIEW.md` when omitted;
      - `--folder <path>`, the specifications folder, `docs/specs` when omitted.
      Its exit codes are `0` (the specifications are generated, or there is nothing to do), `1` (an agent failure, or a
      page still refused or failing the check) and `2` (a missing or unconfirmed record, or no AI tool). Nothing is
      written on exit code `2`.
    - `screenshots`, registered by `SpecMockupsCommand.register()` in the same group, is the second sub-command of `gui`. The
      command holds no logic: it calls `SpecScreenshots.screenshots()` in
      [`module/spec/screenshot/`](../module/spec/screenshot/screenshot.py) with the roots, the version, the folder and the
      options, and ends with `_leave()`. It takes one PNG per mock-up, device and theme, with a headless browser, and keeps
      the ones that are still fresh unless `--force` is given
      ([UC-F10-04](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)).
      - `--screen <ID>`, the only screen to take, such as `S-F1-01`, every screen when omitted;
      - `--device <name>`, the only device to take at, every device when omitted;
      - `--theme <name>`, the only theme to take in, every theme when omitted;
      - `--force`, to take again the screenshots already written;
      - `--format text|json`, the format of the report, `text` when omitted;
      Its exit codes are `0` (every screenshot is written or kept, not captured, or the capability is off), `1` (a failed
      screenshot) and `2` (no browser, no usable `harness.yaml`, or a usage error).
    - `check`, registered by `SpecGuiCheckCommand.register()` in the same group, is the third sub-command of `gui`. The
      command holds no logic: it calls `SpecFreshness.check()` in
      [`module/spec/freshness/`](../module/spec/freshness/freshness.py) with the roots, the version, the folder and the
      options, and ends with `_leave()`. It checks that every screen state has a fresh mock-up and a fresh screenshot, and
      reads only: it writes no file, starts no browser and makes no network call
      ([UC-F10-05](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)).
      - `--screen <ID>`, the only screen to check, such as `S-F1-01`, every screen when omitted;
      - `--changed --base <ref>`, the pages that changed since the Git reference, `--changed` needing `--base` and the reverse;
      - `--format text|json`, the format of the report, `text` when omitted;
      - `--folder <path>`, the specifications folder, `docs/specs` when omitted.
      Its exit codes are `0` (the check is clean, or the graphical interface is not declared), `1` (a finding fails the check)
      and `2` (the check cannot run: no usable `harness.yaml`, a missing folder, an unreadable page or base, or wrong options).
      A `NOTE` never changes the exit code.
    - `retro`, registered by `RetroCommand.register()` in [`spec/retro.py`](spec/retro.py), is a group of six
      sub-commands, each one method of the class, which calls the retro-specification modules of
      [`module/spec/`](../module/spec/README.md) and ends with `_leave()`:
      - `inventory`, with `--owner`, `--json` and `--folder`, lists the routes, models, jobs and other items found in the
        source files. Its exit codes are `0` and `2` (an unknown owner, a missing `harness.yaml` or a usage error);
      - `skeleton`, with the required `--owner` and `--folder`, writes the coverage page of an owner, with one empty row
        per inventory item. Its exit codes are `0` and `2` (a missing or unknown owner, or a missing `harness.yaml`);
      - `new`, with the argument `<kind>` and the options `--title`, `--owner`, `--facts` and `--folder`, creates a page
        drawn from the code with its next free ID, and prints `<ID> <path>`. Its exit codes are `0`, `1` (a failed
        write) and `2` (an unknown kind, a malformed owner or a usage error);
      - `check`, with `--owner`, `--summary` and `--folder`, checks that the coverage pages cover every item of the
        inventory. It prints nothing with no finding, else one `FAIL` line per finding, or one summary line per owner
        with `--summary`. Its exit codes are `0` (no finding), `1` (a finding) and `2` (an unknown owner or a check that
        could not run);
      - `gate`, with `--base`, `--folder` and the optional `<file>...` arguments, gates the code a change adds: code with
        no specification is a finding. The files are the ones the change adds when none is named. It runs through
        `asyncio.run()`. Its exit codes are `0` (no finding), `1` (code with no specification) and `2` (an unknown base
        or a gate that could not run);
      - `findings`, with the arguments `<journal>...` and the options `--date`, `--out` and `--folder`, collects the
        findings of the JSON journals of the agents of a run into one page. Its exit codes are `0`, `1` (a failed write)
        and `2` (an unreadable journal, an invalid date or a usage error).

      Their use cases are [UC-F4-05](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md),
      [UC-F4-06](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md) and
      [UC-F4-07](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md).

    The group holds no logic: the modules decide what is written, and the templates and the refusals are in them.
17. **`ticket`.** [`TicketCommand`](ticket/ticket.py) registers a Typer group named `ticket`, with the sub-commands
    `open`, `plan`, `run`, `fixup` and `diff`, which take the argument `ID`, such as `T1.01` (`fixup` also takes the paths
    `PATHS`), and `approve`, which takes the references `REFS`. Each sub-command
    calls one module, and `_leave()` ends the command with the code the module returns:
    - `open ID`, `open_ticket`, calls `TicketOpening` in [`module/ticket/opening/`](../module/ticket/opening/opening.py),
      which writes the `TICKET.md` of a ticket of the roadmap (UC-F5-01). Its coroutine `open_ticket` runs once with
      `asyncio.run`;
    - `plan ID`, `plan_ticket`, calls `TicketPlanning` in [`module/ticket/plan/`](../module/ticket/plan/planning.py),
      which writes the `PLAN.md` of the ticket as a task graph, awaiting approval (UC-F5-02). Its coroutine `plan` runs
      once with `asyncio.run`. The option `--workflow <pack>` names the workflow pack the ticket is planned with, such as
      `quick` or `thorough`; without it the pack is proposed and asked for in a terminal, as described in the business logic.
      The command class holds no logic: it only passes the option to `TicketGroupPlanning.plan`;
    - `run ID`, `run_ticket`, builds a `TicketRun` with `TicketRunFactory` in
      [`module/ticket/run/factory/`](../module/ticket/run/factory/factory.py), executes it with `asyncio.run` and leaves
      with its exit code. The run walks the waves of the approved plan, and its files are left uncommitted: nothing is
      committed, pushed or merged (UC-F5-04, FL-F5-02).

    The exit codes are:
    - `0`: the file is written, or it is already there (`open` and `plan`), or, for `run`, every task of the plan is
      integrated;
    - `1`: a failed check, a ticket the roadmap does not specify, an unreadable roadmap, or a plan that is missing,
      stale or not approved; for `run`, also a task that failed twice;
    - `2`: an unknown ticket, an invalid ID, a `harness.yaml` that cannot be used, the tickets module switched off, or a
      missing tool (a run in an empty folder: `ticket run T0.01` exits `2`).
    - `approve REFS`, `approve_tickets`, calls `TicketGroupApproval` with the references, and runs once with
      `asyncio.run`. A reference is a ticket (`T2.04`), an epic (`E2.1`) or a phase (`P2`), several separated by spaces; a ticket ID
      alone behaves as before. Resolving issue references of the project-management tool is not built yet (UC-F5-09).
      Every plan awaiting approval that passes its check is approved, and the person confirms first (UC-F5-09,
      BR-F5-08). An unknown reference exits `2`, and the engine names it and starts nothing.
    - `fixup ID PATHS... --subject TEXT [--dry-run]`, `fixup_ticket`, calls `TicketFixupFactory` in
      [`module/ticket/finish/fixup/`](../module/ticket/finish/fixup/factory/factory.py), which commits the named paths as
      one fix-up of a finished ticket on its open pull request and pushes it (UC-F5-13). The option `--subject` says what
      the fix-up fixes, and `--dry-run` says what would be committed, without committing or pushing it. It runs once with
      `asyncio.run` and leaves with the code of the fix-up. Only a person runs it: an agent is refused.
    - `diff ID`, `diff_ticket`, calls `TicketDiff` in [`module/ticket/push/diff/`](../module/ticket/push/diff/diff.py),
      which prints the diff of the own files of a ticket, to review before its push is approved (UC-F5-07). It runs once
      with `asyncio.run`, and changes no file.
    - `review ID --start` or `review ID --end`, `review_ticket`, calls `TicketReviewTimer.time` in
      [`module/ticket/timing/review/`](../module/ticket/timing/review/review.py) with the two flags, and runs once with
      `asyncio.run`. It starts or stops the timer of the person's code review (UC-F5-07), and `--end` writes the review
      time in the `PROGRESS.md` of the ticket. Its exit codes are `0` (the timer is started or stopped), `1` (a failed
      write) and `2` (a usage error, the module's usage code).
    - `status [REFS...] [--watch] [--stopped --run ID --reason TEXT]`, `status_tickets`, calls `TicketStatus.status` in
      [`module/ticket/progress/status/`](../module/ticket/progress/status/status.py) with the references, the flags and the
      run, and runs once with `asyncio.run`. Without `--watch` it prints the progress report of the runs once. With
      `--watch` it prints a report every interval until every run has ended, been stopped or been merged
      ([UC-F5-10](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md),
      [REQ-T06-29](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md)).
      `--stopped` records a run the person stopped by hand, with `--run` naming its ticket and `--reason` why, and `--run`
      and `--stopped` must come together. Its exit codes are `0` (the report is printed, or the stop is recorded), `1` (a
      failed run, under `--watch`) and `2` (a usage error, such as `--stopped` without `--run`).
18. **`board`.** [`BoardCommand`](board/board.py) registers a Typer group named `board`, with two sub-commands that
    `BranchesCommand` ([`board/branches.py`](board/branches.py)) registers on it. Each one calls one module, and
    `_leave()` ends the command with the code the module returns:
    - `branches`, `BranchesCommand.branches`, calls `BranchListing` in
      [`module/board/branch/listing/`](../module/board/branch/listing/listing.py), which prints the verdict of every
      branch, local and on the host, and runs once with `asyncio.run`;
    - `prune`, `BranchesCommand.prune`, calls `BranchPrune` in
      [`module/board/branch/prune/`](../module/board/branch/prune/prune.py) with the options `--dry-run`,
      `--rebase-live` and `--force`. It deletes the branches whose verdict allows it, after a backup bundle
      (UC-F6-05, BR-F6-04). With `--dry-run` it shows what would be deleted, writes no bundle and deletes nothing.
      With `--rebase-live` it rebases the live branches onto the base branch afterwards. `--force` changes no verdict:
      the main and the development branches are always refused (BR-F6-01). It runs once with `asyncio.run`.

    The exit codes are:
    - `0`: the listing is printed, or the prune is done, or nothing is to do;
    - `1`: a failed backup, a deletion or a rebase that failed, or `--force`;
    - `2`: a `harness.yaml` that cannot be used, or the board module switched off.

    `publish`, `PublishCommand.publish`, calls `BranchPublication` in
    [`module/board/publication/`](../module/board/publication/publication.py) with `--title` and `--body-file` when given.
    It pushes the current branch and opens or labels its automerge pull request, after refusing the long-lived and
    non-GitFlow branches (UC-F6-04, BR-F6-01). It runs once with `asyncio.run` and leaves with the code the module returns.

    `create`, `CreateCommand.create`, calls `BoardCreation` in
    [`module/board/board/creation/`](../module/board/board/creation/creation.py) with `--dry-run` when given. It creates
    the phases, epics and tickets the board lacks, each recorded in `.hscaffold/board.json` as it is made, so a second
    run creates nothing twice (UC-F6-01, BR-F6-05). It holds no logic and leaves with the code the module returns.
19. **`release`.** [`ReleaseCommand`](board/release.py) registers the top-level command `release`, with the optional
    `version` argument, `--dry-run` and the hidden `--local`. It calls `ReleaseFlow.release()` in
    [`module/board/release/`](../module/board/release/release.py) once, with `asyncio.run`, and leaves with the code the
    flow returns (UC-F6-06, FL-F6-02). It holds no logic.

### The status line

`status-line` is the command [`StatusLineCommand`](rule/status.py) calls `StatusLine.draw` of
[`module/rule/status/line.py`](../module/rule/status/line.py) with the current folder. It writes one line of three
segments, joined by two spaces: the branch (`branch <name>`, `detached` when HEAD has no branch, `none` when Git cannot
tell the repository), the tickets (`running <ids>` for each ticket whose journal has a task running or handed off, else
`running none`) and the board (`board <state> <count>` for each non-zero count, `board empty` when all are zero, or
`board unknown` when no count is known). Rich output puts an icon before each segment, and plain output does not.
The line reads only Git and the files of the Git common folder, never the network, and it does not read the standard
input. It always exits `0`: each failure is logged as a warning and shows as a word on the line
([REQ-T13-06](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)).

### The board schedule command

`hscaffold board schedule [--tool <id>] [--cloud]` is the sub-command `schedule` of the `board` group, registered by
[`ScheduleCommand`](board/schedule/schedule.py). It calls `BoardSchedule.show` of
[`module/board/schedule/`](../module/board/schedule/schedule.py) with the project's folder and holds no logic. It prints
one guide per chosen AI coding tool that names a scheduler, with the task, its folder, its schedule, its permission
prompts and its steps, and writes no file and calls no scheduler API (REQ-T13-12, UC-F6-08). `--tool` restricts the
guide to one tool by its id, and `--cloud` asks for a task that runs in the cloud, which is refused with the reason of
the catalogue. The command exits with `0` once the guides are printed, and with a failure when no tool names a scheduler
or `harness.yaml` cannot be used.

The root callback of the `hscaffold` application calls `ScheduledMark().apply()` before anything else, so a run that a
scheduler starts carries the agent mark ([`hscaffold.py`](hscaffold.py)). The mark is read from the environment, never
from a flag, and it only adds the agent mark to a run that does not carry one.

### The telemetry group

`hscaffold telemetry on` and `hscaffold telemetry off` turn the opt-in telemetry of the project on or off
([REQ-T01-08](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](../../../docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)). It is off by default, so no command sends anything until the
person turns it on. Both commands call the consent flow of [`module/telemetry/`](../module/telemetry/README.md).
`on` first prints every field it would send, with an example, and asks for a confirmation.

`HscaffoldCommand.main` runs every command through `Telemetry.guard`, which queues the command's event and
delivers the queued ones when the project opted in. It calls `ErrorReport.guard` inside, so neither the output
nor the exit code of a command changes because of the telemetry.

The exit codes of `telemetry on` and `telemetry off`, from the errors of the consent flow:
- `0`: telemetry is turned on after the person confirms, or turned off, with the queued events deleted;
- `1`: another process holds the telemetry record (`SETelemetryBusyError`);
- `2`: the project is missing (`SETelemetryProjectMissingError`), or nobody can answer the confirmation
  (`SETelemetryUnattendedError`).

### The qa group

`hscaffold qa personas` draws the personas of the product from its specifications, with the read-only agent of
[`module/qa/`](../module/qa/README.md) ([UC-F8-01](../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md),
[BR-F8-01](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)).
`QaCommand` registers the group, and `QaPersonasCommand` holds no logic: it calls `PersonaFlow`. `--dry-run` prints the
table and writes nothing. The command name is Proposed, as the module's README says.

The exit codes of `qa personas`, from the errors of the flow:
- `0`: the personas are written or unchanged, or a dry run ends with every record accepted;
- `1`: the module `qa` is off in `harness.yaml`, or a record was refused;
- `2`: `harness.yaml` is missing or invalid, or the usage is wrong.

`hscaffold qa doctor` checks that the isolated runner keeps its promises, before any run starts
([UC-F8-03](../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)):
the egress allowlist, the spec canary and the container runtime. `QaDoctorCommand` holds no logic: it calls `QaDoctor`
with the allowlist of `--allowlist <file>`, or the shipped allowlist when the option is omitted, and `QaDoctor` runs the
three checks with the settings of the `qa-runner` section of [`conf/`](../conf/README.md). The isolation controls are
those of [BR-F8-04](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md),
which no run can start without.

The exit codes of `qa doctor`, from the result of the three checks:
- `0`: the three isolation checks pass;
- `1`: one of the checks fails.

`hscaffold qa replay <fingerprint>` replays one reported bug, or `hscaffold qa replay --item <ref>` names it by its filed
item. `QaReplayCommand` holds no logic: it calls `QaReplay`, which plays the stored script of the finding once and prints
its result. The exit codes of `qa replay`: `0` when the bug is not reproduced on this build, `1` when it is reproduced or
the replay fails, and `2` for neither or both of a fingerprint and `--item`, or a missing `--local`: a replay cannot run in the isolated
runner yet, so `--local` plays the script on this machine, with a warning. The commands of the group are described in
[`qa/README.md`](qa/README.md) ([UC-F8-06](../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md)).

### The company group

`hscaffold company update` takes a newer version of the company configuration that `harness.yaml` extends
([REQ-T01-13](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)).
It shows the changed keys and override files and writes only once the person confirms. `--rollback` goes back to the
previous pin. The command name is Proposed. [`CompanyCommand`](lifecycle/company/company.py) holds no logic: it runs
`CompanyUpdate.update` of [`module/lifecycle/company/update/`](../module/lifecycle/company/update/update.py) once with
`asyncio.run`, and leaves with the code it returns.

### The workflow group

`hscaffold workflow` manages the workflow packs and the model catalogues of the project, in
[`workflow.py`](workflow.py). Its command names and options are Proposed in
[UC-F3-08](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)
and in [D43](../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), so they may change
before the roadmap settles them. `WorkflowCommand` registers the group with its four commands, and each command holds
no logic: it builds the module's class with the roots of the current folder and the home folder, and leaves with the
exit code the module returns.

- `workflow update [--dry-run] [--yes] [--rollback PACK]` calls `WorkflowUpdate.update` of
  [`module/lifecycle/workflow/update/`](../module/lifecycle/workflow/update/update.py), with `asyncio.run`. It updates
  the pinned workflow packs and model catalogues after a preview. `--dry-run` shows the preview and writes nothing.
  `--rollback PACK` returns one pack to its previous pin, after a preview.
- `workflow new [--from default] [--name NAME] [--copy] [--yes]` calls `CustomWorkflow.new` of
  [`module/lifecycle/workflow/custom/`](../module/lifecycle/workflow/custom/custom.py). It writes an extension of a
  shipped pack, named by `--from` (`default` when omitted), into the project, under `--name` (the shipped name when
  omitted). The extension is written at the installed version and holds no change yet: the person adds only their
  changes to that base, and the engine applies them on top of it
  ([REQ-T06-26](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md),
  [UC-F3-08](../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)).
  `--copy` (Proposed) writes the whole copy of the pack instead, which does not receive the later improvements of its
  base, as before.
- `workflow check [NAME]` calls `CustomWorkflow.check` with the pack `NAME` (`default` when omitted), and checks that
  the pack is valid.
- `workflow explain [NAME]` calls `CustomWorkflow.explain` with the pack `NAME` (`default` when omitted), and draws its
  steps as a Mermaid diagram.

The exit codes of the four commands, from the flow they call:
- `0`: the command ends with its work done, or with nothing to write;
- `1`: the command needs a confirmation and has no terminal to ask it on, and `--yes` is not given, or the command fails;
- `2`: the usage is wrong.

### The classes of the folder

| Class | File | Base | Public methods |
| --- | --- | --- | --- |
| `HscaffoldCommand` | [`hscaffold.py`](hscaffold.py) | None | `application()` builds the Typer application, `main()` is the console script (static) |
| `LifecycleCommand` | [`lifecycle/lifecycle.py`](lifecycle/lifecycle.py) | `ABC` | `callback()` (abstract) gives the method Typer runs, `register(app)` adds it to the application |
| `UpgradeCommand` | [`lifecycle/upgrade.py`](lifecycle/upgrade.py) | `LifecycleCommand` | `upgrade(ctx, scope, dry_run, assume_yes)` |
| `UninstallCommand` | [`lifecycle/uninstall.py`](lifecycle/uninstall.py) | `LifecycleCommand` | `uninstall(ctx, scope, dry_run, assume_yes, purge_overrides)` |
| `DoctorCommand` | [`lifecycle/doctor.py`](lifecycle/doctor.py) | `LifecycleCommand` | `doctor(ctx, scope, drift_only)` |
| `WhoamiCommand` | [`whoami.py`](whoami.py) | `LifecycleCommand` | `callback()` gives the method Typer runs, `whoami(ctx, handle)` |
| `CompanyCommand` | [`lifecycle/company/company.py`](lifecycle/company/company.py) | `LifecycleCommand` | `callback()`, `register(app)`, which adds the group `company`, `update(ctx, rollback)` |
| `ClaimCommand` | [`claim.py`](claim.py) | `LifecycleCommand` | `callback()`, `register(app)`, which adds the group `claim`, `take(ctx, tickets, take_over)`, `handover(ctx, ticket, to)`, `release(ctx, ticket)`, `idle(ctx)` |
| `TelemetryCommand` | [`telemetry/telemetry.py`](telemetry/telemetry.py) | none | `register(app)`, `turn_on()`, `turn_off()` |
| `InitCommand` | [`setup/init.py`](setup/init.py) | `LifecycleCommand` | `init(ctx, folder, config)` |
| `InterviewCommand` | [`setup/interview.py`](setup/interview.py) | `LifecycleCommand` | `interview(ctx, tool, report, resume, review, topic)` |
| `RuleCommand` | [`rule/rule.py`](rule/rule.py) | `LifecycleCommand` | `register(app)`, `new(...)`, `enforce(...)`, `check(ctx, only)`, `budget(ctx)`, `add(ctx, draft, yes)` |
| `RulePackCommand` | [`rule/pack.py`](rule/pack.py) | `LifecycleCommand` | `register(app)`, `add(ctx, source, version, yes)`, `off(ctx, rule, reason)`, `update(ctx, name, version, yes)`, `remove(ctx, name, yes)` |
| `HookCommand` | [`rule/hook.py`](rule/hook.py) | `LifecycleCommand` | `hook(ctx, name, show_list, tool, mode)` |
| `StatusLineCommand` | [`rule/status.py`](rule/status.py) | `LifecycleCommand` | `status_line(ctx)` |
| `CredentialsCommand` | [`credential/credential.py`](credential/credential.py) | None | `register(app)`, `set_credential(name)`, `show_credential(name)`, `remove_credential(name)` |
| `SpecCommand` | [`spec/spec.py`](spec/spec.py) | `LifecycleCommand` | `register(app)`, `init(...)`, `new(...)`, `check(ctx, folder)` |
| `SpecImpactCommand` | [`spec/impact.py`](spec/impact.py) | `LifecycleCommand` | `callback()`, `impact(ctx, spec_ids, output_format, folder)` |
| `SpecGenerateCommand` | [`spec/generation/generate.py`](spec/generation/generate.py) | `LifecycleCommand` | `callback()`, `register(app)`, `generate(ctx, record, folder)` |
| `SpecMockupsCommand` | [`spec/mockups.py`](spec/mockups.py) | `LifecycleCommand` | `callback()`, `register(app)`, which adds the group `gui`, and `mockups(ctx, screen, state, persona, interface, force, report_format, folder)` |
| `SpecScreenshotsCommand` | [`spec/gui/screenshots.py`](spec/gui/screenshots.py) | `LifecycleCommand` | `callback()`, `register(app)`, which adds `screenshots` to the group `gui`, and `screenshots(ctx, screen, device, theme, force, report_format, folder)` |
| `SpecGuiCheckCommand` | [`spec/gui/check.py`](spec/gui/check.py) | `LifecycleCommand` | `callback()`, `register(app)`, which adds `check` to the group `gui`, and `check(ctx, screen, changed, base, report_format, folder)` |
| `TicketCommand` | [`ticket/ticket.py`](ticket/ticket.py) | `LifecycleCommand` | `register(app)`, `open_ticket(ctx, ticket_id)`, `plan_ticket(ctx, ticket_id)`, `run_ticket(ctx, ticket_id)`, `fixup_ticket(ctx, ticket_id, paths, subject, dry_run)`, `diff_ticket(ctx, ticket_id)`, `review_ticket(ctx, ticket_id, start, end)`, `status_tickets(ctx, refs, watch, stopped, run, reason)` |
| `BoardCommand` | [`board/board.py`](board/board.py) | `LifecycleCommand` | `callback()`, `register(app)`, which adds the group `board` |
| `BranchesCommand` | [`board/branches.py`](board/branches.py) | `LifecycleCommand` | `callback()`, `register(app)`, `branches(ctx)`, `prune(ctx, dry_run, rebase_live, force)` |
| `CreateCommand` | [`board/create.py`](board/create.py) | `LifecycleCommand` | `callback()`, `register(app)`, `create(ctx, dry_run)` |
| `PublishCommand` | [`board/publish.py`](board/publish.py) | `LifecycleCommand` | `callback()`, `register(app)`, `publish(ctx, title, body_file)` |
| `ReleaseCommand` | [`board/release.py`](board/release.py) | `LifecycleCommand` | `callback()`, `register(app)`, `release(ctx, version, dry_run, local)` |
| `QaCommand` | [`qa/qa.py`](qa/qa.py) | None | `register(app)`, which adds the group `qa` with its sub-commands |
| `QaPersonasCommand` | [`qa/personas.py`](qa/personas.py) | `LifecycleCommand` | `callback()`, `personas(ctx, dry_run)` |
| `QaDoctorCommand` | [`qa/doctor.py`](qa/doctor.py) | `LifecycleCommand` | `callback()`, `doctor(ctx, allowlist)` |
| `QaReplayCommand` | [`qa/replay.py`](qa/replay.py) | `LifecycleCommand` | `callback()`, `replay(ctx, fingerprint, item, target, build, local)` |
| `WorkflowCommand` | [`workflow.py`](workflow.py) | `LifecycleCommand` | `callback()`, `register(app)`, which adds the group `workflow`, `update(ctx, dry_run, yes, rollback)`, `new(ctx, source, name, copy, yes)`, `check(ctx, name)`, `explain(ctx, name)` |

Every class keeps its help texts as `ClassVar` constants (`NAME`, `HELP` and one `*_HELP` per option), so that a test
can read them, and takes its logger as its last constructor argument.

## 🕸️ Code graph

![graphify graph of commands](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `LifecycleCommand` (28 edges), the base of
the lifecycle commands, `HscaffoldCommand` (21), which registers the application, `RuleCommand` (13), the rule group,
`RetroCommand` (13), the retro group, `SpecCommand` (13), the specification group, `RulePackCommand` (11), the rule pack
group, `SpecChangeCommand` (11), the change group, `TicketCommand` (10), the ticket group, `BranchesCommand` (9), the
branches command, and `BoardCommand` (8), the board group.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command
```

## 📁 Structure

```text
src/hscaffold/command/
├── .graphify/         # The code graph of this folder, drawn by readmes.py
├── README.md          # This page
├── __init__.py        # Makes the folder a package
├── hscaffold.py       # HscaffoldCommand: the Typer application, its root callback, its commands and the console-script entry
├── whoami.py          # WhoamiCommand: the whoami command, with --set, calling Whoami
├── claim.py           # ClaimCommand: the claim group, with take, handover, release and idle, calling TicketClaim
├── workflow.py        # WorkflowCommand: the workflow group, with update, new, check and explain, calling WorkflowUpdate and CustomWorkflow
├── board/             # The board group
│   ├── __init__.py    # Makes the folder a package
│   ├── board.py       # BoardCommand: the board group, which registers branches, prune and create
│   ├── branches.py    # BranchesCommand: the branches and prune commands, with --dry-run, --rebase-live and --force
│   ├── create.py      # CreateCommand: the create command, with --dry-run, which creates the board of the roadmap
│   ├── publish.py     # PublishCommand: the publish command, with --title and --body-file, which opens the automerge pull request
│   ├── show/          # ShowCommand: the bare board command, with --team, --person, --sync, --phase, --plain and --json
│   └── release.py     # ReleaseCommand: the top-level release command, with --dry-run and the hidden --local
├── adoption/          # The adopt command
│   ├── __init__.py    # Makes the folder a package
│   └── adopt.py       # AdoptCommand: the adopt command, with --scan-only, --from, --tickets, --yes and --dry-run, calling AdoptFlow
├── credential/        # The credentials group
│   ├── __init__.py    # Makes the folder a package
│   └── credential.py  # CredentialsCommand: the credentials group, with set, show and remove, and a hidden token prompt
├── lifecycle/         # The upgrade, doctor and uninstall commands, and their base
│   ├── __init__.py    # Makes the folder a package
│   ├── company/       # CompanyCommand: the company group, with update and --rollback, calling CompanyUpdate
│   ├── doctor.py      # DoctorCommand: the doctor command, with --scope and --drift-only
│   ├── lifecycle.py   # LifecycleCommand: the base of every command class, with its roots, its exit and its registration
│   ├── uninstall.py   # UninstallCommand: the uninstall command, with --scope, --dry-run, --yes and --purge-overrides
│   └── upgrade.py     # UpgradeCommand: the upgrade command, with --scope, --dry-run and --yes
├── qa/                # The qa group, with the personas, doctor and replay commands
│   ├── __init__.py    # Makes the folder a package
│   ├── doctor.py      # QaDoctorCommand: the doctor command, with --allowlist, calling QaDoctor
│   ├── personas.py    # QaPersonasCommand: the personas command, with --dry-run, calling PersonaFlow
│   ├── qa.py          # QaCommand: the qa group, which registers personas, doctor and replay
│   ├── replay.py      # QaReplayCommand: the replay command, with --item, --target, --build and --local, calling QaReplay
│   └── README.md      # The qa group, with its exit codes and the mermaid diagram of its commands
├── rule/              # The rule group, its rule pack group, the hook and Git hook commands
│   ├── __init__.py    # Makes the folder a package
│   ├── hook.py        # HookCommand: the hook command, with NAME, --list, --tool and --mode, calling HookFlow
│   ├── lesson.py      # RuleLessonCommand: the lesson group, with add, update and list --open, calling LessonLog
│   ├── pack.py        # RulePackCommand: the rule pack group, with add, off, update and remove
│   ├── git/           # The git-hook command
│   │   ├── __init__.py    # Makes the folder a package
│   │   └── git.py         # GitHookCommand: the git-hook command, with NAME, calling GitHookFlow.answer
│   ├── rule.py        # RuleCommand: the rule group, with new, enforce, check, budget and add
│   └── status.py      # StatusLineCommand: the status-line command, calling StatusLine for the branch, the tickets and the board
├── setup/             # The init and interview commands
│   ├── __init__.py    # Makes the folder a package
│   ├── init.py        # InitCommand: the init command, with the optional FOLDER argument and --config
│   └── interview.py   # InterviewCommand: the interview command, with --tool, --report, --resume, --review and --topic
├── spec/              # The spec group
│   ├── __init__.py    # Makes the folder a package
│   ├── change.py      # SpecChangeCommand: the change group, with new, check, merge and archive, calling the change modules
│   ├── generation/    # The generate command
│   │   ├── __init__.py    # Makes the folder a package
│   │   └── generate.py    # SpecGenerateCommand: the generate command, with --from and --folder, calling SpecGeneration
│   ├── impact.py      # SpecImpactCommand: the impact sub-command, with --format and --folder, calling SpecImpact
│   ├── gui/           # The screenshots sub-command of the gui group
│   │   ├── __init__.py      # Makes the folder a package
│   │   └── screenshots.py   # SpecScreenshotsCommand: the screenshots command, with --screen, --device, --theme, --force, --format and --folder, calling SpecScreenshots
│   │   └── check.py         # SpecGuiCheckCommand: the check command, with --screen, --changed, --base, --format and --folder, calling SpecFreshness
│   ├── mockups.py     # SpecMockupsCommand: the gui group, with mockups and its options, calling SpecMockups
│   ├── retro.py       # RetroCommand: the retro group, with inventory, skeleton, new, check, gate and findings
│   └── spec.py        # SpecCommand: the spec group, with init, new and check, calling the specifications modules
├── telemetry/         # The telemetry group
│   ├── __init__.py    # Makes the folder a package
│   └── telemetry.py   # TelemetryCommand: the telemetry group, with on and off
└── ticket/            # The ticket group
    ├── __init__.py    # Makes the folder a package
    └── ticket.py      # TicketCommand: the ticket group, with open, plan, run, fixup, diff, review, status and setup, calling the ticket modules
```

## 🚀 Usage

After `uv sync`, from the repository root:

```bash
uv run hscaffold --version
uv run hscaffold --help
uv run hscaffold adopt --scan-only
uv run hscaffold adopt --from bmad
uv run hscaffold adopt --tickets --dry-run
uv run hscaffold adopt --yes --dry-run
uv run hscaffold upgrade --scope project --dry-run
uv run hscaffold uninstall --scope global --yes --purge-overrides
uv run hscaffold doctor --drift-only
uv run hscaffold whoami
uv run hscaffold whoami --set ben
uv run hscaffold company update
uv run hscaffold company update --rollback
uv run hscaffold telemetry on
uv run hscaffold telemetry off
uv run hscaffold qa personas
uv run hscaffold qa personas --dry-run
uv run hscaffold qa doctor
uv run hscaffold qa doctor --allowlist ./egress-allowlist.txt
uv run hscaffold qa replay bug-5c0d2f19a7e3b641 --local
uv run hscaffold qa replay --item <reference> --local
uv run hscaffold workflow update --dry-run
uv run hscaffold workflow update --yes
uv run hscaffold workflow update --rollback <pack>
uv run hscaffold workflow new --from default --name team --yes
uv run hscaffold workflow check default
uv run hscaffold workflow explain default
uv run hscaffold init ./my-project
uv run hscaffold init --config harness.yaml
uv run hscaffold interview --tool claude-code
uv run hscaffold interview --report
uv run hscaffold interview --resume
uv run hscaffold interview --review
uv run hscaffold interview --topic FT-09
uv run hscaffold rule budget
uv run hscaffold rule add rule-draft.yaml
uv run hscaffold rule add rule-draft.yaml --yes
uv run hscaffold rule pack add ./team-rules
uv run hscaffold rule pack add ./team-rules --version 1.2.0 --yes
uv run hscaffold rule pack off PY-3 --reason "generated code"
uv run hscaffold rule pack update team-rules --version 1.3.0
uv run hscaffold rule pack remove team-rules --yes
uv run hscaffold spec init
uv run hscaffold spec init --folder docs/specs --yes
uv run hscaffold spec new br --owner F4 --title "Retry a failed write"
uv run hscaffold spec new --batch pages.json
uv run hscaffold spec new s --owner F6 --title "Customer list" --variant list
uv run hscaffold spec check
uv run hscaffold spec check --folder docs/specs
uv run hscaffold spec check --format json
uv run hscaffold spec impact BR-F4-08
uv run hscaffold spec impact BR-F4-08 UC-F4-10
uv run hscaffold spec impact BR-F4-08 --format json
uv run hscaffold spec change new T3.37
uv run hscaffold spec change check T3.37
uv run hscaffold spec change merge T3.37 --dry-run
uv run hscaffold spec change archive T3.37
uv run hscaffold spec retro inventory --json
uv run hscaffold spec retro skeleton --owner F4
uv run hscaffold spec retro new uc --owner F4 --title "Retry a failed write" --facts facts.json
uv run hscaffold spec retro check --summary
uv run hscaffold spec retro gate --base develop
uv run hscaffold spec retro findings journal-1.json journal-2.json --date 2026-12-18
uv run hscaffold spec gui mockups
uv run hscaffold spec gui mockups --screen S-F1-01 --format json
uv run hscaffold spec generate --from docs/INTERVIEW.md --folder docs/specs
uv run hscaffold credentials set github
uv run hscaffold credentials show github
uv run hscaffold credentials remove github
uv run hscaffold ticket open T5.06
uv run hscaffold ticket plan T5.06
uv run hscaffold ticket plan T5.06 --workflow quick
uv run hscaffold ticket run T5.06
uv run hscaffold ticket approve E1.1
uv run hscaffold ticket diff T5.06
uv run hscaffold ticket review T5.06 --start
uv run hscaffold ticket review T5.06 --end
uv run hscaffold ticket status
uv run hscaffold ticket status T5.06 --watch
uv run hscaffold ticket status --stopped --run T5.06 --reason "Out of budget"
uv run hscaffold ticket fixup T5.06 src/a.py --subject "Fix the import" --dry-run
uv run hscaffold board branches
uv run hscaffold board prune --dry-run
uv run hscaffold board prune --rebase-live
uv run hscaffold board create --dry-run
uv run hscaffold board create
uv run hscaffold board publish --title "Add the publish command"
uv run hscaffold board --team
uv run hscaffold board --team --person ana --json
HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version
uv run hscaffold hook --list
uv run hscaffold hook format-edited --tool claude-code --mode local
uv run hscaffold hook check-touched --tool claude-code --mode ci
uv run hscaffold status-line
```

`hook <name>` runs one hook of the catalogue, and the name is one of its six hooks: `check-touched`, `format-edited`,
`guard-git`, `guard-ownership`, `guard-role` or `sync-branches`. An unknown name is refused.
The AI coding tool sends its event on the standard input, and the hook reads it there, so the command needs no file
argument. `--tool` names the tool that sends the event (`claude-code` by default), and `--mode` is `local` (the default) or
`ci`. `--list` prints each hook with its module, and each tool of the `harness.yaml` with the event it sends, then
exits. The exit codes are `0` to allow the action, and `2` to refuse or report, or for an unknown hook. A message is
written on the standard error. `status-line` prints the status line of the folder and always exits `0`.
The command holds no logic: `HookCommand` reads its options and calls `HookFlow.answer` of
[`module/rule/hook/flow.py`](../module/rule/hook/flow.py), which runs the hook, and the exit code is the one of that flow
([I-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)).
Because the hook is the `hscaffold` binary and no shell script, it runs the same on Windows, macOS and Linux
([NFR-PLAT-01](../../../docs/specs/05-non-functional/platforms.md)).

`git-hook <name>` answers a Git hook of the project, `pre-commit` or `pre-push`, and any other name is refused. Git
calls it through the shim that `hscaffold ticket setup` writes in `.githooks/`, and each shim runs `hscaffold git-hook`,
so the hooks run the same on every platform. The arguments Git gives the hook are accepted and not read. The command holds
no logic: `GitHookCommand` calls `GitHookFlow.answer` of
[`module/rule/hook/git/flow/flow.py`](../module/rule/hook/git/flow/flow.py), and the exit code is the one of that flow
([BR-F6-01](../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md):
`pre-commit` refuses a commit on a long-lived branch and otherwise formats the staged files, and `pre-push` refuses a push
that changes or deletes a long-lived branch, since the main and development branches of `harness.yaml` (`main` and
`develop` by default) change only through pull requests).

`ticket setup` turns on the Git hooks of the clone. `TicketCommand.setup_clone` calls `GitHookFlow.setup`, which writes the
two shims of [`rule/hook/`](../conf/templates/rule/hook/), `pre-commit` and `pre-push`, in the `.githooks/` folder, sets them
executable, and points `core.hooksPath` at that folder. It prints the written paths and exits `0`. It needs no question,
and running it again writes the same files
([REQ-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).

`rule add DRAFT [--yes]` saves a drafted rule, read from the YAML file `DRAFT`. It proves the draft on its examples in a
temporary folder, then prints the preview of the files it would write and asks `Save the rule?`. Nothing is written
before the answer. `--yes` saves without asking, and only a person may pass it: an agent that passes it is refused. When
no terminal is attached and `--yes` is not given, it writes nothing and tells the person to run it with `--yes`. On
success it prints the saved ID and the command that gives the rule to the tools, and exits with `0`. It exits with `1`
when the rule does not prove itself, the person declines, there is no terminal to ask, a saved rule has a finding, or
an agent passes `--yes`, and with `2` when the draft cannot be read (the usage code). A rule that cannot be saved whole
leaves every file as it was.

`rule lesson` groups three commands that keep the lessons of the harness on its lessons page, the file `rules.lessons-file`
(`docs/tickets/LESSONS.md` by default), whose head is the template `templates/rule/lesson-page.md`. The command is the only
writer of that page ([REQ-T07-12](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md)).
`RuleLessonCommand` holds no logic and calls `LessonLog` of [`module/rule/lesson/lesson.py`](../module/rule/lesson/lesson.py),
which reads and writes the page with `LessonPageFile` of [`module/rule/lesson/page/page.py`](../module/rule/lesson/page/page.py)
and checks the proof of a closed lesson with `LessonProof` of [`module/rule/lesson/proof/proof.py`](../module/rule/lesson/proof/proof.py).
`LessonCheck` of [`module/rule/lesson/check/check.py`](../module/rule/lesson/check/check.py) runs only in `rule check`:

| Command | Writes | Exit code |
| --- | --- | --- |
| `add TITLE [--seen S] [--what W] [--cause C]` | A new lesson, open, with the next free ID (such as `L-01`). Its title is the one line the person gives | `0` on success; `2` on a usage error |
| `update ID [--status S] [--fix F] [--test P] [--rule R]` | The change of one lesson. Its status is one of the four of the lessons page: open, worked around, closed or by design. A lesson is closed only with its fix, a test that fails without it and the rule that lists that test | `0` on success; `1` when the lesson is closed without its proof; `2` on a usage error |
| `list [--open]` | Nothing. It prints the lessons, or only those that are not closed | `0` on success; `2` on a usage error |

`rule lesson` is the only writer of the lessons page, so the ID of a lesson never changes and no lesson is closed by hand.
`rule check` refuses a page in another shape, and a lesson cited that the page does not hold. The page is checked by its
icons too, with [`PageIconCheck`](../module/rule/icon/icon.py), and the lessons check of `rule check` runs on it
([TKT-22](../../../docs/harness/rules/tkt-22.md)).

`rule pack` groups four commands that choose the rule packs of a project ([UC-F7-09](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md)).
`RulePackCommand` holds no logic and calls the modules of [`module/rule/pack/`](../module/rule/pack/install/install.py):

| Command | Asks | Writes | Exit code |
| --- | --- | --- | --- |
| `add SOURCE [--version V] [--yes]` | The approval of the preview, unless `--yes`. For an unsigned pack, the person types its name first | The pin in `harness.yaml` and the lock, the pack's rules as warnings with their backlogs, and their pages and index entries. Nothing is written before the approval | `0` when the pack is added or the person declines; `1` when nothing is written for want of an answer, and for a rule that does not prove itself, or a rule ID already taken; `2` when a pack of that name exists, or the source holds a pack of another name |
| `off RULE [--reason R]` | The reason, typed when `--reason` is not given or is blank | The rule's page, entry and enforcer are removed together, and the reason is recorded in the pack's data. A rule already off is left as it is | `0` when the rule is off or was already off; `1` when no reason is given; `2` when no pack of the project has the rule |
| `update NAME [--version V] [--yes]` | The approval of the preview, unless `--yes` | The new version, pinned in `harness.yaml` and the lock, with its rules written as warnings. Nothing changes when the pack is already at that version | `0` when the pack is updated, is already at the version, or the person declines; `1` when nothing is written for want of an answer; `2` when no pack of that name came from a Git source |
| `remove NAME [--yes]` | The approval, unless `--yes`. The rules that leave are listed first | Its rules, pages, enforcers, entry and stored copy leave together. A failure gives every file back | `0` when the pack is removed or the person declines; `1` when nobody can answer; `2` when no pack of that name was added, or it is a language's |

`--yes` is for a person only. The enforcers of an unsigned pack never run before the person has typed the pack's name,
with `--yes` or not. The errors the modules raise are turned into their exit code by `ErrorReport`, and no command
changes the severity of a rule of the project.

`spec init` creates the specifications folder, `docs/specs` when `--folder` is omitted, and asks before it writes unless
`--yes` is given or no terminal is attached. When a graphical interface is declared under `gui.interfaces`, it also installs
the GUI templates of the mock-ups and screenshots ([UC-F10-02](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)). Its exit codes are `0` when the folder is created or nothing is to do, `1` for a failed or refused
write, and `2` for a missing or invalid `harness.yaml`, an invalid folder or a usage error.

`spec new <kind> --owner <owner> --title "<title>" [--batch <file.json>] [--folder <path>]` creates one page of the kind
`<kind>` (`uc`, `fl`, `br`, `e`, `s`, `req`, `i`, `d` or `q`) under its owner, `F<n>` or `T<nn>`, with the next free ID of
that kind and owner. `--owner` is omitted for `d` and `q`. `--batch` names a JSON file of one object per page (kind, owner,
title), relative to the project root, and takes no `<kind>` or `--title`. `--folder` names the specifications folder,
`docs/specs` when omitted. `--variant list` makes a list view of a screen page, `s`, and needs a graphical interface declared
under `gui.interfaces`, as only a project with a graphical interface has mock-ups and screenshots
([BR-F10-01](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)),
and the screen and its states are specified as in [UC-F10-02](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md).
On success it prints one line per page, `<ID> <path>`, the path relative to the project root
with `/` separators, and exits with `0`. Its exit codes are `2` for an unknown kind, an invalid owner or a missing owner
folder, a missing title, a bad batch file, an invalid folder, a screen with no graphical interface declared under
`gui.interfaces`, or an unknown variant, and `1` for a module that is off, a page that already exists, a failed write, a
README or navigation that cannot be read or parsed, an unreadable record or a timed-out ID lock. A failed run writes no
file and takes no ID.

`spec check [--folder <path>] [--format text|json]` checks the pages of the specifications folder, `docs/specs` when
`--folder` is omitted. It writes no file. The option `--format` takes one of two values: `text`, the default, prints each
breach as one line, `FAIL  <page>  line <line>  <check>  <message>`, and a clean folder prints nothing; `json` prints one
object, `{"findings": [...], "questions": [...]}`, and nothing else. The semantic checks of wording, glossary, drift,
contradiction and measurability are not built yet (T3.33 to T3.36), so today `spec check` raises no clarification question
and `questions` is always `[]`. Once they are, they ask in `text` only, in a terminal, and print as warnings when there is
no terminal; in `json` they are a list apart from the findings, and the command asks nothing
([UC-F4-03](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md),
[S-F4-02](../../../docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md)). A question
never changes the exit code, and the checks never change a page ([BR-F4-08](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
Its exit codes are `0` with no breach, `1` with one breach or more or a module that is off, and `2` when the check cannot
run: no usable `harness.yaml`, a folder that is missing or invalid, a page that cannot be read as UTF-8, or a format that
is neither `text` nor `json`.

`spec impact <ID>... [--folder <path>] [--format text|json]` lists what cites one or several IDs: every page, ticket, task,
test and file, with the line of each citation, grouped by kind. `spec impact BR-F4-08` prints one line per citation, `<path>  line <line>  <kind>  <ids>`,
and `spec impact BR-F4-08 UC-F4-10` prints the union of both. `--format json` prints an array of objects with the keys
`kind`, `path`, `line`, `ids` and `task` instead. Nothing cites the IDs when no line matches, so the command prints
`Nothing cites <ids>.` and exits `0`. It writes no file. The name and the options are Proposed in
[UC-F4-10](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md). Its exit
codes are `0`, `1` and `2`, as step 15 of [How it works](#️-how-it-works) lists them.

`spec change` proposes a change to the specifications as a delta, in the change folder of a ticket, and works only when
`specs.change-format` is `delta`. With that key absent, no `spec change` command changes anything, and a page is edited in
place ([BR-F4-11](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md)). Each sub-command takes the argument `<ticket>`, such as `T3.37`, and `new`, `check` and `merge`
take `--folder <path>`, `docs/specs` when omitted. `new` creates the change folder with its proposal, `check` checks the
proposal against the living pages, `merge` merges it into them, and `archive` archives the merged proposal. `merge` asks
before it writes unless `--yes` is given, and `--dry-run` shows what it would write and writes nothing. The exit codes are
`0` when the command is done, has nothing to do, or is a dry run or a declined merge; `1` for a format that is not `delta`,
a finding, a changed living page, nobody to confirm or a failed write; and `2` for a missing argument, a malformed ticket,
a missing proposal or no usable `harness.yaml`. The use case is [UC-F4-11](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md).

`spec retro` specifies code that already exists, from the code itself. Its six sub-commands print to stdout and use the same
exit codes as the rest of the command line: `0` on success, `1` for a finding or a failed write, and `2` for a usage error
or a check that cannot run. `inventory` lists the items of the source files, and `--json` prints them as JSON. `skeleton`
writes the coverage page of one owner, `F<n>` or `T<nn>`, with an empty row per item. `check` verifies those pages and
prints one `FAIL` line per finding, or one line per owner with `--summary`. `new <kind>` creates a page drawn from the code
with its next free ID, from the facts of `--facts`. `gate` lists the code that a change adds, `--base` naming the reference
it is compared with, and exits with `1` when code has no specification. `findings` gathers the JSON journals of a run into one
page, dated by `--date` and written to `--out`. The sub-commands of `retro` are described under the status of this page and in
the business logic table above, with the use cases UC-F4-05, UC-F4-06 and UC-F4-07.

`credentials` stores the token of one tool (`bitbucket`, `github`, `gitlab`, `jira`, `linear`, `notion`, `shortcut`, `trello` or `trello-key`) in the keyring of the system.
`set` asks for the token with no echo, and the token is never an option or an argument. `show` prints it masked, with its
source and its variable, and an environment variable overrides the keyring in CI
([REQ-T08-02](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
`remove` deletes the token, and a second run does nothing. The exit codes are `0` on success, `1` for a missing credential
or an unusable keyring, and `2` for an empty token, one that cannot be sent in a request, or an unknown name.

`board branches` prints the verdict of every branch, local and on the host, and exits with `0`. `board prune` deletes
the branches whose verdict allows it, after a backup bundle of each. `--dry-run` shows what would be deleted, writes no
bundle and deletes nothing. `--rebase-live` rebases the live branches onto the base branch afterwards, and `--force`
changes no verdict, as the main and the development branches are always refused. The exit codes of `prune` are `0` when
it is done or nothing is to do, `1` for a failed backup, a deletion or a rebase, or `--force`, and `2` for a
`harness.yaml` that cannot be used or a board module switched off.

`board create` puts the roadmap on the project-management tool: one item per phase, epic and ticket, linked from child
to parent, each recorded in `.hscaffold/board.json` as soon as it is created, so that a failed run resumes where it
stopped and never creates an item twice. `--dry-run` prints how many phases, epics and tickets would be created, and
writes nothing. With no tool set, it prints that the roadmap stays in files only, and succeeds.

`board publish [--title <title>] [--body-file <file>]` pushes the current branch and opens or labels its pull request
with the `automerge` label, through the Git host adapter. The title is the branch name when `--title` is left out, and
the body is read from the UTF-8 file of `--body-file`. It refuses the long-lived and non-GitFlow branches before any
push (UC-F6-04, BR-F6-01).

`board` with no sub-command shows the board, and `board --team` shows who works on what (UC-F9-07, S-F9-01): each
active person of `team.people` with their claimed tickets, their pull requests and the time left before an idle
release, then the plans and pushes that wait for an approval with who may give it, then the Ready tickets with no
assignee that the start rule accepts. `--person <id>` shows one person and implies `--team`, and `--json` prints the
same data as JSON. `--sync`, `--phase`, `--plain` and `--json` work as they do for the board. The command writes no
tracked file. Its exit codes are `0` on success, `1` when neither the cache nor the tool can be read, and `2` for an
unknown person or phase.

`release [<version>]` cuts a version. Without a version it takes the next minor one after the last `v<x.y.z>` tag, and a
version at or below an existing tag is refused. `--dry-run` prints the last tag, the version and the number of changes,
and changes nothing. On a host with workflows it asks for confirmation, starts the release workflow and follows it. With
the hidden `--local` option, or on a host without workflows, it runs the test suites here and writes the changelog, the
release notes and the test report, then prints the Git commands that finish the release. A refusal, such as a missing
credential, a branch that is not pushed or a failed suite, stops the command with the message of its error.

The interview modes are told apart by their options, and they cannot be combined:

| Command | Needs a terminal | Exit code |
| --- | --- | --- |
| `hscaffold interview` | Yes | `0` when done, `2` without a terminal |
| `hscaffold interview --report` | No, it changes nothing | `0` when the record can be confirmed, `1` when not yet |
| `hscaffold interview --resume` | Yes | `0`, `2` without a terminal |
| `hscaffold interview --review` | Yes | `0` or `1` as above, `2` without a terminal |
| `hscaffold interview --topic <id>` | Yes | `0`, `2` for an unknown topic or without a terminal |
| `hscaffold interview --report --resume` (any two of the four modes) | Not applicable | `2`, nothing read or written |

The exit code of `--report` says whether the record can be confirmed: `0` means it is confirmed or ready to confirm, and
`1` means it cannot be confirmed yet. The exit code does not tell a confirmed record from one ready to confirm. The
`not confirmed` line of the report does, so a script that needs to know whether the record is confirmed reads that line
as well as the exit code.

`--version` prints `hscaffold <version>` and exits with code `0`. `--help` prints the help of the command line. With
`HSCAFFOLD_LOG_LEVEL=DEBUG`, the logs of the run appear on stderr, and the line on stdout is the same as without it.

`claim` is a group of four sub-commands that hold the claims of tickets on the board. `claim take <ID>...` claims one or
several tickets for the person, and `--take-over` takes a held ticket over once the person confirms. `claim handover <ID>
--to <HANDLE>` hands a ticket the person holds over to another person. `claim release <ID>` releases a ticket the person
holds, and `claim idle` releases the claims left idle for too long. Each sub-command calls `TicketClaim` in
[`module/board/claim/`](../module/board/claim/claim.py), runs its coroutine once with `asyncio.run` (the claims await
the Git host), and leaves with the code that the module returns.

`gui mockups` draws the mock-ups of the screens, for a project that declares a graphical interface under `gui.interfaces`:
`hscaffold spec gui mockups [--screen <ID>] [--state <state>] [--persona <ID>] [--interface <name>] [--force]
[--format text|json] [--folder <path>]`. Each option narrows the drawing, and `--force` draws again the mock-ups already
written. It prints one report line per mock-up, or the report as JSON with `--format json`, and exits with the codes of
the `gui` group in the mechanism above. The mock-ups use fictional data only, with the reserved domains and the fictional phone
prefixes of the `spec-mockup.privacy` section of [`conf/`](../conf/README.md), as
[BR-F10-06](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) requires.

`gui screenshots` takes the screenshots of the mock-ups, for a project that declares a graphical interface under `gui.interfaces`:
`hscaffold spec gui screenshots [--screen <ID>] [--device <name>] [--theme <name>] [--force] [--format text|json]
[--folder <path>]`. Each option narrows the capture, and `--force` takes again the screenshots already written. It prints
the screenshots written, kept, not captured and failed, or the report as JSON with `--format json`, and exits with the codes
of the `gui` group in the mechanism above: `0` when written, kept, not captured or off, `1` when one failed, and `2` when
there is no browser, no usable `harness.yaml`, or the usage is wrong. A second run changes no byte of the screenshots, as
[UC-F10-04](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)
requires.

`gui check` checks that every screen state has a fresh mock-up and a fresh screenshot, for a project that declares a graphical
interface under `gui.interfaces`: `hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json]
[--folder <path>]`. `--screen` checks one screen, and `--changed --base <ref>` checks the pages that a change since the
reference touches. It prints one line per gap, with its screen, state, device, theme and reason, or the report as JSON with
`--format json`, and exits with the codes of the `gui` group in the mechanism above: `0` when clean or off, `1` when a finding
fails, and `2` when the check cannot run. Nothing is changed, and no browser is started:

```bash
uv run hscaffold spec gui check --screen S-F1-01 --format json
```

## ✅ Testing

```bash
uv run pytest tests/command -n 2
```

The tests in [`tests/command/`](../../../tests/command) run the console script as a child process, check the root
command and the version reader, and run `--version` and `--help` twice to check that the second run changes nothing.
The tests of the credentials group are in [`tests/command/credential/`](../../../tests/command/credential).

## 📖 Related documentation

- [UC-F8-01](../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md) and
  [E-F8-01](../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md): the draw of the personas, and the record of a persona.
- [BR-F8-01](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) and
  [BR-F8-03](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): the fleet never sees the code,
  and every bug cites the specification it contradicts.
- [BR-F4-04](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md): nothing is invented.
- [REQ-T05-01](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md):
  one interface for every AI coding tool.
- [UC-F8-03](../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md),
  the use case whose precondition `qa doctor` checks, and [BR-F8-04](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md):
  the fleet runs isolated.
- [D14](../../../docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md): the QA fleet module built with the harness.

- [module/lifecycle](../module/lifecycle/README.md), the modules that the three lifecycle commands call.
- [UC-F4-01, create the specifications folder](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md),
  the use case that `hscaffold spec init` delivers, and [module/spec](../module/spec/README.md), the folder module it calls.
- [UC-F4-02, create a page with its next free ID](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md),
  the use case that `hscaffold spec new` delivers, with [UC-F10-02, specify a screen and its states](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md),
  [BR-F10-01, only a project with a graphical interface has mock-ups and screenshots](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
  and [BR-F4-01](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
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
- [REQ-T01-08, telemetry, opt-in and off by default](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) and [D50](../../../docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), with
  [module/telemetry](../module/telemetry/README.md), the consent flow that `hscaffold telemetry` calls.
- [D2, Python with Rich and Typer](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and
  [D16, the names Harness-Scaffold and hscaffold](../../../docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).
- [UC-F4-04, generate the specifications from the interview record](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md),
  the use case that `hscaffold spec generate` delivers, with [BR-F4-04, nothing is invented](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md),
  [D30, the requirements interview skill](../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md) and [module/spec/generation](../module/spec/generation/generation.py), the module it calls.
- [UC-F4-10, list what a change touches](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md),
  the use case that `hscaffold spec impact` delivers, with [module/spec/impact](../module/spec/impact/impact.py), the module it calls.
- [UC-F4-11, propose a change as a delta](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md), the use case that `hscaffold spec change` delivers, with
  [BR-F4-11, in-place editing stays the default](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md), [module/spec](../module/spec/README.md), and the change modules
  that `spec change` calls, in [module/spec/change](../module/spec/change).
- [UC-F4-03, check the specifications](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md),
  with its report [S-F4-01](../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md),
  and [module/spec/check](../module/spec/check/check.py), the checks that `spec check` calls.
- [UC-F4-05, specify existing code from the code](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md),
  [UC-F4-06, gate the code a change adds](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md)
  and [UC-F4-07, collect the findings of a retro-spec run](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md),
  the use cases that `hscaffold spec retro` delivers, with [module/spec](../module/spec/README.md).
- [module/ticket](../module/ticket/README.md), the ticket modules that `ticket open`, `ticket plan` and `ticket run` call,
  with [UC-F5-01](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md),
  [UC-F5-02](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and
  [UC-F5-03](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md).
- [module/board](../module/board/README.md), the board modules that `board branches`, `board prune` and `release` call, with
  [UC-F6-06, release a version](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md),
  [FL-F6-02, release a version](../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md),
  [UC-F6-04, publish a branch with its automerge pull request](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md),
  [UC-F6-05, give each branch its verdict and prune](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md),
  [BR-F6-04, a branch is deleted only after a backup](../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md)
  and [BR-F6-01, long-lived branches change only through pull requests](../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).
- [I-T01-01, the command line](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), whose
  `ticket` row lists the same exit codes.
- [Repository layout](../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
