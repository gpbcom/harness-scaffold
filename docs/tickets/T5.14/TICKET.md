# 🎫 T5.14: One credit check shared by every session

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.14](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15), no fixed dates (sprints are ordering groups): A ticket up to its done check, the catalogues and the interview facilitation
- **Epic:** [E5.1 Orchestrator](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine that runs a task graph in waves through an AI coding tool, in worktrees, with a journal and a report

## 🔭 What it delivers

- One credit check per provider, shared by every session and every run of the machine, so that agents do not meet HTTP 429 answers, as [REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) and [D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md) state.
- An agent starts only when its share of the provider's budget of requests and tokens per minute is free (`orchestrator.credit`, Proposed), the state being held in lock files that the system releases when a process dies.
- A rate-limit answer met by one agent holds every session's new agents for the delay the provider gives, and a running agent is never stopped.
- The report shows an agent waiting for credit and why, as [S-F5-01](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md) states.
- The code is in `src/hscaffold/orchestrator/credit/`, with its tests in `tests/orchestrator/credit/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-09 One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [📜 D41 One credit check shared by every session](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)
- [📏 BR-F5-09 The machine is never saturated](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-09 One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md): the budget per provider, the shared lock files, the hold after a 429, the running agent never stopped and the waiting state in the report.
- [📌 REQ-T06-08 Limits on agents, CPU and memory](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md): the limits and the lock files of the same kind that the credit check sits beside.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the credit check of the orchestrator, and the waiting state it gives the progress report is shown by the progress report (S-F5-01), which T5.05 builds.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the roadmap row says the tests pass on three systems.

## ☑️ Acceptance criteria

1. **Given** `orchestrator.credit` per provider with a budget of requests and tokens per minute, **when** an agent is ready, **then** it starts only when its share of the budget is free and waits otherwise. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
2. **Given** two stand-in runs against a stand-in provider that answers 429 above a set rate, **when** both start agents, **then** they share the budget and no agent fails. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
3. **Given** a 429 met by one run, **when** the other run has an agent ready, **then** that agent is held for the delay the provider gives. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
4. **Given** an agent that runs, **when** the budget is spent or another agent meets a rate-limit answer, **then** the running agent is never stopped. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
5. **Given** a holder of the lock killed, **when** another run asks for credit, **then** the lock is released. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
6. **Given** an agent that waits for credit, **when** the report is printed, **then** it shows the agent as waiting, with the provider and why. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
7. **Given** the tests of this ticket, **when** they run on Windows, macOS and Linux, **then** they pass on the three systems. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))

## 🚫 Out of scope

- The progress report itself, its colours and its plain form, see [T5.05](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The limits on agents, CPU and memory, see [T5.05](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The per-run and per-ticket cost limit, see [T5.12](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The roadmap row names REQ-T06-09, D41 and S-F5-01 only; BR-F5-09 and UC-F5-04 are linked because the credit check shares the machine's starting limits and the run of a ticket starts the agents it holds back.
- The keys of `orchestrator.credit`, their defaults and the back-off that doubles from 30 seconds up to 10 minutes are Proposed in REQ-T06-09, so the ticket keeps their wording as it stands until the owner confirms them.
- Without an `orchestrator.credit` key the check holds new agents after a rate-limit answer and takes no budget before it (Proposed, REQ-T06-09 criterion 6), and it is not a criterion here as the roadmap row does not give it.
- The shared throttle of the bootstrap harness named in D41 is not part of this ticket, as the roadmap row delivers only the orchestrator's check.
- The roadmap row names no budget; the platforms page is linked because the row says the tests pass on three systems.
- The roadmap row delivers the waiting state in the report, but the report is built by T5.05, so this ticket supplies the state the report reads.
