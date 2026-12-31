# 🎫 T9.23: Ticket and rule agent calls on the one-shot call

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28), no fixed dates (sprints are ordering groups): The agent classes of adoption, the QA fleet, the specifications, the interview, the tickets and the rules on the one-shot call; the Git hosts as coroutines; the waves' credit share; the desktop capabilities; layered packs and step records
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- The ticket writer and the agent call of the ticket module (`TicketAgent`), and the reviewer above it, go through the one-shot call, each keeping only its brief, its answer model and a decorator, as [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) criterion 6 states.
- The integration (`TicketIntegration`) asks its integrator through the one-shot call, as [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) criterion 6 states.
- The writing of the efficiency report (`EfficiencyReportWriting`) goes through the one-shot call, as [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) criterion 6 states.
- No tier, tool or time limit is named by these classes: each kind's catalogue entry gives them, as [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) criterion 7 states.
- The read-only agents of these classes run in a throwaway worktree and the integrator works in the main checkout, as [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) states.
- The efficiency facts of a phase count the calls of the journal that name one of its tickets, each once, as [REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md) criterion 8 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-20: One-off agent calls go through one engine path with a typed answer](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md): "each keeps only its brief (its template and its values), its answer model, and the decorator that maps the call's errors to its own family", for `EfficiencyReportWriting`, `TicketIntegration`, `TicketAgent` and the reviewer above it.
- [📌 REQ-T06-21: One agent kind per role, with its tier, tools and routing](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): "`EfficiencyReportWriting` keeps `efficiency-analyst`, `TicketIntegration` keeps `integrator`, and `TicketAgent` keeps the kind its caller passes".
- [📌 REQ-T06-23: A read-only agent runs in a throwaway worktree](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md): a kind whose tools are `editing` "works in the folder its caller gives", "the integrator in the main checkout".
- [📌 REQ-T06-22: One-off agent calls take a throttle slot, write the journal and record their cost](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md): "their timings, tokens and costs count with the ticket's, under their kind, each call once".
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "The 14 classes keep only their brief and their answer model."
- [📝 UC-F5-01: Open a ticket from the roadmap](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md): the ticket writer's call keeps its behaviour.
- [📝 UC-F5-06: Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): the review loop whose reviewer call moves.
- [📝 UC-F5-04: Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md): "the `integrator` agent resolves it, then continues in task order".
- [📏 BR-F5-04: Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md): "The `integrator` agent resolves a conflict in the main checkout, still without committing."
- [📝 UC-F7-06: Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): the report whose analyst call moves and whose facts count the calls.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `OneShotAgent[AnswerT](kind, task, brief, answer, config)` and its errors.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the place of the module code and its tests.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the agent calls of the ticket and rule modules, and no front end.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-07, a failure is never silent, and NFR-REL-08, the worktrees of a call are removed even on failure.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): NFR-SEC-02, no log, journal line or report holds a secret.
- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-08, collecting the efficiency report of a phase of 30 tickets takes under 5 minutes.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** the classes `TicketAgent`, the reviewer above it, `TicketIntegration` and `EfficiencyReportWriting`, **when** they are read, **then** each keeps only its brief, its answer model and the decorator that maps the call's errors to its own family, and none builds an `AgentRequest`, creates an `AgentRun`, keeps a retry loop or catches `SEAgentRunError` itself. ([📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
2. **Given** these classes, **when** they are read, **then** none holds a `TIER` constant or names `AgentTier` or `AgentTool`, `TicketAgent` runs the kind its caller passes, the integration runs `integrator` and the report writing runs `efficiency-analyst`. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md))
3. **Given** a command of these classes, **when** its agent call fails or its answer is refused, **then** its messages and exit codes are as today. ([📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [📝 UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md))
4. **Given** a ticket writer, reviewer or efficiency analyst call in a Git checkout, **when** it runs, **then** the agent works in a throwaway worktree, a change made in it refuses the answer, and the worktree is removed however the call ends. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
5. **Given** a hand-off that conflicts, **when** the integrator is called, **then** it works in the main checkout, without committing, and a run that fails, does not end done or moves HEAD stops with the conflict unresolved, as today. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
6. **Given** a sample phase whose calls journal holds lines naming its tickets, **when** the efficiency facts are collected, **then** their timings, tokens and costs count with the ticket's, under their kind, and each call counts once. ([📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
7. **Given** the moved classes, **when** the existing tests run, **then** they pass. ([📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))

## 🚫 Out of scope

- The agent classes of adoption and the QA fleet, see [T9.21](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The agent classes of the specifications and the interview, see [T9.22](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The workers of a ticket's waves keep `AgentRetry` (REQ-T06-20 criterion 7); their credit share is [T9.29](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The `agent-run-path` convention rule (REQ-T06-20 criterion 8), see [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).
- What each step records of its agent's inputs, and the grouping of the report by them, see [T9.46](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).

## 🧐 Assumptions

- REQ-T06-20, REQ-T06-21, REQ-T06-22 and REQ-T06-23 are "proposed, waiting for the owner's confirmation of its (Proposed) items": their names and defaults marked (Proposed) are taken as written.
- The explainer also asks through `TicketAgent`, which runs it with read-only tools today, while its catalogue entry is `editing`; REQ-T06-21 criterion 2 names only `planner`, `ticket-writer` and `reviewer` for `TicketAgent`. The most conservative option is that the explainer stays unable to change a file (D47); the plan settles how, since `conf/app.yaml` is not in the roadmap row's areas.
- The one-off call needs a structured answer, while the integrator and the efficiency analyst are read today by their status and text only: an answer model for each is added, and what each command accepts or refuses stays as today.
- The reviewer's two attempts for one verdict become the policy's default of two attempts in all; the policy retries an unreadable answer, a refused answer or a run not done, never a missing tool or a timeout.
- The roadmap row asks "the same criteria" of REQ-T06-23 as T9.21, whose criterion 8 names `DrawingAgent` and `ConventionInference` only: it asks nothing of this ticket.
- The callers of `TicketAgent` and `EfficiencyReportWriting` outside the roadmap row's areas (planning, opening, explanation, the run, the epic efficiency report) are kept unchanged where their interface can stay.
