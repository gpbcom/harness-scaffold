🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-03 Every command can run again and does nothing twice

# 📌 REQ-T01-03 Every command can run again and does nothing twice

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every command must be able to run again on the same input and do nothing twice: the second run changes no file, creates no second item, and gives the same output as the first.

## 💭 Why

An interrupted `init`, a CI job started twice and a person who types a command again must be safe ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)). SimpleERP's harness states it as TKT-23, and the engine keeps it.

## ☑️ Acceptance criteria

1. Given a command that has finished, when it runs again with the same input, then no file of the project changes (same bytes, same modification time where nothing was rewritten) and the exit code is the same.
2. Given `hscaffold init` interrupted at any step, when it runs again, then it finishes the steps left and skips the done ones ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)).
3. Given `hscaffold board create` run twice, when the second run ends, then no item is created twice on the tool ([BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)).
4. Given `hscaffold upgrade` with nothing new, when it runs, then it reports that everything is current and writes nothing.
5. Given a command with `--dry-run`, when it runs, then it writes nothing, calls no adapter that changes anything, and prints what it would have done.
6. Given a new command, when it is added, then its test suite holds a second-run test, or the ticket is not done ([REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).

## 📊 Measure

Number of commands with a second-run test: all of them. Files changed by a second run: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1](../../../02-functional/f01-project-setup/README.md), [F3](../../../02-functional/f03-harness-lifecycle/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7](../../../02-functional/f07-rules-and-enforcement/README.md). It relies on [T7](../../../03-technical/t07-templates-and-managed-files/README.md) (the manifest and its hashes) and [T6](../../../03-technical/t06-orchestrator/README.md) (the journal).

## 🧪 Tests

`tests/command/` runs each command twice in a temporary folder and compares the folder, the output and the exit code, on Windows, macOS and Linux. The first commands are tested in [P0](../../../00-vision/roadmap/phases/01-p0-foundations.md) (ticket T0.05) and each later ticket adds its own.

## ❓ Open questions

None.

---

⬅️ [REQ-T01-02 `harness.yaml` validated with clear errors](req-t01-02-harness-yaml-validated-with-clear-errors.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-04 Logs on stderr, a stable stdout for scripts](req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)
