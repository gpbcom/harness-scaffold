🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-10 Follow the progress of the runs

# 📝 UC-F5-10 Follow the progress of the runs

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

While a run goes, the engine prints a report every two minutes with one line per agent and the CPU and RAM of the machine, and records timings and tokens so that the efficiency report of a phase can be written.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🎯 Goal

The person always knows what each agent does, what it costs and whether the machine is healthy, without asking.

## ⚡ Trigger

A run starts. The report prints every `orchestrator.report-interval-s` seconds (default 120), and on `hscaffold ticket status`.

## ⏰ Frequency

Every two minutes of a run. The efficiency report once per phase.

## 🛫 Preconditions

- A run is going, or its journal exists.

## 🛬 Postconditions

- The report was printed at each interval and the run's timings and tokens are in `PROGRESS.md`, each API call counted once.

## 👣 Main flow

1. A run starts and the engine arms its clock.
2. Every interval, it reads the journal and the machine, and prints the progress report ([S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)): one line per agent with its task, what it is doing, its result so far, then the CPU and RAM.
3. When a task ends, the engine records its elapsed time and the tokens of each model, each API call counted once.
4. When the run ends, the engine writes the timings of the run to `PROGRESS.md` ([REQ-T06-07](../../../03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).
5. When every ticket of a phase is done, `hscaffold ticket efficiency P<n>` collects the facts and an analyst agent writes `docs/tickets/HARNESS-EFFICIENCY-P<n>.md`: where time and tokens went, the rework, the harness gaps, the person's load and a ranked list of levers. A check that every figure comes from the collected facts passes. At the same moment, the engine draws every code graph of the project once and publishes them as a change of their own, apart from the report ([D57](../../../06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md)).

## 🛤️ Alternative flows

1. Without a TTY or with `NO_COLOR`, the report prints in plain form with no colour codes ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).
2. In CI, the report prints one block per interval, so that the log is readable.
3. `hscaffold ticket status` prints the same report once, for runs started in another terminal.

## 🚨 Error flows

1. The CPU or RAM cannot be read (step 2): the line says `not known` and the run goes on.
2. A call's tokens are not given by the AI tool: the figure is `not known`, never guessed ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
3. The efficiency check finds a figure not from the facts (step 5): it fails and names the figure.
4. A phase is not done: `efficiency` refuses and lists the tickets left.

## 📏 Business rules

- [📏 BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [📏 BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)

## 🗃️ Entities

- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)

## 🎛️ Commands and configuration

- `hscaffold ticket status [<refs>]`, `hscaffold ticket efficiency P<n>` (Proposed).
- `harness.yaml`: `orchestrator.report-interval-s` (default 120, Proposed), `tickets.cost-limits.per-run` and `per-ticket` (off by default, waiting for [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md), Proposed).

## 📁 Files written

- `docs/tickets/<ID>/PROGRESS.md`: timings and tokens.
- `docs/tickets/HARNESS-EFFICIENCY-P<n>.md`.
- The project's code graphs, once per phase, in a change of their own ([D57](../../../06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md)).

## 🪛 Adapters involved

- AI coding tool adapter: token counts of each call.
- Terminal kit ([T9](../../../03-technical/t09-terminal-experience/README.md)): colours, plain form and narrow terminals.

## 🤖 AI involvement

- The analyst agent writes the efficiency report from the collected facts only, on the strongest tier ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)). It never invents a figure.

## 🖥️ Terminal screens

- [🖥️ S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run starts"] --> B["Arm the clock"]
    B --> C{"Interval elapsed?"}
    C -->|"yes"| D["Read the journal, the CPU and the RAM"]
    D --> E{"Readable?"}
    E -->|"no"| F["Print not known for that figure"]
    E -->|"yes"| G["Print one line per agent"]
    F --> G
    G --> H{"Run ended?"}
    C -->|"no"| H
    H -->|"no"| C
    H -->|"yes"| I["Write timings and tokens, each call once"]
    I --> J{"Phase done?"}
    J -->|"no"| Z["End"]
    J -->|"yes"| K["Collect the facts"]
    K --> L["Analyst writes the efficiency report"]
    L --> M{"Every figure from the facts?"}
    M -->|"no"| X1["Error: figure named"]
    M -->|"yes"| Z
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant EN as Engine
    participant OS as Machine
    participant AI as AI tool adapter
    EN->>EN: arm the clock
    loop every two minutes
        EN->>OS: read CPU and RAM
        EN-->>Dev: progress report
    end
    AI-->>EN: tokens of each call
    EN->>EN: record each call once, write the timings
    Dev->>EN: ticket efficiency P1
    EN->>AI: analyst agent with the collected facts
    AI-->>EN: the efficiency report
```

## ☑️ Acceptance criteria

1. Given a clock set to two minutes in a test and a run of four agents, when an interval passes, then one report prints with four agent lines and the CPU and RAM.
2. Given output without a TTY, when the report prints, then it holds no colour code.
3. Given a recorded run, when the timings are written, then they match the recorded values and no call is counted twice.
4. Given a phase with every ticket done, when `efficiency` runs, then the report is written and every figure comes from the collected facts.
5. Given a phase with a ticket not done, when `efficiency` runs, then it refuses and lists that ticket.
6. Given Windows, macOS and Linux, when the report prints, then CPU and RAM are read on each system.

## 🎚️ Non-functional notes

- The report uses at most one line per agent, and fits 100 columns, with a narrow form under 80 ([REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)).
- Reading the machine costs no model call.
- No secret or typed value appears in a report.

## 📝 Related use cases

- During: [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- Efficiency in the rules module: [UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)

## ❓ Open questions

- Cost limits: [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).

---

⬅️ [UC-F5-09 Plan and run a group of tickets](uc-f5-09-plan-and-run-a-group-of-tickets.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-11 Resume a stopped run](uc-f5-11-resume-a-stopped-run.md)
