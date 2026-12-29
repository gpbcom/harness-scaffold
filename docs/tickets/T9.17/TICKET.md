# 🎫 T9.17: One agent kind per role

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.17](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): Every new epic starts: the decorators, the agent kinds and the throwaway worktree, among the first tickets of the other new epics
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- The new agent kinds `screen-drawer`, `mockup-drawer`, `spec-writer`, `spec-reviewer`, `spec-judge`, `data-modeller`, `interviewer`, `persona-writer`, `scenario-writer`, `qa-triager` and `convention-analyst`, each with its tier and tools, as [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) criterion 1 states.
- The section `agent-kinds` of `conf/app.yaml`, giving each kind's tier, tools and time limit, read by the request builder, as [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) criterion 3 states.
- The ticket writer and the efficiency analyst made read-only, as [D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) criterion 4 state.
- Every new kind routable through `orchestrator.routing` and named by a workflow pack like any kind, as [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) criteria 5 and 6 state.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-21: One agent kind per role, with its tier, tools and routing](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): "Every role for which the engine asks an agent must have an agent kind of its own, with its tier, its tools, its timeout and its retry policy written once as data"; the ticket delivers its criteria 1 to 6 and 9.
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "one kind per role, each with its tier, its tools and its routing entry".
- [📏 BR-F5-10: Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): it lists the tier of every kind, the new ones included.
- [📝 UC-F5-04: Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md): where BR-F5-10 applies to the agents of a run.
- [📌 REQ-T06-16: Agent kinds routed to several AI coding tools](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md): the routing by kind that the new kinds take.
- [📌 REQ-T05-10: One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md): a routed kind runs on the provider's model for its tier.
- [📜 D43: Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): a workflow pack names kinds and tiers.
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): with no routing, every new kind runs on the first tool of `ai-tools`.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the `AgentRequest` with its `agent_kind`, `tier`, `tools` and `timeout_s`.
- [🏗️ Configuration](../../technical/configuration.md#orchestrator): `orchestrator.routing` "maps each agent kind to the AI coding tool that serves it".
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the place of the models, the configuration data and the tests.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's agent kinds and configuration data, and no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): tests that passed before a V2 ticket and fail after it: 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** `AgentKind`, **when** it is read, **then** it holds `screen-drawer`, `mockup-drawer`, `spec-writer`, `spec-reviewer`, `spec-judge`, `data-modeller`, `interviewer`, `persona-writer`, `scenario-writer`, `qa-triager` and `convention-analyst`, each with the tier and tools of the table of criterion 1 of the requirement. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
2. **Given** the classes that already have a kind of their own, **when** they run, **then** `EfficiencyReportWriting` keeps `efficiency-analyst`, `TicketIntegration` keeps `integrator`, and `TicketAgent` keeps the kind its caller passes (`planner`, `ticket-writer`, `reviewer`). ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md))
3. **Given** the section `agent-kinds` of `conf/app.yaml`, **when** the engine starts, **then** every kind has one entry with its `tier`, its `tools` (`none`; `read-only`: read and search; `editing`: read, search, edit, write and shell) and its `timeout-s`, and the request builder reads the tiers and the read-only kinds from it. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md))
4. **Given** a kind with no entry, or an entry that names no kind, **when** the tests run, **then** one fails. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md))
5. **Given** the kinds of today, **when** their entries are read, **then** each keeps its tier and its tools, but `ticket-writer` and `efficiency-analyst`, which are read-only. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
6. **Given** `orchestrator.routing` naming a new kind, **when** `harness.yaml` is read and the kind runs, **then** it is accepted, the kind runs through the routed tool's adapter with that provider's model for its tier, and the routes the engine lists hold it. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), [📌 REQ-T06-16](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md))
7. **Given** no routing, **when** a new kind runs, **then** it runs on the first tool of `ai-tools`, and the routing tests of T5.20 pass unchanged. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
8. **Given** a workflow pack, **when** a step names a new kind, **then** it is accepted like any kind, and the step's other keys (its tier, its reasoning level, its turns) are read as today. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [📜 D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md))
9. **Given** the agent definitions the engine renders for an AI coding tool, **when** a project is generated, **then** none is added for the new kinds. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md))

## 🚫 Out of scope

- The one-off agent call `OneShotAgent` that runs on these kinds, with its credit share, journal line and cost, see [T9.19](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- Moving the module classes onto their new kinds and removing their `TIER` constants, see [T9.21, T9.22 and T9.23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The convention rule that refuses a tier or a tool in `module/`, see [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).
- The error and retry decorators and the `call-retry` section of `conf/app.yaml`, see [T9.16](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The throwaway worktree of read-only calls, see [T9.18](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).

## 🧐 Assumptions

- REQ-T06-21 is "proposed, waiting for the owner's confirmation of its (Proposed) items": the kind names, the section name `agent-kinds`, the read-only ticket writer and efficiency analyst, and no new agent definition are taken as written there.
- The retry policy of a kind (`agent.<kind>` or `agent.default` of REQ-T01-09) belongs to the `call-retry` section that T9.16 builds, and T9.17 has no prerequisite on T9.16: the ticket adds no retry policy of its own.
- The specifications give `timeout-s` as "each class's timeout of today" and set none for a kind that no module class runs: the plan takes the value the engine's code uses today for that kind, and records each one.
- The module classes outside the ticket's areas that read the read-only tools of the request builder keep working unchanged: the builder keeps offering them.
- The workflow pack model refuses write tools for the planner and the reviewer only, and the specifications do not say it must also refuse them for the ticket writer and the efficiency analyst: it is left as it is.
- The ticket graph gives T9.17 no prerequisite, and T9.16 also changes `conf/app.yaml`: the start rule decides whether the two run at once.
