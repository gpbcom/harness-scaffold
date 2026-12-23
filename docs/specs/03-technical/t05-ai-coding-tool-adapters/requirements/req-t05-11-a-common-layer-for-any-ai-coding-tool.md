🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-11 A common layer for any AI coding tool

# 📌 REQ-T05-11 A common layer for any AI coding tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must render a common layer, an `AGENTS.md` and Agent Skills made from the same rules and commands as the full adapters, for any AI coding tool that reads them, and a tool with no adapter must get it, its gaps reported and never dropped silently.

## 💭 Why

The benchmark of BMAD and OpenSpec (2026-12-03) found the harness reaching five tools where its rivals reach many ([D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). Most other tools read an `AGENTS.md` and Agent Skills, so one rendering reaches them at the cost of one adapter ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## ☑️ Acceptance criteria

1. Given `ai-tools` names a tool with no adapter (an id such as `agents-md`, Proposed), when `hscaffold upgrade` runs, then `AGENTS.md` and the skills are written for it from the same rules and commands as the full adapters' files, and listed in the manifest.
2. Given the rules index, when the common layer is rendered, then it stays within the byte budget of [BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).
3. Given a tool that has no adapter, when the common layer is rendered, then each capability the layer cannot give (hooks, permissions, headless runs) is listed as a lack with what replaces it ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
4. Given the commands of [REQ-T13-10](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), when the skills are rendered, then each is an Agent Skill that calls `hscaffold`, never a copied script.
5. Given a project that uses a full adapter, when it upgrades, then the files that adapter writes are unchanged by the common layer ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
6. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

AI coding tools with no adapter that get the common layer: every one that reads `AGENTS.md` or Agent Skills. Capabilities dropped silently: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T13 AI tool settings and hooks](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

`tests/contract/ai/` renders the layer for a stand-in tool and compares it with the rules index and the commands, and the doctor report is checked for each lack. Run on the three systems ([P3](../../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md), ticket T3.31).

## ❓ Open questions

None.

---

⬅️ [REQ-T05-10 One model catalogue per provider](req-t05-10-one-model-catalogue-per-provider.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-12 An adapter for an open, multi-provider coding agent](req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md)
