# 🎫 T9.46: Each step records what shaped its agent

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.46](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28), no fixed dates (sprints are ordering groups): every agent call on one path, the Git hosts as coroutines
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): team-owned files, merged MCP files, the vendors' practice, untrusted content as data, layered packs, step records, the company and personal levels and the rest of D61

## 🔭 What it delivers

- A record, for each step of a run, of the inputs that shaped its agent, as names, versions and hashes, beside its provider, model, reasoning level and turns, as [REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md) criterion 1 states.
- The count of each step's tool calls by generic tool and each hook refusal, read from the tool's output, as [REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md) criterion 2 states.
- Agent instructions that end with the turn limit and the time limit of the run's settings, as [REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md) criterion 3 states.
- An efficiency report that groups the steps by any of those inputs and compares the groups, as [REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md) criterion 4 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-27: Each step records what shaped its agent](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md): the orchestrator records "every input that shaped its agent", "the count of its tool calls by generic tool and every hook refusal", and states "the run's turn and time limits in the agent's instructions".
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "Each step records what shaped its agent", "so that variants are compared by the same efficiency report".
- [📌 REQ-T06-18: Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): the record this ticket extends, "each `not known` when it cannot be read".
- [📌 REQ-T06-05: Journal and resume](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md): the journal "also holds the facts of the efficiency report".
- [🗃️ E-F5-03: Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md): "JSON written atomically after each change".
- [📝 UC-F7-06: Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): the report where "Every figure comes from the collected facts".
- [🗃️ E-F7-03: Efficiency report](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md): what the facts do not hold "is written \"not known\"".
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a run recorded before is shown as before.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `record(event)` writes the journal, and "A field added to a request or a result has a default".
- [🔌 I-T05-01: AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): `read_output` turns what the process printed into the `AgentOutput`.
- [🏗️ AI coding tool interface](../../technical/interfaces/ai-tool.md#lacks): `read_output` "Reads the output of a headless run into an agent output", and what a tool lacks is reported.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's run journal, agent request, adapters' output readers and efficiency report, and changes no front end; UC-F7-06 names no terminal screen.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-08, collecting the efficiency report of a phase of 30 tickets takes under 5 minutes.

## ☑️ Acceptance criteria

1. **Given** a step, **when** it ends, **then** the journal holds the workflow pack, agent pack and catalogue that shaped it, each with its name, version and hash, the company configuration's source and version when there is one, and the path and hash of each override and personal variant applied to its agent, never their content. ([REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), [🗃️ E-F5-03](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md))
2. **Given** a step, **when** it ends, **then** the journal holds the count of its tool calls by generic tool and each hook refusal with the hook's name and the generic tool it refused, read from the tool's output where the tool reports them and `not known` otherwise. ([REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md))
3. **Given** an agent's instructions, **when** they are rendered, **then** they end with the turn limit and the time limit of the run's settings, and a test fails when either differs from the setting. ([REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), [REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md))
4. **Given** an efficiency report, **when** it is written, **then** it can group the steps by any input of criterion 1 and compare the groups on time, tokens, cost, rework and review findings, one input changing at a time. ([REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
5. **Given** a run with telemetry on, **when** its record is sent, **then** the hashes and versions go, never a path of a personal variant or the text of an override. ([REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md))
6. **Given** a run recorded before this requirement, **when** it is read, **then** it is shown as before, the new fields `not known`. ([REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
7. **Given** a stand-in run with a pinned pack, a project override and a personal variant, and a stand-in tool that reports its tool calls and a hook refusal, **when** the tests run on Windows, macOS and Linux, **then** each step's record holds their versions and hashes and a report grouped by override is written. ([REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md))

## 🚫 Out of scope

- The company level by source, see [T9.48](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The personal level for the method, see [T9.49](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- Proposing an override upwards from the step records, see [T9.52](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31).
- The sandbox of the writing runs of Claude Code, whose blocked commands are recorded as hook refusals, see [T9.50](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).

## 🧐 Assumptions

- REQ-T06-27 is proposed, waiting for the owner's confirmation of its "(Proposed)" items. Its statement and criteria are taken as written.
- The company configuration (T9.48) and the personal variants (T9.49) come in later sprints. This ticket records them when they exist, and records none otherwise; the stand-in personal variant of criterion 7 is a test input, not the personal level itself.
- The roadmap row's paths name no journal model (`model/engine/orchestrator/run/journal/`), efficiency fact collector or telemetry record, which criteria 1, 2, 4 and 5 may need. The plan lists any file it changes outside those paths.
- The specifications give no format for how a tool's output reports tool calls and hook refusals. Each adapter reads only what its tool is known to report, and writes `not known` for the rest.
- The specifications do not say how the time limit is worded in the instructions. It is stated with the turn limit at the end of the instructions, from the run's `timeout_s`.
- The roadmap row names no use case, business rule or budget. UC-F7-06, E-F5-03 and NFR-PERF-08 are linked because they define the report and the journal the ticket changes.
