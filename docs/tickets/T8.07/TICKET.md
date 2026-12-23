# 🎫 T8.07: Replay of a reported bug

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T8.07](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22) in [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Phase:** [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Sprint:** [S22](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22), no fixed dates: verdicts, reports and replay
- **Epic:** [E8.1 Fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#epics): the contracts of the fleet, personas and scenarios, the isolated runner, the deterministic verdicts, the reports and filed bugs, and the replay

## 🔭 What it delivers

- The replay of a bug from its fingerprint or its filed item, which runs the stored script again against a restored environment and prints its result, in `src/hscaffold/module/qa/replay/`, as [📝 UC-F8-06 Replay a reported bug](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md).
- The command `hscaffold qa replay <fingerprint>` (command name proposed in the roadmap), in `src/hscaffold/command/qa/replay.py`, a command class that holds no logic, as [🏗️ Architecture](../../technical/architecture.md#the-six-layers).
- The report of a bug names the command that replays it, as [🗃️ E-F8-04 Bug report](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) (field `replay`).
- A dated replay entry added to the finding, with the build it ran against, as [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md).
- Tests in `tests/e2e/qa/replay/`, on a sample bug.

## 📚 Features, use cases and business rules

- [🕵️ F8 QA persona fleet](../../specs/02-functional/f08-qa-persona-fleet/README.md)
- [📝 UC-F8-06 Replay a reported bug](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md)
- [📏 BR-F8-02 Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [📏 BR-F8-04 The fleet runs isolated](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)
- [📏 BR-F8-01 The fleet never sees the code](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- [📏 BR-F8-05 Bugs are filed through the project-management adapter](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)
- [🗃️ E-F8-04 Bug report](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)
- [🗃️ E-F8-02 Scenario](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🔀 FL-F8-01 QA run of a release](../../specs/02-functional/f08-qa-persona-fleet/flows/fl-f8-01-qa-run-of-a-release.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): `replay` is one of the `qa` commands, and a command's stdout and exit code are its interface.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): a command class holds no logic and calls a module, and each layer uses only the layers below it.
- [🏗️ Repository layout](../../technical/layout.md): `command/` holds one Typer command class per command, and `module/` holds the features, `qa` among them.
- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations): `read_item` reads one item by its tool id, for a replay given a filed item.

## 🖥️ Screens touched

- ➖ No screen: the command prints its result lines and UC-F8-06 gives it no terminal screen; the replay command is shown by the run report screen, which this ticket does not build.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): a replay of a recorded failure takes a few minutes and no agent call (NFR-PERF-08, Proposed).
- [🖥️ Platforms](../../specs/05-non-functional/platforms.md#measure): the command gives the same output and exit code on Windows, macOS and Linux, apart from path separators (NFR-PLAT-01).
- [🔐 Security](../../specs/05-non-functional/security.md#measure): a runner the replay starts is non-root, ephemeral, limited to its allowlist and holds no credential for the code's repository (NFR-SEC-07).

## ☑️ Acceptance criteria

1. **Given** a sample bug, **when** `hscaffold qa replay <fingerprint>` runs twice on the same build, **then** it fails the same way both times, printing the failed `then` line with its specification quotation, the evidence paths and the build. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
2. **Given** a build where the sample bug is fixed, **when** the replay runs, **then** the script passes, the output says the bug was not reproduced on this build and a passing replay is recorded. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
3. **Given** a filed item reference, **when** it is replayed, **then** the fingerprint is read from the item through the project-management adapter, the same script runs and nothing is written to the tool. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
4. **Given** an unknown fingerprint, **when** the command runs, **then** it exits non-zero and writes no entry. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
5. **Given** a finding whose script is missing from the project, **when** the command runs, **then** it stops and names the path. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
6. **Given** an environment that cannot be restored, **when** the replay runs, **then** it stops with `aborted-env` and the ledger does not change. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
7. **Given** a script in quarantine, **when** it is replayed, **then** it runs, the output says it is quarantined and no verdict is recorded on the finding. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
8. **Given** a replay, **when** it runs, **then** it uses the isolation of a run, with the same fixtures and clock as the scenario, and starts no agent. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
9. **Given** a product with no test-environment contract, **when** a bug is replayed, **then** the replay is labelled degraded and runs the script against a fresh data set. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
10. **Given** the report of a bug, **when** it is read, **then** it names the command that replays it, with its fingerprint. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))
11. **Given** the three systems, **when** the replay runs, **then** its output lines are the same apart from paths. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-06](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md))

## 🚫 Out of scope

- The run report and the filing of bugs, see [T8.06](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).
- The script runner, the triage rules and the verdicts, see [T8.05](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).
- The isolated runner and `hscaffold qa doctor`, see [T8.04](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- Proposing to close an item after passing replays, which the next run's report does, see [📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md).

## 🧐 Assumptions

- The command names and the options `--item`, `--target`, `--times` and `--local`, the settings `qa.target.url`, `qa.ledger-dir` and `qa.runs-dir`, the closest-fingerprint list and the warning on an older build are (Proposed) in UC-F8-06: the roadmap row asks only for the replay from a fingerprint or a filed item, so the plan takes the proposed forms of what it builds and leaves the optional ones out unless the row needs them.
- The repository holds the abstract `ScriptRunner` of T8.05 and no implementation of it, and neither the specifications nor the roadmap say how a stored script is executed: the most conservative option is that the replay plays it through that interface, and the plan states what concrete runner it needs.
- The transport of the optional test-environment contract (restore, clock) is not set by the specifications: the replay states what it cannot restore and labels itself degraded when no contract is given.
- E-F8-04 lists no field for the dated replay entry that UC-F8-06 adds to a finding: its shape is left to the plan, as an addition to the ledger record that changes no existing field.
- E-F8-04 says a fingerprint joins its prefix with an underscore while its example and UC-F8-06 use a dash: the dash of the built model is kept.
- Whether an item read through `read_item` carries the fingerprint is not stated: the plan checks the adapter and records the gap rather than adding a write or a new operation.
- The roadmap has T8.07 name the replay command in a bug's report; the `replay` field and the report of T8.06 already hold it, so the ticket verifies it.
