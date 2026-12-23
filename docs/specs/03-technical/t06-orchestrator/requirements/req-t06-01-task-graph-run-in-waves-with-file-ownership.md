🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-01 Task graph run in waves with file ownership

# 📌 REQ-T06-01 Task graph run in waves with file ownership

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must run a ticket's task graph in waves, in dependency order, with every file owned by one task per wave and the tests of a task written before its code.

## 💭 Why

[D13](../../../06-decisions/technical/d13-engine-orchestrator.md): the engine runs the graph itself instead of a Claude Code workflow script. Parallel work is only safe if two tasks of a wave never change the same file ([BR-F5-03](../../../02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)), and tests come first ([BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)). The graph is the plan the person approved ([E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)), so the engine must run exactly that graph.

## ☑️ Acceptance criteria

1. Given a plan with a cycle, an unknown dependency, an unknown agent kind or two tasks of one wave that own the same file, when the engine validates it, then the plan is refused and the task ids and the field are named.
2. Given a valid graph, when the engine computes the waves, then a task is in a wave after all its dependencies, and the same graph gives the same waves on every run.
3. Given a code task with no test task before it, when the engine validates the plan, then it is refused ([BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)).
4. Given a wave of ten tasks and `orchestrator.max-agents` of 8, when the wave runs, then at most 8 agents run at once and the others start as slots free ([REQ-T06-08](../../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)).
5. Given a wave ends, when its hand-offs are integrated, then the next wave starts from the integrated tree and not before.
6. Given the plan's json block is changed after approval, when a run starts, then it is refused until the person approves again ([BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).

## 📊 Measure

Invalid graphs accepted: 0 over the test corpus (cycle, missing dependency, shared file, missing test task). Waves computed identically in 100 % of the repeated runs.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md).

## 🧪 Tests

Unit tests on the graph model and the wave computation, with a stand-in agent runner that records the order and the number of agents at once, on Windows, macOS and Linux. A property test over random graphs checks that every task follows its dependencies.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [REQ-T06-02 Agents started through the AI coding tool adapter](req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)
