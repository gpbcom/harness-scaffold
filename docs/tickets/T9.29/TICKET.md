# 🎫 T9.29: Every agent of a ticket wave takes its credit share

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.29](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28), no fixed dates (sprints are ordering groups): The agent classes of adoption, the QA fleet, the specifications, the interview, the tickets and the rules on the one-shot call; the Git hosts as coroutines; the waves' credit share; the desktop capabilities; layered packs and step records
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- Each agent a ticket wave starts waits for its share of the credit check of T5.14 before it starts, as [REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) criteria 1, 2 and 6 state.
- The share is taken as the one-off calls take theirs, as [REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md) criteria 1 and 2 state.
- The progress report shows an agent waiting for credit, with its provider and why, as [REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) criterion 5 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-09: One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md): "when an agent is ready, then it starts only when its share of the budget is free, and waits otherwise"; the ticket delivers its criteria 1, 2, 5 and 6 for the agents of the ticket waves.
- [📌 REQ-T06-22: One-off agent calls take a throttle slot, write the journal and record their cost](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md): "The share is one request and no tokens (Proposed)"; a wave agent takes the same share.
- [📌 REQ-T06-16: Agent kinds routed to several AI coding tools](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md): "each has its own budget and a 429 on one holds only that provider's agents".
- [📜 D41: One credit check shared by every session](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md): "The progress report shows an agent that waits for credit and why".
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "The waves of a ticket keep their own retry of an agent that ends without its result".

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the contract of the agent runs that a wave starts.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the place of the engine code and its tests.

## 🖥️ Screens touched

- [🖥️ S-F5-01: Progress report](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-07, a failure is never silent.

## ☑️ Acceptance criteria

1. **Given** `orchestrator.credit` in `harness.yaml`, per provider, with a budget of requests and of tokens per minute, **when** a wave is about to start an agent, **then** the agent starts only when its share (one request and no tokens) of the provider of the tool its kind is routed to is free, and waits otherwise. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md))
2. **Given** a wave agent that holds a share, **when** it ends, whatever the outcome, **then** the share is given back. ([📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md))
3. **Given** two sessions of the AI coding tool, each running a ticket on the same machine, **when** both start wave agents, **then** both draw on the same budget, held in lock files that the system releases when a process dies. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))
4. **Given** a wave agent that waits for credit, **when** the progress report is printed, **then** it shows the agent as waiting, with the provider and why. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [🖥️ S-F5-01](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md))
5. **Given** no `orchestrator.credit` key, **when** a run starts, **then** the check takes no budget and holds new wave agents only after a rate-limit answer, and otherwise today's behaviour is unchanged. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))
6. **Given** a stand-in provider limited to half the load of two tickets at once, **when** both tickets run their waves, **then** no agent fails with a 429. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))

## 🚫 Out of scope

- The credit share of the one-off agent calls, already taken by the one-shot call, see [T9.19](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- Moving the ticket writer, the review loop and the integration onto the one-shot call, see [T9.23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- Each adapter telling a rate-limit answer of its tool, or reporting the lack, see [T9.20](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- The machine throttle itself, see [T9.53](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).

## 🧐 Assumptions

- REQ-T06-22 is "proposed, waiting for the owner's confirmation of its (Proposed) items": its share of one request and no tokens is taken as written for wave agents too, since the roadmap says they wait as the one-off calls do.
- The roadmap row names only the credit share: whether a wave agent also takes a slot of the machine throttle (REQ-T06-28) is not stated, although T9.53 is a prerequisite. The conservative option is to add no throttle slot unless the credit check cannot be taken without it.
- The row lists REQ-T06-09 criteria 1, 2, 5 and 6 and not criterion 3 (reporting a rate-limit answer). Whether a wave agent's own 429 is reported to the check, which criterion 6 and the "no 429" measure may need, is not stated: the plan adds only what these criteria and the done-when need, and never stops a running agent.
- An agent "a wave starts" is read as a task worker of a wave, including each time it runs again; whether each attempt of the waves' own retry (inside `run/worker/`) takes its own share is not stated, and `run/worker/` and the review fixer are outside the row's areas.
- The row's areas (`module/ticket/run/wave/`, `module/ticket/run/factory/`, `tests/module/ticket/run/wave/`) do not list the progress report's code: if showing the waiting state (criterion 4) needs a change there, the plan states it rather than widening the areas silently.
