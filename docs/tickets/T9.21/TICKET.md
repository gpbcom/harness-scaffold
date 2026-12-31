# 🎫 T9.21: Adoption and QA agent calls on the one-shot call

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.21](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28), no fixed dates (sprints are ordering groups): The agent classes of adoption, the QA fleet, the specifications, the interview, the tickets and the rules on the one-shot call; the Git hosts as coroutines; the waves' credit share; the desktop capabilities; layered packs and step records
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- The screen drawing, the convention inference, the personas, the scenario compiler and the triage ask their agent through the one-shot call, each keeping only its brief, its answer model and the decorator that maps the call's errors, as [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) criterion 6 states.
- No `TIER` constant and no agent tier or tool name in those classes, as [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) criterion 7 states.
- `DrawingAgent` and `ConventionInference` no longer record the project before and after the run, as [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) criterion 8 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-20: One-off agent calls go through one engine path with a typed answer](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md): "each keeps only its brief (its template and its values), its answer model, and the decorator that maps the call's errors to its own family".
- [📌 REQ-T06-21: One agent kind per role, with its tier, tools and routing](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): the kinds `screen-drawer`, `convention-analyst`, `persona-writer`, `scenario-writer` and `qa-triager` are those of `DrawingAgent`, `ConventionInference`, `PersonaAgent`, `ScenarioCompilerAgent` and `TriageAgent`.
- [📌 REQ-T06-23: A read-only agent runs in a throwaway worktree](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md): "they no longer record the project before and after the run: the call's check is theirs".
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "The 14 classes keep only their brief and their answer model".
- [📏 BR-F2-06: The inference agent only reads the code](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md): the rule the kind `convention-analyst` of the convention inference keeps.
- [📏 BR-F5-10: Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): each call runs on the tier of its kind.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `OneShotAgent[AnswerT](kind, task, brief, answer, config)` and its errors.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the place of the module code and its tests.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the agent classes of two modules of the engine, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** the classes `DrawingAgent`, `ConventionInference`, `PersonaAgent`, `ScenarioCompilerAgent` and `TriageAgent`, **when** they are read, **then** each keeps only its brief, its answer model and the decorator that maps the call's errors to its own family, and none builds an `AgentRequest`, creates an `AgentRun` or catches `SEAgentRunError` itself. ([📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
2. **Given** those classes, **when** they are read, **then** none holds a `TIER` constant, names `AgentTier` or `AgentTool`, or has a retry loop of its own. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md))
3. **Given** `DrawingAgent` and `ConventionInference`, **when** they run, **then** they no longer record the project before and after the run, and the call's write check is theirs. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), [📏 BR-F2-06](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md))
4. **Given** the commands that use those classes, **when** they run, **then** their messages and exit codes are as before. ([📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md))
5. **Given** the existing tests of the screen drawing, the convention inference, the personas, the scenario compiler and the triage, **when** they run with the call, **then** they pass on Windows, macOS and Linux. ([📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md))

## 🚫 Out of scope

- The agent classes of the specifications and the interview, see [T9.22](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The agent classes of the tickets and the rules, see [T9.23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The `agent-run-path` convention rule (REQ-T06-20 criterion 8), see [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).

## 🧐 Assumptions

- REQ-T06-20, REQ-T06-21 and REQ-T06-23 are "proposed, waiting for the owner's confirmation of its (Proposed) items": their names, keys, paths and defaults marked (Proposed) are taken as written.
- The roadmap row's areas list the five class folders and their tests only: a change that a class needs in its callers, its factory, its models or `src/hscaffold/conf/app.yaml` (a retry entry of its kind) is the smallest one possible, and the plan names it.
- The specifications do not say how many attempts each class makes once its own loop goes, when today's differs from the default of two: the kind's policy keeps today's behaviour, as REQ-T06-20 criterion 6 asks of messages and exit codes.
- Moving the `FileDigest` model, which the engine imports from the models of adoption, is in no roadmap row: it is left where it is.
