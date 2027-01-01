🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-06 The inference agent only reads the code

# 📏 BR-F2-06 The inference agent only reads the code

**Status:** ✅ specified

**Built:** ⬜ not yet: `rules.adoption.inference`.

## 🗣️ Statement

The agent that infers conventions only reads the code: it has no tool that writes, and the folder is checked unchanged after its run.

## 💭 Why

Adoption runs on a project the team cares about, before any backup exists, and its agent is the only part that is not deterministic. Reading only makes its worst outcome a wrong proposal, never a changed file ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| The agent runs with read, search and list tools | Allowed |
| The agent is given a write or shell tool | The run is refused before it starts |
| The agent tries to write a file | The run fails; its output is discarded; the folder hash is checked unchanged |
| The folder hash differs after the run | The adoption stops; the inferred rules are discarded; the changed files are listed |
| The agent reads `.env` | Such files are excluded from its reading |
| The agent proposes a convention | It is returned as data only; the engine, not the agent, creates the rule |

## 📍 Applies to

[UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md), [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md).

## 🚧 Exceptions

None.

## 🎛️ Configurable

The run's tools cannot be changed. The agent's tool, time and cost limits can, under `rules.adoption.inference` ([Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md)).

## ❓ Open questions

[Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (cost limits of agent runs).

---

⬅️ [BR-F2-05 The same rule from several sources is one rule with all its sources](br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md) · ⬆️ [Up](README.md) · ➡️ [BR-F2-07 A name clash at adoption asks the person](br-f2-07-a-name-clash-at-adoption-asks-the-person.md)
