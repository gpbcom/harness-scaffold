🏠 [Harness-Scaffold specifications](../README.md) › 📏 [Non-functional requirements](README.md) › 🔁 Reliability and repeatability

# 🎚️ Reliability and repeatability

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

1. **NFR-REL-01.** Every command must be able to run again on the same input and do nothing twice: the second run changes no file, creates no second item and gives the same output.
2. **NFR-REL-02.** The output of the tool must be repeatable: the same input and the same engine version give the same bytes, in files and on stdout, with no timestamp, user name or absolute path in a generated file (Proposed) and every list sorted.
3. **NFR-REL-03.** A file must be written whole or not at all: to a temporary name, then renamed (Proposed). Backups come before writes, so that an interrupted run never leaves a half-written managed file.
4. **NFR-REL-04.** A long operation must be resumable: its state is written after each step, and a power cut or a stop loses at most the step in progress (for a run, at most the task being integrated).
5. **NFR-REL-05.** stdout must be stable and parsable and hold only what the command prints by design; logs go to stderr at a level the environment chooses; the exit code says why a command ended (0 success, 1 failure, 2 refused input).
6. **NFR-REL-06.** Every call to another system (Git host, project-management tool, AI coding tool) must have a time limit (Proposed: 10 seconds per call), fail with a clear message, and be retried at most once after a fetch, never in a loop. A rate limit is respected.
7. **NFR-REL-07.** A refusal must write nothing, and a failure must never be silent: a capability a tool lacks is degraded and reported, and a failed step is a value the report shows, never dropped.
8. **NFR-REL-08.** The tool must remove the temporary files, folders and worktrees that it makes, even when it fails, and a later run removes what a killed one left (Proposed, generalised from the rule of SimpleERP's harness on cleaning up).
9. **NFR-REL-09.** A shared board or host state is eventually consistent, and `sync` makes it exact and is safe to run again at any time.

## 💭 Why

A team starts a command twice, a CI job is retried, a laptop sleeps in the middle of `init`, a person presses `Ctrl+C`. The tool writes the files that the whole team's agents read, so a half-written file or a duplicated item would cost more than the run saved. SimpleERP's harness states these rules as TKT-23 and the engine keeps them ([REQ-T01-03](../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [REQ-T01-04](../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), [BR-F1-05](../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [BR-F5-07](../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [BR-F6-05](../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)). Repeatable output is also what makes the drift check and the golden tests possible ([REQ-T07-02](../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md), [REQ-T07-04](../03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)).

## ☑️ Acceptance criteria

1. (NFR-REL-01) Given a command that has finished, when it runs again with the same input, then no file of the project changes (same bytes, same modification time where nothing was rewritten) and the exit code is the same ([REQ-T01-03](../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
2. (NFR-REL-01) Given `hscaffold board create` run twice, when the second run ends, then no item is created twice on the tool ([UC-F6-01](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [BR-F6-05](../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)).
3. (NFR-REL-01) Given `hscaffold upgrade` with nothing new, when it runs, then it reports that everything is current and writes nothing ([UC-F3-01](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)).
4. (NFR-REL-02) Given the same `harness.yaml` and engine version, when `init --config` runs twice in two folders, then the two folders are byte-for-byte equal ([UC-F1-08](../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [UC-F1-07](../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)).
5. (NFR-REL-02) Given a check that finds several problems, when it runs twice, then it prints the findings in the same order, sorted by page then line ([UC-F4-03](../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
6. (NFR-REL-02) Given a `harness.yaml` loaded and written back, then the bytes are the same, with the keys in the model's stable order ([REQ-T01-02](../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
7. (NFR-REL-03) Given a write killed after the temporary file and before the rename, when the project is read, then the managed file holds its old content and no half file is seen by the drift check ([UC-F3-01](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F7-01](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
8. (NFR-REL-03) Given an install that fails at its third file, when it ends, then the backups of the files it replaced are in place and the message names the folder ([UC-F2-07](../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md)).
9. (NFR-REL-04) Given `hscaffold init` killed at any step, when it runs again, then it finishes the steps left and skips the done ones ([UC-F1-09](../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [BR-F1-05](../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).
10. (NFR-REL-04) Given a ticket run killed while a task is being integrated, when the run is resumed, then the tasks already integrated are skipped and only the task in progress is redone ([UC-F5-11](../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md), [REQ-T06-05](../03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md)).
11. (NFR-REL-05) Given the same command run at the log levels `DEBUG` and `ERROR`, when stdout is compared, then it is byte-for-byte the same ([REQ-T01-04](../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
12. (NFR-REL-05) Given a refused input, when the command ends, then the exit code is 2, stderr holds the reason, and stdout holds only what the command prints by design ([I-T01-01](../03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
13. (NFR-REL-06) Given a Git host that does not answer, when an adapter call runs, then it stops at its time limit with a message that names the host and what to try, and it was retried at most once ([UC-F2-04](../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F5-08](../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).
14. (NFR-REL-06) Given a roadmap of several hundred items, when a board is created, then the adapter stays within the tool's rate limits and the run ends with a complete board ([UC-F6-01](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).
15. (NFR-REL-07) Given an invalid `harness.yaml`, when any command loads it, then nothing is written to the project ([REQ-T01-02](../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
16. (NFR-REL-07) Given an AI coding tool that lacks a capability, when a run starts, then the lack is named to the person and in the doctor report, and nothing is dropped silently ([REQ-T05-07](../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
17. (NFR-REL-08) Given a ticket run that fails, when it ends, then its worktrees and temporary files are removed, and the next run removes what a killed one left (Proposed, [UC-F5-04](../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [UC-F5-05](../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).
18. (NFR-REL-09) Given a board that was edited by hand, when `hscaffold board sync` runs twice, then the first run corrects it and the second changes nothing ([UC-F6-02](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).

## <a id="measure"></a>📊 Measure

Commands with a second-run test: all of them. Files changed by a second run: 0. Differences between two runs of the same input: 0 bytes. Differences between the stdout of two log levels: 0 bytes. Half-written managed files after an interrupted run: 0. Network calls without a time limit: 0. Silent degradations of an adapter: 0.

## 🚦 Priority

Must for every requirement of this page but NFR-REL-08, which is Should.

## 🔗 Capabilities served

[F1](../02-functional/f01-project-setup/README.md), [F3](../02-functional/f03-harness-lifecycle/README.md), [F5](../02-functional/f05-tickets/README.md), [F6](../02-functional/f06-board-gitflow-and-release/README.md), [F7](../02-functional/f07-rules-and-enforcement/README.md), [F8](../02-functional/f08-qa-persona-fleet/README.md), [T1](../03-technical/t01-engine-core/README.md), [T6](../03-technical/t06-orchestrator/README.md), [T7](../03-technical/t07-templates-and-managed-files/README.md).

## 🧪 Tests

`tests/command/` runs each command twice in a temporary folder and compares the folder, the output and the exit code, on Windows, macOS and Linux ([REQ-T01-03](../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)). A fault test kills a write between the temporary file and the rename, and a run between two tasks. Adapter tests use a stand-in server that times out, rate-limits and fails, with no network, so the three systems run the same suite.

## ❓ Open questions

[Q11](../07-questions/q11-cost-limits-of-agent-runs.md) (cost and time limits of agent runs, which bound a run's duration). Otherwise none.

---

⬅️ [Platforms](platforms.md) · ⬆️ [Up](README.md) · ➡️ [Security](security.md)
