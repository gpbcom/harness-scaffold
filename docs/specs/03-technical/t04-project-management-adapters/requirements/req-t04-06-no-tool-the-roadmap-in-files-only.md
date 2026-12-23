🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T04-06 No tool: the roadmap in files only

# 📌 REQ-T04-06 No tool: the roadmap in files only

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must work with no project-management tool: a "no tool" adapter, chosen by `project-management.tool: none`, must leave the roadmap in files only, answer every call as a no-op that says so, and let the QA fleet's filed issues go to a file sink.

## 💭 Why

[D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md): a project with no tool keeps its roadmap in files. A small team, a project on plain Git and a trial of the tool all need the tickets to work without a board ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md)).

## ☑️ Acceptance criteria

1. Given `project-management.tool: none`, when `hscaffold board create` runs, then it creates nothing, says the roadmap stays in files only, and exits 0.
2. Given the no-tool adapter, when the contract suite runs, then it passes it with every operation a no-op that says so, reported once per run.
3. Given no tool, when `hscaffold board` runs, then it shows the states of the tickets computed from the files and the repository ([UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md)).
4. Given no tool, when a ticket moves, then no error is raised and nothing is kept pending ([FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)).
5. Given no tool, when the QA fleet files a bug, then it is written to the file sink, a folder of Markdown and JSON files in the run folder, once per fingerprint, and the report says so ([UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md)).
6. Given a person who later picks a tool, when the configuration changes, then `board create` builds the board from the roadmap's files ([UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md)).

## 📊 Measure

Commands that fail because no tool is set: 0. Operations of the no-tool adapter that print an error: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F8](../../../02-functional/f08-qa-persona-fleet/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F1](../../../02-functional/f01-project-setup/README.md) (the wizard offers "none").

## 🧪 Tests

`tests/contract/` runs the suite on the no-tool adapter; `tests/module/board/` runs the board commands with it. Run on the three systems ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.08).

## ❓ Open questions

None.

---

⬅️ [REQ-T04-05 Columns mapped in `harness.yaml`](req-t04-05-columns-mapped-in-harness-yaml.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T04-07 Assignees of the board items](req-t04-07-assignees-of-the-board-items.md)
