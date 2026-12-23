🏠 [Harness-Scaffold specifications](../README.md) › 📏 [Non-functional requirements](README.md) › ⏱️ Performance

# 🎚️ Performance

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## <a id="statement"></a>🗣️ Statement

1. **NFR-PERF-01.** Start-up must be quick: `hscaffold --version` and the welcome screen with its machine check print in under 1 second from a cold start, and the registry of the first-party packs and adapters lists in under 1 second (Proposed targets).
2. **NFR-PERF-02.** Local reads and checks must stay interactive: the summary of a setup in under 2 seconds; the drift check in about 1 second for a few hundred files; the preview and the generation of the shipped templates in under 5 seconds on a laptop; the rule registry check of 200 rules in under 2 seconds; the budget measure in under 1 second (all Proposed).
3. **NFR-PERF-03.** Scans must scale with the project: the adoption scan of a repository of 10,000 files ends in a few seconds; the check of 1,000 specification pages in under 10 seconds; the scan of 10,000 source files for specifications coverage in under 60 seconds; the convention scan of 5,000 Python files in under 2 minutes (all Proposed).
4. **NFR-PERF-04.** The cost of a gate must grow with the change, not with the project: the check of a pull request reads the changed files only.
5. **NFR-PERF-05.** Hooks must add little: the format hook adds under 2 seconds for a typical file, and the default timeouts are 120 seconds for the format hook and 1,800 seconds for the check hook (Proposed defaults).
6. **NFR-PERF-06.** Network time must be bounded: each call to a host or tool times out (Proposed: 10 seconds, 5 seconds for the check of a tool's version), and a screen that shows a board prints in under 1 second without `--sync`, because it never waits for the tool.
7. **NFR-PERF-07.** The machine must never be saturated: at most 8 agents run at once, heavy runs are limited by `orchestrator.heavy-slots`, and limits on agents, CPU and memory are shared by every running ticket; the progress report comes every 2 minutes.
8. **NFR-PERF-08.** Collecting the efficiency report of a phase of 30 tickets must take under 5 minutes, and a QA replay of a recorded failure a few minutes and no agent call (Proposed).

## 💭 Why

A command that waits is a command people skip, and a hook that is slow is a hook people switch off. The figures come from the specifications' own use cases, which state them for each step, and from SimpleERP's harness, whose gates and status line were tuned for the same reason ([UC-F1-01](../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [UC-F3-04](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), [UC-F4-03](../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-05](../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F7-02](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [UC-F7-03](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), [UC-F7-04](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), [UC-F7-06](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), [UC-F7-07](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [UC-F6-03](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md), [UC-F5-09](../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md), [REQ-T06-08](../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-06](../03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)). The model calls, not the engine, are the slow part of a ticket run, so the engine's own work must stay out of the way.

## ☑️ Acceptance criteria

1. (NFR-PERF-01) Given a cold start on a CI runner of each system, when `hscaffold --version` runs, then it prints in under 1 second ([REQ-T01-01](../03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)).
2. (NFR-PERF-01) Given the six first-party packs and adapters installed, when the registry is listed, then it takes under 1 second ([REQ-T01-05](../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
3. (NFR-PERF-01) Given the wizard, when it starts, then the welcome screen and the machine check appear in under 1 second ([UC-F1-01](../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)).
4. (NFR-PERF-02) Given four AI coding tools and two packs, when the summary is built in memory, then it takes under 2 seconds ([UC-F1-06](../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)).
5. (NFR-PERF-02) Given a few hundred managed files, when the drift check runs, then it ends in about 1 second, and the preview in under 5 seconds ([UC-F3-04](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), [UC-F3-01](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)).
6. (NFR-PERF-02) Given the shipped templates, when a page or file is generated, then it takes under 5 seconds on a laptop ([UC-F4-01](../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).
7. (NFR-PERF-02) Given a project of 200 rules, when the rule registry is checked, then it takes under 2 seconds ([UC-F7-02](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md)).
8. (NFR-PERF-03) Given a repository of 10,000 files, when the adoption scan runs, then it ends in a few seconds and reads file names and the known configuration files only ([UC-F2-01](../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).
9. (NFR-PERF-03) Given 1,000 specification pages, when the checks run, then they end in under 10 seconds ([UC-F4-03](../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
10. (NFR-PERF-03) Given 10,000 source files, when the coverage scan runs, then it ends in under 60 seconds ([UC-F4-05](../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)).
11. (NFR-PERF-03) Given a folder of 5,000 Python files, when the convention scan runs, then it ends in under 2 minutes ([UC-F7-03](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)).
12. (NFR-PERF-04) Given a project of 10 times the size and a change of the same size, when the pull-request gate runs, then its time does not grow by more than the cost of listing the files ([UC-F4-06](../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md)).
13. (NFR-PERF-05) Given a typical file, when the format hook runs, then it adds under 2 seconds, and a hook that exceeds its timeout is stopped with a message ([UC-F7-04](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)).
14. (NFR-PERF-06) Given a host that answers slowly, when an adapter call runs, then it stops at 10 seconds, and the check of a tool's version at 5 seconds ([UC-F2-04](../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F3-05](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [UC-F6-02](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).
15. (NFR-PERF-06) Given a roadmap of 500 tickets, when the board screen runs without `--sync`, then it prints in under 1 second ([UC-F6-03](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md)).
16. (NFR-PERF-07) Given two tickets that run at once, when the machine is under load, then no more than 8 agents run, and heavy steps wait for a free slot ([UC-F5-05](../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-09](../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md), [BR-F5-09](../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).
17. (NFR-PERF-07) Given a run, when two minutes pass, then a progress report is printed, one line per agent, with CPU and memory ([UC-F5-10](../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)).
18. (NFR-PERF-08) Given a phase of 30 tickets, when the efficiency report is collected, then it ends in under 5 minutes, and the replay of a recorded failure in under a few minutes with no agent started ([UC-F7-06](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), [UC-F8-06](../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md)).

## <a id="measure"></a>📊 Measure

Measured on a CI runner of each system and on a normal laptop (Proposed reference: 4 cores, 16 GB, an SSD). Each figure above is the target. A CI job records the time of the benchmark commands and fails on a result more than 50 percent over its target (Proposed). Model calls and network time are outside these figures, apart from the time limits.

## 🚦 Priority

Must for NFR-PERF-01, 05, 06 and 07. Should for NFR-PERF-02, 03, 04 and 08, whose figures are Proposed until the owner confirms them.

## 🔗 Capabilities served

[F1](../02-functional/f01-project-setup/README.md), [F2](../02-functional/f02-project-adoption/README.md), [F3](../02-functional/f03-harness-lifecycle/README.md), [F4](../02-functional/f04-specifications/README.md), [F5](../02-functional/f05-tickets/README.md), [F6](../02-functional/f06-board-gitflow-and-release/README.md), [F7](../02-functional/f07-rules-and-enforcement/README.md), [F8](../02-functional/f08-qa-persona-fleet/README.md), [T1](../03-technical/t01-engine-core/README.md), [T6](../03-technical/t06-orchestrator/README.md).

## 🧪 Tests

`tests/benchmarks/` (Proposed) builds fixture repositories of 10,000 files, 1,000 pages and 200 rules, and times each command, on the three systems in CI. The time limits are tested with a stand-in server that does not answer. The limits on agents are tested with stand-in agent processes.

## ❓ Open questions

[Q11](../07-questions/q11-cost-limits-of-agent-runs.md) (cost and time limits of agent runs). The figures marked Proposed wait for the owner's confirmation.

---

⬅️ [Accessibility](accessibility.md) · ⬆️ [Up](README.md) · ➡️ [Maintainability](maintainability.md)
