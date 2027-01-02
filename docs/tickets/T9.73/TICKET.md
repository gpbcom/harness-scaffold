# 🎫 T9.73: The queues of a run, measured

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.73](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S34](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34), no fixed dates (sprints are ordering groups): the five speed-ups of D67, each keeping every gate
- **Epic:** [E9.10 Faster tickets, same gates](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the five speed-ups of D67, each keeping every quality gate

## 🔭 What it delivers

- Each check's start, end, duration and wait for a heavy-work slot in the verdict file, as [REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md) criterion 1 states.
- An event of the run, naming the task and the time waited, when a hand-back check gives up waiting for a slot, as [REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md) criterion 2 states.
- Each agent's wait in the throttle, how long and why, kept in the run's journal after the run too, as [REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md) criterion 3 states.
- The start rule's refusal of an approved ticket recorded in its `PROGRESS.md`, once per distinct reason, as [REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md) criterion 4 states.
- The time from the approval of a plan to the start of its first build run in the facts of a phase, as [REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md) criterion 5 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-33: The queues of a run are measured](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md): "The orchestrator must record how long each check ran and waited for a heavy-work slot".
- [📌 REQ-T06-12: The done check writes one verdict file](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md): the verdict file that gains each check's times.
- [📌 REQ-T06-31: Heavy checks never wait on themselves and keep their temporary files with their run](../../specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md): the hand-back check that "has waited `orchestrator.hand-back-wait-s`" lets the worker go.
- [📌 REQ-T06-28: Running agents and starts per minute are capped across every session of the machine](../../specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md): the throttle whose waits are kept.
- [📌 REQ-T06-05: Journal and resume](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md): the run's journal that keeps each wait.
- [📌 REQ-T01-03: Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): the same refusal again writes nothing.
- [📏 BR-F5-08: The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md): "A ticket starts only when every prerequisite is done", the rule whose refusals are recorded.
- [📝 UC-F7-06: Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): "The engine collects the facts of the phase, deterministically, from the repository".
- [🗃️ E-F5-03: Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md): the journal of a run, read by the collector.
- [📜 D67: Faster tickets with the same gates](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md): "It measures each check, each wait for a slot and each refusal of the start rule".
- [📜 D47: v2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): steps, verdicts and exit codes stay those of today.

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): everything about a run is under `run/`, and the orchestrator holds the limits in `limit/`.
- [🏗️ Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator): each run "is held to the limits of `engine/orchestrator/limit/`".
- [🏗️ Parity](../../technical/parity.md#speed-ups-still-to-build): "The queues of a run are measured: T9.73", beside `TKT-10` and `TKT-35`.

## 🖥️ Screens touched

- ➖ No screen: the ticket records times and reasons in files and changes no front end.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): heavy runs stay limited and the limits shared by every running ticket (NFR-PERF-07), and collecting the facts of a phase stays within the efficiency report's time (NFR-PERF-08).
- [⏱️ Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run with the same input changes no file (NFR-REL-01).

## ☑️ Acceptance criteria

1. **Given** a done check, **when** it ends, **then** each check of the verdict file holds its start, its end, its duration and the time it waited for a heavy-work slot, zero when it did not wait. ([📌 REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
2. **Given** a hand-back check that gives up waiting for a slot, **when** it lets the worker go, **then** an event of the run names the task and the time waited. ([📌 REQ-T06-31](../../specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
3. **Given** an agent that waited in the throttle, for a cap, the starts of the minute or a hold, **when** it starts, **then** the run's journal keeps how long it waited and why, after the run too. ([📌 REQ-T06-28](../../specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
4. **Given** an approved ticket that the start rule refuses, **when** it is refused, **then** an event of its `PROGRESS.md` holds the reason, once per distinct reason, and the same refusal again writes nothing; a reason is distinct by what holds the ticket, the rule and the other tickets or files it names, never by a time or a count. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
5. **Given** the facts of a phase, **when** the collector reads them, **then** each ticket has the time from the approval of its plan to the start of its first build run, with the reasons recorded between the two, and `not known` when either time is missing. ([📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), [📌 REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md))
6. **Given** any of these records, **when** a run happens, **then** its steps, its verdicts and its exit codes are those of today. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))

## 🚫 Out of scope

- Reusing the passing verdict in the push run, see [T9.72](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- Verifying only what a fix changed between full runs, see [T9.74](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- Plans that own every file their tasks need, see [T9.75](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- The test job of the generated pipelines split into shards, see [T9.76](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).

## 🧐 Assumptions

- REQ-T06-33 is still proposed, waiting for the owner's confirmation of its "(Proposed)" items, so the definition of a distinct refusal reason in criterion 4 is taken as written.
- REQ-T06-31, which sets when a hand-back check gives up, is also proposed, with `orchestrator.hand-back-wait-s` at its default of 1,200.
- The roadmap row names only REQ-T06-33 and D67: the other requirements, the business rule, the use cases and the entity are those the requirement builds on.
- The names and formats of the new fields, events and journal entries are not specified: the most conservative option is to add them and change no existing field, step, verdict or exit code.
- "The start of its first build run" is read as the first run that builds the ticket's plan after its approval, not a planning run.
- The change is made in the engine only: no page asks this ticket to change the bootstrap harness.
