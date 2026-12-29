🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-27 Each step records what shaped its agent

# 📌 REQ-T06-27 Each step records what shaped its agent

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must record, for each step of a run, beside what [REQ-T06-18](req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md) records, every input that shaped its agent (the workflow pack, the agent pack and the catalogue with their versions and hashes, the company configuration, and the path and hash of every override and personal variant applied), the count of its tool calls by generic tool and every hook refusal, and must state the run's turn and time limits in the agent's instructions, so that the efficiency report compares variants from the same records ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

A new model or pack is tried, not assumed ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)). The step record holds the provider, the model, the reasoning level and the turns, but not which pack version, override or personal variant shaped the agent, so two variants cannot be told apart in the records, and the path upwards ([UC-F3-10](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md)) has no figures to show. The vendors' tracing guidance records tool calls and guardrails per run (<https://openai.github.io/openai-agents-python/tracing/>), and Anthropic's asks to show the agent the real limits it should plan around (<https://claude.dev/blog/unhobbling-agent-harnesses/>): the brief states the turn limit today, not the time limit.

## ☑️ Acceptance criteria

1. Given a step, when it ends, then the journal ([REQ-T06-05](req-t06-05-journal-and-resume.md)) holds the workflow pack, agent pack and catalogue that shaped it, each with its name, version and hash, the company configuration's source and version when there is one ([REQ-T01-13](../../../03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)), and the path and hash of each override and personal variant applied to its agent ([REQ-T01-14](../../../03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md)), never their content.
2. Given a step, when it ends, then the journal holds the count of its tool calls by generic tool and each hook refusal with the hook's name and the generic tool it refused, read from the tool's output where the tool reports them and `not known` otherwise.
3. Given an agent's instructions, when they are rendered, then they end with the turn limit and the time limit of the run's settings, and a test fails when either differs from the setting (it extends criterion 2 of [REQ-T06-18](req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).
4. Given an efficiency report ([UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)), when it is written, then it can group the steps by any input of criterion 1 and compare the groups on time, tokens, cost, rework and review findings, one input changing at a time.
5. Given a run with telemetry on ([REQ-T01-08](../../../03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)), when its record is sent, then the hashes and versions go, never a path of a personal variant or the text of an override.
6. Given a run recorded before this requirement, when it is read, then it is shown as before, the new fields `not known` ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Steps without the versions and hashes of what shaped their agent: 0. Agents whose instructions state a turn or time limit that differs from their setting: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md) (the efficiency reports), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md) (the path upwards).

## 🧪 Tests

A stand-in run with a pinned pack, a project override and a personal variant: each step's record holds their versions and hashes; a stand-in tool that reports its tool calls and a hook refusal; a report grouped by override; a test that reads each agent's instructions against its turn and time limits; an old journal read unchanged. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-26 Layered packs that extend another, with a three-way merge](req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-28 Running agents and starts per minute are capped across every session of the machine](req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)
