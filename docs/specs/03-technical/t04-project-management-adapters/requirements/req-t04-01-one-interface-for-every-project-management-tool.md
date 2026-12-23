🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T04-01 One interface for every project-management tool

# 📌 REQ-T04-01 One interface for every project-management tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must reach a project-management tool only through one interface, [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), that every tool implements: create the items of phases, epics and tickets, link them, move them between columns, read their state, assign them and file issues; every adapter must pass one contract test suite that fails by name on any operation it lacks.

## 💭 Why

[D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md) chose three tools for the first release. The board, the ticket commands and the QA fleet call the tool through the interface, so a new tool changes no caller ([U07](../../../01-users/personas/u07-adapter-contributor.md)). SimpleERP's `board` code talks to GitHub only, and the engine generalises it.

## ☑️ Acceptance criteria

1. Given the interface, when it is read, then it covers the project and its columns, the creation, update, linking, moving, closing and reading of an item, milestones, assignees and filed issues ([I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)).
2. Given an adapter that lacks an operation, when the contract suite runs, then it fails and names the operation and the adapter.
3. Given a stand-in adapter registered through an entry point, when the registry loads, then it is found and passes the suite ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
4. Given an item that exists already (found by its roadmap ID), when it is created again, then no second item is made ([BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
5. Given a tool that lacks a link kind or an operation, when the engine calls it, then the adapter uses the closest equivalent and reports which, or returns a degradation; nothing is dropped silently.
6. Given a call that fails midway, when `board create` runs again, then it resumes where it stopped and records what exists ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).
7. Given any adapter, when it calls its tool, then it reads its credential through the store ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)), and no token appears in a request log, an error or a file ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
8. Given a caller, when it is read, then it names no tool: it asks the registry for `project-management.tool` of `harness.yaml`.

## 📊 Measure

Operations of the interface covered by the contract suite: 100 %. Tool names in the code of the callers: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (the board), [F8](../../../02-functional/f08-qa-persona-fleet/README.md) (the bugs the QA fleet files), [F9](../../../02-functional/f09-team-collaboration/README.md) (claims), [F5](../../../02-functional/f05-tickets/README.md) (the card moves as the ticket does).

## 🧪 Tests

`tests/contract/` holds the suite, and runs it against a stand-in, a recorded API per tool and the no-tool adapter. Run on Windows, macOS and Linux ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.08).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [REQ-T04-02 GitHub Projects](req-t04-02-github-projects.md)
