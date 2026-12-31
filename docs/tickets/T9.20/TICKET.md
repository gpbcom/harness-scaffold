# 🎫 T9.20: The AI tool adapters tell a rate-limit answer

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.20](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S30](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30), no fixed dates (sprints are ordering groups): The rate-limit answers of the AI tools, the skills of the apps' scheduled tasks, pack kinds for skills, hooks and MCP servers, and the personal level
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- Each AI tool adapter marks the rate-limit field of the agent output from a recorded rate-limit answer of its tool, in its output reader, read by the operation of [🏗️ AI coding tool interface](../../technical/interfaces/ai-tool.md#operations), `read_output`, as [REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md) criterion 3 states.
- An adapter that cannot tell a rate-limit answer reports it as a lack, as [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-22: One-off agent calls take a throttle slot, write the journal and record their cost](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md): "An adapter that cannot tell a rate-limit answer reports it as a lack"; the ticket delivers criterion 3 on the adapters' side.
- [📌 REQ-T06-09: One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md): "Given an agent meets a rate-limit answer (HTTP 429, or the tool's own message for it)"; the ticket delivers criterion 3 on the adapters' side.
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): "the adapter must degrade to the closest thing it can do and must report the lack".
- [🔌 I-T05-01: AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): "`read_output(stdout, stderr, exit_code)`" reads "What the process printed and its exit code" into an `AgentOutput`.

## 🏗️ Technical pages it builds on

- [🏗️ AI coding tool interface](../../technical/interfaces/ai-tool.md#lacks): each lack is declared in `LACKS` "as a capability, what replaces it and a message", and "A capability that the adapter neither implements nor lists as a lack fails the contract suite".

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's AI tool adapters and their tests, and changes no front end.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): silent degradations of an adapter: 0.

## ☑️ Acceptance criteria

1. **Given** a recorded rate-limit answer of an AI coding tool, **when** its adapter reads it, **then** the rate-limit field of the agent output is marked. ([📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), [📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))
2. **Given** an output of a tool that is not a rate-limit answer, **when** its adapter reads it, **then** the rate-limit field is not marked. ([📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md))
3. **Given** a tool with no recorded rate-limit answer, **when** its adapter is asked for its lacks, **then** it lists the lack, with what replaces it and a message. ([📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
4. **Given** an adapter that lists the lack, **when** `hscaffold doctor` runs, **then** the report prints it and says what replaces it. ([📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
5. **Given** an adapter that neither marks a rate-limit answer nor lists the lack, **when** the contract suite runs, **then** it fails and names the adapter and the capability. ([📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))

## 🚫 Out of scope

- The one-shot agent call, its report of a rate-limit answer to the credit check and the hold that follows, delivered by [T9.19](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The credit share of the agents of the ticket waves, see [T9.29](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The desktop capabilities of the adapters and their lacks, see [T9.30](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).

## 🧐 Assumptions

- REQ-T06-22 is "proposed, waiting for the owner's confirmation of its (Proposed) items": its criterion 3 is taken as written.
- No recorded rate-limit answer of any tool was found in `tests/extension/adapter/ai/` or the specifications. The recordings come from real accounts and none is written by hand (the P9 risk table, Proposed): an adapter with no recording reports the lack and marks nothing.
- The specifications name no capability for this lack, and `AdapterCapability` has none. Listing it (criteria 3 to 5) is likely to need a change to `model/extension/adapter/ai/enums.py`, the adapter classes and `tests/contract/ai/`, which the row's areas do not name: the plan lists the files it needs, within the start rule.
- The specifications do not say what replaces the lack or how its message reads: the most conservative option is to state only that the adapter does not tell a rate-limit answer, so no hold is reported from that tool.
- The agent output has a rate-limit field and no field for the delay the provider gives, and the row asks for none: the adapters mark the answer only, and the credit check's own back-off applies.
- The row names the `common/output/` folder, so the common layer is taken to be one of the adapters concerned.
