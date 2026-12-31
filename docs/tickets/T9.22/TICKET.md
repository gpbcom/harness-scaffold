# 🎫 T9.22: Specification and interview agent calls on the one-shot call

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.22](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28), no fixed dates (sprints are ordering groups): every agent call on one path, the Git hosts as coroutines
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- The agents of the specifications (`GenerationAgents`, `MockupGeneration`, `ContradictionAgent`, `DuplicateAgent`, `HeadlessDataModelAgent`) and of the interview (`HeadlessProposalAgent`) ask their agent through `OneShotAgent[AnswerT]`, each keeping only its brief, its answer model and the decorator that maps the call's errors to its own family, as [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) criterion 6 states.
- Each of those classes runs on the kind of its own role (`spec-writer`, `spec-reviewer`, `mockup-drawer`, `spec-judge`, `data-modeller`, `interviewer`), with no `TIER` constant and no tier or tool named, as [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) criteria 1 and 7 state.
- Its read-only agents run in a throwaway worktree, its agents with no tools in an empty throwaway folder, and the specification writer in its own worktree, as [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-20: One-off agent calls go through one engine path with a typed answer](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md): its criterion 6 names `MockupGeneration`, `GenerationAgents`, `ContradictionAgent`, `DuplicateAgent`, `HeadlessDataModelAgent` and `HeadlessProposalAgent`: "each keeps only its brief (its template and its values), its answer model, and the decorator that maps the call's errors to its own family".
- [📌 REQ-T06-21: One agent kind per role, with its tier, tools and routing](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): "no class of `module/` may name a tier or a tool"; its table gives the kind of each class of this ticket.
- [📌 REQ-T06-23: A read-only agent runs in a throwaway worktree](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md): "the specification writer in its own worktree, whose hand-off the engine integrates".
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): the decision the one path and the one kind per role come from.
- [📝 UC-F4-04: Generate the specifications from the interview record](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md): "spec-writer then spec-reviewer agents, started by the orchestrator, create the pages".
- [📝 UC-F4-09: Find contradictions across the specifications](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): "an agent reads each pair and says whether the two statements really contradict".
- [📝 UC-F4-12: Check that every persona and entity is used and named once](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md): "an agent reads the two pages of each pair and says whether they describe the same thing".
- [📝 UC-F10-03: Generate the mock-up of every screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md): "The engine, not the agent, checks the file opens and holds no real-looking data".
- [📝 UC-F11-08: Facilitate the interview](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md): "Each agent returns what it finds missing, contradictory or risky in the record, as proposals".
- [📝 UC-F11-09: Draft the data model from the personas and entities](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md): "The agent drafts and never decides".
- [📏 BR-F4-08: The semantic checks ask, and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): an agent that confirms a contradiction leaves the finding "still only a question".
- [📏 BR-F4-14: Two pages never describe one persona or one entity](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md): "An agent may clear a candidate pair, but never picks an option".
- [📏 BR-F11-03: Only the person answers: a proposal stays a proposal until chosen](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md): the facilitation agent proposes and never answers for the person.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `OneShotAgent[AnswerT]`, its errors and the `agent_kind` of an `AgentRequest`.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the place of the module code, its models and its tests.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's specification and interview modules, and no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-10, with none of the V2 keys, the tests that passed before pass unchanged and the commands give the same output and exit codes.
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-08, the throwaway worktrees and folders of a call are removed even on failure.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): NFR-SEC-02, no log, report or brief holds a secret or a typed value.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** the classes `GenerationAgents`, `MockupGeneration`, `ContradictionAgent`, `DuplicateAgent`, `HeadlessDataModelAgent` and `HeadlessProposalAgent`, **when** they are read, **then** each keeps only its brief, its answer model and the decorator that maps the call's errors to its own family, and none builds an `AgentRequest`, creates an `AgentRun`, has a retry loop of its own or catches `SEAgentRunError` itself. ([📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
2. **Given** those classes, **when** they are read, **then** none holds a `TIER` constant or names `AgentTier` or `AgentTool`. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md))
3. **Given** the generation of the specifications, **when** its writer and its reviewer are asked, **then** the writer is a `spec-writer` that works in its own worktree, whose hand-off the engine integrates, and the reviewer is a read-only `spec-reviewer`. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), [📝 UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md))
4. **Given** a screen state to draw, **when** the mock-up is asked, **then** a read-only `mockup-drawer` answers it from a throwaway worktree, and the engine, not the agent, writes the file. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), [📝 UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md))
5. **Given** a candidate contradiction or a candidate duplicate pair, **when** it is reviewed, **then** a `spec-judge` with no tools, in an empty throwaway folder, confirms or clears it, and never decides which statement holds or what to do with the pages. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📏 BR-F4-14](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
6. **Given** a data model to draft or a facilitation ask, **when** the agent is asked, **then** a `data-modeller` drafts and an `interviewer` proposes, each with no tools in an empty throwaway folder, and no answer of the person is written by the agent. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [📝 UC-F11-08](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md), [📝 UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md))
7. **Given** a read-only or no-tools agent of these classes that changes a file, **when** the call checks its throwaway area, **then** the answer is refused with `SEAgentWriteRefused`, nothing is copied to the project, and the class reports it in its own error family. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), [📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md))
8. **Given** the commands that use these agents, **when** they run, **then** their messages and exit codes are as before the move, and the existing tests pass. ([📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md))

## 🚫 Out of scope

- The agents of adoption and of the QA fleet, see [T9.21](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The ticket writer, the review loop, the integration and the efficiency report, see [T9.23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The `agent-run-path` convention rule (REQ-T06-20 criterion 8), see [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).
- The call itself, its journal, cost and credit share, delivered by [T9.19](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).

## 🧐 Assumptions

- REQ-T06-20, REQ-T06-21 and REQ-T06-23 are "proposed, waiting for the owner's confirmation of its (Proposed) items": their names and behaviour marked (Proposed) are taken as written.
- REQ-T06-23 criterion 8 names only `DrawingAgent` and `ConventionInference`; for the classes of this ticket, "the same criteria" is taken to mean that the call's throwaway area and check apply to them (criteria 1 to 7).
- The call refuses a `done` run with no structured result (`SEAgentNotDone`), while `HeadlessDataModelAgent` today also reads the text of the output, and the specification writer today needs no answer: the most conservative option is to keep each command's messages, exit codes and existing tests (D47) and to record in the plan any behaviour the call changes.
- The default retry policy of the call asks twice after an unreadable or refused answer or a run not done, which these classes do not do today: it is taken as REQ-T06-20 criterion 5 states.
- The roadmap row's areas list no `model/` folder and none of the callers of these classes: the answer models and any change a caller needs (for instance to pass `harness.yaml` or the project to the call) are the smallest change outside the areas, which the plan names.
- Where the file of an answer model sits is set by AGENT.md (models in `model/<layer>/<folder>/<entity>/`), not by the specifications.
