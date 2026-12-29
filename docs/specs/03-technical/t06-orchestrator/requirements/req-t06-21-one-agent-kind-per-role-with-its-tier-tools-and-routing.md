🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-21 One agent kind per role, with its tier, tools and routing

# 📌 REQ-T06-21 One agent kind per role, with its tier, tools and routing

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every role for which the engine asks an agent must have an agent kind of its own, with its tier, its tools, its timeout
and its retry policy written once as data, routable through `orchestrator.routing` like any kind, and no class of
`module/` may name a tier or a tool.

## 💭 Why

[D59](../../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): the kind is what routes a run, its
model tier ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)),
its tools and its AI tool ([REQ-T06-16](req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)). A role that
borrows another's kind gets that job's model, tools and routing, so moving the ticket writer to another tool also moves
the screen drawing. A tier written in a module cannot be routed by the person nor reached by a workflow pack, which names
kinds and tiers ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)), and the reports book
the run under the wrong job or none ([REQ-T06-07](req-t06-07-timings-tokens-and-costs-of-each-run.md)). OpenAI's Agents
SDK likewise defines each agent with its own instructions, model and tools
([Agents](https://openai.github.io/openai-agents-python/agents/)).

## ☑️ Acceptance criteria

1. Given `AgentKind`, when it is read, then it holds these new kinds (Proposed names), each with the tier its role runs
   on today:

   | Kind | Role | Class | Tier | Tools |
   |---|---|---|---|---|
   | `screen-drawer` | Draws the specification of a screen | `DrawingAgent` | mid | read-only |
   | `mockup-drawer` | Draws a mock-up | `MockupGeneration` | mid | read-only |
   | `spec-writer` | Writes the specification pages of a topic | `GenerationAgents`, its writer | light | editing, in its own worktree |
   | `spec-reviewer` | Reviews those pages | `GenerationAgents`, its reviewer | strong | read-only |
   | `spec-judge` | Judges two statements or two pages | `ContradictionAgent`, `DuplicateAgent` | light | none |
   | `data-modeller` | Drafts the data model | `HeadlessDataModelAgent` | mid | none |
   | `interviewer` | Facilitates the requirements interview | `HeadlessProposalAgent` | mid | none |
   | `persona-writer` | Writes the QA personas | `PersonaAgent` | mid | read-only |
   | `scenario-writer` | Compiles the QA scenarios | `ScenarioCompilerAgent` | mid | none |
   | `qa-triager` | Triages a QA verdict | `TriageAgent` | mid | read-only |
   | `convention-analyst` | Infers the code conventions ([BR-F2-06](../../../02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)) | `ConventionInference` | mid | read-only |

2. Given the classes that already have a kind of their own, when they run, then `EfficiencyReportWriting` keeps
   `efficiency-analyst`, `TicketIntegration` keeps `integrator`, and `TicketAgent` keeps the kind its caller passes
   (`planner`, `ticket-writer`, `reviewer`).
3. Given the catalogue, when the engine starts, then every kind has one entry in a section of `conf/app.yaml` (Proposed:
   `agent-kinds`) giving its `tier`, its `tools` (`none`; `read-only`: read and search; `editing`: read, search, edit,
   write and shell) and its `timeout-s` (each class's timeout of today), and its retry policy is the entry
   `agent.<kind>` of [REQ-T01-09](../../../03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)
   or `agent.default`. The tiers and the read-only kinds of today's request builder are read from it. A test fails a
   kind with no entry and an entry that names no kind.
4. Given today's kinds, when their entries are read, then each keeps its tier and its tools, but `ticket-writer` and
   `efficiency-analyst`, which become read-only (Proposed): `TicketAgent` already runs the ticket writer with read-only
   tools, the engine itself writes the efficiency report from the analyst's answer, and no step of a shipped workflow
   pack runs either as an editing worker.
5. Given `orchestrator.routing`, when it names a new kind, then `harness.yaml` accepts it, the kind runs through the
   routed tool's adapter with that provider's model for its tier
   ([REQ-T05-10](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)),
   and the routes the engine lists hold it; with no routing, every new kind runs on the first tool of `ai-tools`
   ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
6. Given a workflow pack, when a step names a new kind, then it is accepted like any kind, and the step's other keys
   (its tier, its reasoning level, its turns) are read as today.
7. Given a class of `src/hscaffold/module/`, when it is read, then it holds no `TIER` constant and names neither
   `AgentTier` nor `AgentTool`, held by the rule of
   [REQ-T06-20](req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md).
8. Given a one-off call, when its journal line is written and the efficiency facts are read, then the call is booked
   under its own kind ([REQ-T06-22](req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
9. Given the agent definitions the engine renders for an AI coding tool, when a project is generated, then none is added
   for the new kinds (Proposed): the engine starts them headless with their brief, and what every session loads does
   not grow ([BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).

## 📊 Measure

Module classes that borrow another role's kind or hold their own tier: 0. Kinds without a catalogue entry: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md),
[F4 Specifications](../../../02-functional/f04-specifications/README.md),
[F5 Tickets](../../../02-functional/f05-tickets/README.md),
[F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md),
[F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md),
[F11 Requirements interview](../../../02-functional/f11-requirements-interview/README.md),
[T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

`tests/model/extension/adapter/ai/run/test_enums.py` lists the kinds; `tests/engine/orchestrator/run/agent/` reads the
tier, tools and timeout of every kind from the catalogue; `tests/engine/orchestrator/routing/` routes `spec-judge` to a
second stand-in tool and finds it run there, and runs every kind on the first tool with no routing, as T5.20's tests do
([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)). On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-20 One-off agent calls go through one engine path with a typed answer](req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-22 One-off agent calls take a throttle slot, write the journal and record their cost](req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)
