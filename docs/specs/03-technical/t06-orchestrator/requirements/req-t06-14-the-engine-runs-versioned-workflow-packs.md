🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-14 The engine runs versioned workflow packs

# 📌 REQ-T06-14 The engine runs versioned workflow packs

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must run a ticket through a workflow pack, a versioned definition made of step kinds the code knows, with a schema that holds an `engine` range, and must ship a `default` pack that reproduces today's ticket flow, so that a project that says nothing runs `default`.

## 💭 Why

[D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md) amends [D13](../../../06-decisions/technical/d13-engine-orchestrator.md): the workflows no longer become engine code but definitions the engine runs. The step order, the gates, the review and the agent kinds were in no data, so a better way of working needed a new engine ([REQ-T06-15](../../../03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md)).

## ☑️ Acceptance criteria

1. Given the registry of step kinds, when it is read, then it holds the kinds the code knows: run an agent, run a fixed command, integrate hand-offs, run a gate, stop for a person, commit and publish.
2. Given a workflow pack, when it is loaded, then it is validated against the schema: its `engine` range, its steps, and for each step its kind, agent kind, tier, reasoning level, turn limit and capabilities; an unknown kind or a range that excludes the engine is refused and named.
3. Given the schema, when a pack tries to remove the plan's approval, the person's code review, the commit rule, the start rule, the credit check or the project's checks, then the schema cannot express it ([BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
4. Given the `default` pack, when a ticket runs, then it goes through planning with a strong tier and high reasoning (40 turns), tests first, waves of at most 8 agents with one owner per file, integration, the done check with 2 fix rounds, a converging review, the explanatory documents, the person's review and one commit ([FL-F5-02](../../../02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)).
5. Given the `default` pack, when its results are compared with a run without packs on the same sample ticket, then the steps, their order and their limits are the same, and the tests of the orchestrator pass unchanged.
6. Given a project that sets no `orchestrator.workflow`, when a ticket runs, then it runs `default` on the tool it chose, as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
7. Given a pack, when it is read, then it names no provider, tool or model ([REQ-T05-09](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)).

## 📊 Measure

Differences between a run of `default` and a run before packs on the same sample ticket: 0. Controls of [BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) a pack can remove: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

`tests/engine/orchestrator/pack/` loads valid and invalid packs and runs `default` through a stand-in runner against the flow of [FL-F5-02](../../../02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.15).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-13 The progress report tells every agent state apart](req-t06-13-the-progress-report-tells-every-agent-state-apart.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-15 The `quick` and `thorough` packs beside the default](req-t06-15-quick-and-thorough-packs-beside-the-default.md)
