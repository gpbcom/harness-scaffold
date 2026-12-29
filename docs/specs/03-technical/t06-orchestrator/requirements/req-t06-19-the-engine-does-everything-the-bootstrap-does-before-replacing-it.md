🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-19 The engine does everything the bootstrap does before replacing it

# 📌 REQ-T06-19 The engine does everything the bootstrap does before replacing it

**Status:** ✅ specified

## 🗣️ Statement

The engine must do everything the bootstrap harness does before it replaces the bootstrap, proved by a parity checklist built from the TKT rules and the bootstrap's features, each item proved by a test.

## 💭 Why

The bootstrap harness is removed once P5 is done ([D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)). Whatever it does and the engine does not would be lost on that day, however small.

## ☑️ Acceptance criteria

1. Given the TKT rules, the commands of `command-skills.json` and the bootstrap's scripts and workflows, when the parity checklist is built, then it has one row for each, naming the engine's feature that replaces it.
2. Given the checklist, when a test reads it, then it fails on a TKT rule, a command or a script with no row.
3. Given each row, when its test runs, then it proves the engine's feature on a sample project and not only that it exists.
4. Given a row that the engine deliberately does not carry over, when it is listed, then it states why and the owner's decision, never silently.
5. Given any row that fails, when the removal of the bootstrap is asked for, then it is held and the failing rows are named.
6. Given the improvements the bootstrap gained while the engine was built, when the checklist is read, then each has its row and the engine page that requires it ([D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).

## 📊 Measure

Rows with no test: 0. Features of the bootstrap that the engine lacks and that are not listed as dropped: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md).

## 🧪 Tests

`tests/e2e/parity/` runs the checklist's tests on a sample project, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.27).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-18 Each step records its provider, model, reasoning level and turns](req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-20 One-off agent calls go through one engine path with a typed answer](req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)
