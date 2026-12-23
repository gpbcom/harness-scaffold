🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-01 One interface for every AI coding tool

# 📌 REQ-T05-01 One interface for every AI coding tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must reach every AI coding tool only through one adapter interface ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), so that no command, module or orchestrator class holds code that is specific to one tool.

## 💭 Why

[D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md) puts four tools in the first release, and a team may add a fifth. [D13](../../../06-decisions/technical/d13-engine-orchestrator.md) makes the engine start each agent itself, and [D24](../../../06-decisions/product/d24-project-or-global-scope.md) gives each tool two scopes. Without one interface, every feature (setup, upgrade, rules, tickets, the QA fleet) would carry four branches, and a new tool would touch all of them. With it, a tool is one package that registers itself ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)) and passes the same contract tests.

## ☑️ Acceptance criteria

1. Given the adapters of Claude Code, Codex, Gemini CLI and Cursor, when the contract suite runs on Windows, macOS and Linux, then every adapter passes every test of [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
2. Given a stand-in adapter that a test package registers through an entry point, when the engine installs files and builds the command line of a headless run through it, then both work with no change to the engine.
3. Given the source tree, when a convention test searches `command/`, `module/`, `orchestrator/` and `managed/` for the names of the four tools and their command lines, then it finds none: they appear only under `adapter/ai/` and in tests.
4. Given an adapter that imports another adapter, when the convention tests run, then they fail and name the import.
5. Given `ai-tools` in `harness.yaml` names an `id` that no adapter registers, when any command reads it, then the command refuses it, names the `id` and lists the registered ones.

## 📊 Measure

The number of references to a tool's name outside its adapter and the tests: 0. The share of the four adapters that pass the whole contract suite: 4 of 4 on each of the three systems.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md) and [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md).

## 🧪 Tests

The contract suite in `tests/contract/` runs every registered adapter, built-in or stand-in, through the same cases, on Windows, macOS and Linux in CI. A convention test in `tests/convention/` searches the engine for tool names and for adapter-to-adapter imports.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [REQ-T05-02 Claude Code](req-t05-02-claude-code.md)
