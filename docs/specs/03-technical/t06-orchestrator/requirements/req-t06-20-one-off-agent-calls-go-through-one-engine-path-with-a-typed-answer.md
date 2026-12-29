🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-20 One-off agent calls go through one engine path with a typed answer

# 📌 REQ-T06-20 One-off agent calls go through one engine path with a typed answer

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must offer one generic call, `OneShotAgent[AnswerT]` in `engine/orchestrator/run/agent/`, that takes an
agent kind, a brief and the Pydantic model of the answer, runs one agent of that kind through its routed adapter,
retries it and maps its failures by the kind's policy, and returns the answer validated as that model; every class that
asks an agent once must use it, and a convention test must fail any agent run built outside the engine.

## 💭 Why

[D59](../../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): 14 classes of `module/` each build
the request, create the run, catch its errors, check its status and read its answer their own way, so a fix is made 14
times and the guarantees differ from class to class. `AGENT.md` asks for similar logic in one generic class
([D36](../../../06-decisions/technical/d36-runnables-and-generic-base-classes.md)) and for a public method to return a
Pydantic model, never a dictionary. Every agent is started through the adapter of its tool
([REQ-T06-02](req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).

## ☑️ Acceptance criteria

1. Given the call, when it is read, then `OneShotAgent[AnswerT]`, with `AnswerT` bound to a Pydantic model, is an
   `AsyncRunnable` built by its factory (Proposed: `OneShotAgentFactory[AnswerT]`, a `RunnableFactory`). Its constructor
   takes the kind, the task id, the brief, the answer model and the configuration, and for an editing kind the folder it
   works in; after `execute()`, its `answer` holds the validated model and its `record` the record of the call
   ([REQ-T06-22](req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
2. Given a kind, when the call builds its request, then the tier, the tools and the timeout are those of the kind's
   catalogue entry ([REQ-T06-21](req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)), the adapter
   is the one `orchestrator.routing` gives the kind ([REQ-T06-16](req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)),
   and the request carries its `agent_kind`, as [I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
   lists it. The caller passes no tier, no tool and no adapter of its own, but a test's stand-in through the routing.
3. Given a run that ends `done` with a structured result, when the call reads it, then the result is validated as the
   answer model and returned typed. A refusal of the model raises (Proposed) `SEAgentAnswerInvalid`, naming the kind,
   the task and the first field refused, never the answer's text.
4. Given a run that ends `blocked` or `failed`, or `done` with no structured result, when the call reads it, then it
   raises (Proposed) `SEAgentNotDone` with the status. Both new errors join the family `SEAgentRunError` beside
   `SEAgentUnavailable`, `SEAgentTimeout` and `SEAgentOutputUnreadable`, so the call raises one family only.
5. Given a failure the kind's policy retries, when the call fails, then it runs a new `AgentRun` from `AgentRunFactory`
   for each attempt, through the asynchronous decorator of
   [REQ-T01-09](../../../03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md);
   by default two attempts in all, again only after an unreadable answer, a refused answer or a run not done, and never
   after a missing tool or a timeout.
6. Given the classes `DrawingAgent`, `MockupGeneration`, `GenerationAgents`, `EfficiencyReportWriting`,
   `TicketIntegration`, `TicketAgent` and the reviewer above it, `ContradictionAgent`, `DuplicateAgent`,
   `HeadlessDataModelAgent`, `HeadlessProposalAgent`, `PersonaAgent`, `ScenarioCompilerAgent`, `TriageAgent` and
   `ConventionInference`, when they are read, then each keeps only its brief (its template and its values), its answer
   model, and the decorator that maps the call's errors to its own family; none builds an `AgentRequest`, creates an
   `AgentRun`, names a tier or a tool, or catches `SEAgentRunError` itself; and the messages and exit codes of their
   commands are as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
7. Given the workers of a ticket's waves, when they run, then they keep `AgentRetry`, the engine's path for an editing
   task in its own worktree ([REQ-T06-11](req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)), which
   this call does not replace.
8. Given a class of `src/hscaffold/` outside `engine/` that calls `AgentRunFactory`, `AgentRun` or `AgentRequest`, or a
   file of `src/hscaffold/module/` that names `AgentTier` or `AgentTool`, when `tests/convention` runs, then it fails,
   naming the file and the line (Proposed rule `agent-run-path`), with its broken fixture; the rule lands once the 14
   classes have moved, so that no new copy appears.
9. Given a call, when it logs, then it logs the kind, the task, the tool, the status and the attempts, never the brief,
   the prompt or the answer ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📊 Measure

Agent runs built outside `engine/`: 0. Classes of `module/` with their own retry loop or their own mapping of an agent
run's errors: 0. Answers returned as a dictionary: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md),
[F4 Specifications](../../../02-functional/f04-specifications/README.md),
[F5 Tickets](../../../02-functional/f05-tickets/README.md),
[F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md),
[F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md),
[F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md),
[F11 Requirements interview](../../../02-functional/f11-requirements-interview/README.md).

## 🧪 Tests

`tests/engine/orchestrator/run/agent/` runs the call against the stand-in AI tool: a typed answer, a refused answer
retried then raised, a run not done, a missing tool not retried, a timeout not retried. Each of the 14 classes keeps its
own tests, which pass with the call. The `agent-run-path` rule has its broken fixture. On Windows, macOS and Linux (P9,
the epic of the agent calls).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-19 The engine does everything the bootstrap does before replacing it](req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-21 One agent kind per role, with its tier, tools and routing](req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
