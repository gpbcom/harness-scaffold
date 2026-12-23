🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-02 Tests come first

# 📏 BR-F5-02 Tests come first

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Tests come first: the tests of a ticket are written by tasks in the first wave, each task that builds code depends on its tests, and tests that cannot load are sent back before their hand-off.

## 💭 Why

Tests and code written apart guess each other's interface. A pinned interface and tests that load keep the fix rounds few: in SimpleERP's first phase, 25 rounds sent 49 test files back because the tests and the code each guessed it.

## 🔎 Examples

| Case | Result |
|---|---|
| A test-writer task and an implementer task of the same module | The test-writer is in wave 1 and the implementer depends on it |
| A test file with an import error that is not in the pinned interface | Sent back to its test-writer |
| A test importing a module the pinned interface names and no task has written yet | Accepted, reported as expected |
| An implementer task with no test task before it | The plan is refused |

## 📍 Applies to

- [📝 UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)

## 🚧 Exceptions

A task that writes no testable code (documents, configuration data) needs no test task. The planner says so in the task's brief.

## 🎛️ Configurable

The command that loads a test comes from the language pack ([T2](../../../03-technical/t02-language-packs/README.md)). The rule itself is not configurable.

## ❓ Open questions

None.

---

⬅️ [BR-F5-01 Nothing is built before a person approves the plan](br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-03 A file is owned by one task per wave](br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
