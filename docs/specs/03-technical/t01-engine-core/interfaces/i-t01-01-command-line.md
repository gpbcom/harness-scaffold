🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T01-01 Command line

# 🔌 I-T01-01 Command line

**Status:** ✅ specified

## 🧭 Purpose

The command line of the engine: the one command, `hscaffold`, its groups of commands, the options they share, what they print on stdout and stderr and the exit codes they return. The engine implements it with Typer, one command class per command ([REQ-T01-01](../../../03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)). Scripts, hooks, CI jobs and agents are its callers, so it is a contract: a command's stdout and exit code are its interface.

## 🕹️ Operations

| Operation (command) | Inputs | Output and effect | Errors (exit code) |
| --- | --- | --- | --- |
| `hscaffold --version`, `--help` | None | Prints the version, or the commands built so far | None: exit 0 |
| `init` | `--config <file>`, `--yes`, `--non-interactive` | The wizard, then the skeleton and the harness ([F1](../../../02-functional/f01-project-setup/README.md)); with `--config` no question is asked | Invalid `harness.yaml` or a folder that holds a project: 2 |
| `adopt` | `--scan-only`, `--review`, `--yes` | Scan, extract rules and install the harness ([F2](../../../02-functional/f02-project-adoption/README.md)) | Nothing to adopt, or invalid configuration: 2; failed step: 1 |
| `upgrade`, `doctor`, `uninstall`, `add`, `remove`, `override add`, `unmanage` | `--scope project\|global`, `--dry-run`, `--yes`, `--drift-only`, `--purge-overrides` | Regenerate, diagnose, remove or change managed files ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | Drift or problems found: 1; invalid configuration: 2 |
| `credentials set\|show\|remove` | An adapter name, a credential name | Stores, shows masked or removes a credential in the keyring ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | Keyring unavailable: 1 |
| `spec init\|new\|check\|generate\|retro` | `--from`, `--path`, `--format`, `--json` | Specification pages, checks and retro-specs ([F4](../../../02-functional/f04-specifications/README.md)) | A check finds a fault: 1 |
| `rule new\|check\|enforce\|efficiency\|budget\|lesson` | `--json`, `--path` | Rules, their enforcers and reports ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | A rule fails: 1 |
| `ticket open\|plan\|approve\|run\|review\|status\|show\|next\|diff\|check\|efficiency\|track\|fixup` | A ticket ID, `--dry-run`, `--force`, `--owner`, `--watch`, `--subject` (Proposed, [UC-F5-13](../../../02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md), [REQ-T06-29](../../../03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md)) | The ticket workflow ([F5](../../../02-functional/f05-tickets/README.md)) | A check fails or the run stops: 1; invalid input: 2 |
| `board` (no argument), `create`, `refresh`, `sync`, `publish`, `branches`, `prune`, `watch`, `babysit`, `schedule`, `gantt` | `--dry-run`, `--sync`, `--title`, `--body-file`, `--rebase-live`, `--json`, `--pull-request`, `--check`, `--calibrate`, `--pilots`, `--write` (Proposed, [UC-F6-08](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md), [UC-F6-09](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md), [REQ-T13-12](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), [REQ-T04-12](../../../03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md)) | The board, GitFlow and branches ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | Tool or host unreachable: 1; invalid input: 2 |
| `release` | An optional version, `--dry-run`, `--list` (Proposed, [UC-F6-10](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md)) | Starts the release on the host ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | A suite fails: 1 |
| `qa personas\|scenarios\|run\|replay\|judge\|report\|doctor` | `--release`, `--run`, `--batch` | The QA persona fleet ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | A verdict is a failure: 1 |
| `hook format\|check` | The edited file, read from the AI tool's hook input | Formats or checks one file; never blocks when a tool is missing ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | A check fails: 1 |

The command names above are the ones the functional pages use. Those that a page marks "Proposed" stay Proposed here. Every command also accepts `--help`.

## 🏷️ Data exchanged

**Streams.** A command prints its result on stdout and nothing else there. Logs, progress and prompts go to stderr, at the level of `HSCAFFOLD_LOG_LEVEL` ([REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)). With no terminal, or with `NO_COLOR` set, no escape code is printed ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).

**Exit codes.** `0` the command did what it was asked, or a dry run found nothing wrong. `1` the work failed or a check found a problem (a failing check, a drift, a stopped run, an unreachable tool). `2` the input is invalid: configuration, an option, a folder that cannot be used. These are the codes the functional pages already use ([E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).

**Shared options.** `--dry-run` (nothing is written and no adapter changes anything), `--yes` (accept the confirmation), `--non-interactive` (never prompt, [REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)), `--scope project|global` ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)), `--json` where the command prints a table, `--config <file>` for `init`.

## 🚨 Errors

A command that cannot continue exits non-zero with one message on stderr that holds a cause and an action ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)). A `SE` exception of the engine is turned into the message and the code by the command class only, never by a pack or an adapter. A traceback is printed only at `DEBUG`. A command interrupted by a signal exits with the signal's usual code and leaves its journal for the next run ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 🪛 Implementations

One Typer application, `hscaffold.command`, with a command class per command, registered as the console script `hscaffold` in `pyproject.toml`; the same entry point is frozen into the binaries ([D17](../../../06-decisions/distribution/d17-install-channels.md)). `python -m hscaffold` runs the same application. A command class holds no logic and calls a module of `src/hscaffold/module/` (the repository layout page). A third-party package adds no command in the first release.

## 🔖 Versioning

The command names, the options in this page and the exit codes are public from the first release. A new command or option is a minor version of the engine; a removed or renamed one is a major version and keeps the old name working for one major version with a warning on stderr. A script that parses stdout can rely on a command's output format only where this page or the command's page says it is stable, as `--json` is.

## 🧪 Tests

`tests/command/` runs every command as a child process in a temporary folder and checks its stdout, its exit code and its second run. A contract test lists the commands of `--help` and fails when a command named here is missing or one is undocumented. A test compares stdout at two log levels. All run on Windows, macOS and Linux.

## ❓ Open questions

[Q1](../../../07-questions/q1-minimum-python-version.md) (the Python versions), [Q10](../../../07-questions/q10-hooks-on-windows.md) (hooks on Windows, for `hook format` and `hook check`).

---

⬆️ [Up](README.md) · ➡️ [I-T01-02 `harness.yaml` schema](i-t01-02-harness-yaml-schema.md)
