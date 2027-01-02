# 🎫 T3.21: Credit check shared by the repositories of the machine

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.21](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.4 Bootstrap harness V2](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the fixes of the harness that builds this repository (bootstrap harness only, removed after P5)

## 🔭 What it delivers

- The credit check of the throttle of the bootstrap harness is shared by every repository of the machine, so that two repositories do not spend one account twice, as [REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) and [D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md) state.
- A hold after a rate-limit answer (HTTP 429) met in one repository holds the new agents of the other repositories too, for the delay the message gives, or the back-off that doubles up to its maximum.
- The caps on agents running and on starts per minute count the agents of every repository of the machine.
- One repository alone throttles as it did before, and the existing tests pass as they are ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The code is in `.claude/scripts/bootstrap_harness/throttle/`, with its tests in `tests/harness/throttle/`, as the roadmap row says. It touches no engine code in `src/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-09 One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [📜 D41 One credit check shared by every session](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-09 One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md): one budget for every session and run of the machine, held in lock files the system releases when a process dies, and a hold after a rate-limit answer for every session.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the bootstrap harness's throttle scripts only, and builds no front end.

## 📊 Budgets touched

- The ticket touches no budget of `docs/specs/05-non-functional/`: its only measure is the one of REQ-T06-09 (agents failed by a 429 against a stand-in provider), not a non-functional page.

## ☑️ Acceptance criteria

1. **Given** two repositories on one machine, each running a ticket, **when** both start agents, **then** they draw on one credit state and one count of agents running and of starts per minute. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [📜 D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md))
2. **Given** an agent that meets a rate-limit answer in one repository, **when** the other repository is about to start an agent, **then** it holds it until the delay the message gives, or a back-off that doubles from 30 seconds up to 10 minutes when it gives none. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [📜 D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md))
3. **Given** agents running or a hold after a 429, **when** the budget is spent or another agent meets a rate-limit answer, **then** no running agent is stopped. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))
4. **Given** the lock of a shared slot whose holder was killed, **when** another repository asks for a slot, **then** the system has released the lock and the slot is free. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))
5. **Given** an agent that waits for credit, **when** the progress report is printed, **then** it shows it as waiting, and why. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))
6. **Given** no throttle settings, **when** a run starts, **then** no agent takes a slot or a start, and the hold after a rate-limit answer still applies. ([📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))
7. **Given** one repository alone on the machine, **when** it starts agents, **then** it throttles as it did before and the existing tests pass as they are. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))

## 🚫 Out of scope

- The engine's own credit check, see [T5.14](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The other fixes of the bootstrap harness, see [E3.4](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics).
- Budgets of tokens per minute per provider: the hooks of Claude Code do not tell the tokens an agent asks for, as [TKT-35](../../harness/rules/tkt-35.md) says.

## 🧐 Assumptions

- The roadmap row says only that the credit check is shared by every repository of the machine; where the shared state lives is not given. The most conservative option is a folder of the user's account outside any repository (REQ-T06-09 proposes "under the user's folder"), since today's lock folder is in each repository's Git directory.
- The settings stay those of the `throttle` object of `.claude/harness.json` of each repository; how two repositories with different values agree is not stated, so the stricter value is taken.
- REQ-T06-09 is a requirement of the orchestrator; it is read here for the bootstrap harness only, as D41 says.
- The criteria on Windows and macOS of REQ-T06-09 do not apply: the bootstrap harness runs on Linux only ([D34](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).
