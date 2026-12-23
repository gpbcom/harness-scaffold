🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-06 Write the efficiency report of a phase

# 📝 UC-F7-06 Write the efficiency report of a phase

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

When a phase is done, the harness collects the facts of its runs and an analyst agent writes the efficiency report of that phase: where time and tokens went, the rework, the harness gaps met, the person's load, and a ranked list of levers to improve the harness. Every figure comes from the collected facts.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

The team knows what the harness cost during the phase and what to change before the next one, and the next report can measure each change.

## ⚡ Trigger

A phase is done: every ticket of the phase in the ticket graph is done ([UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)). The group run starts the analysis, or the person runs `hscaffold rule efficiency collect --phase <P>` (Proposed name). The start rule refuses the tickets of the next phase until the report is valid ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)). At the same moment, and apart from this report, the engine draws every code graph of the project once and publishes them as a change of their own ([D57](../../../06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md)).

## ⏰ Frequency

Once for each finished phase.

## 🛫 Preconditions

- The phase is done, by the one definition of done ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).
- The tickets' progress files hold their timings and tokens ([UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).
- The run journals are in the repository ([E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)).

## 🛬 Postconditions

- **Succeeded:** `<rules.efficiency.dir>/EFFICIENCY-P<n>.md` (Proposed path) exists, passes `hscaffold rule efficiency check`, and is published like any harness change.
- **Failed:** no report is written, and the start rule keeps holding the next phase.

## 👣 Main flow

1. The engine collects the facts of the phase, deterministically, from the repository: each ticket's timings and tokens, its events (plans, approvals, waves, blocked files, verify rounds, review rounds and findings, the person's decisions), its review notes, its evidence, the ticket graph, and the merge history of the development branch.
2. When the Git host adapter is available, it adds each pull request's open-to-merge time and its check runs. Without it, these figures are written "not known".
3. The analyst agent reads the facts and the previous phase's report, and writes the report from its template, section by section ([E-F7-03](../../../02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md)).
4. Each lever gets an ID `LV-P<n>-<nn>`, its evidence, its expected gain, its cost and its priority.
5. The engine checks the report: every section in order, a status callout, every lever with an ID of its phase and a priority, no placeholder left, every figure found in the collected facts.
6. The report is published on a harness branch with its pull request ([UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
7. The person turns the levers into harness changes ([UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).

## 🛤️ Alternative flows

- **2a. Not on a Git host** (plain Git, [D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md)). The pull-request figures are "not known", and the report says so.
- **3a. A phase with an earlier report.** The report compares with it and says what each of its levers changed.
- **6a. The start rule is forced.** The person starts the next phase without the report, and the engine logs it; the report is still written later.

## 🚨 Error flows

- **1a. A ticket has no timings.** The collector lists the ticket as "not known" and the report keeps it, never a guess.
- **5a. A figure is not in the facts, or a placeholder is left.** The check fails and names the section and the line.
- **5b. A lever has no priority or an ID of another phase.** The check fails and names it.
- **3b. The agent exceeds its cost limit.** Cost limits are not built until [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) is answered.

## 📏 Business rules

[BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md). The report states nothing the facts do not state, like every document the harness writes ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🗃️ Entities

[E-F7-03](../../../02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md) (created), [E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md) (read).

## 🎛️ Commands and configuration

- `hscaffold rule efficiency collect --phase <P> [--json]`, `hscaffold rule efficiency check --phase <P>` (Proposed).
- `harness.yaml`: `rules.efficiency.dir`, `rules.efficiency.required-before-next-phase` (Proposed, default `true`).

## 📁 Files written

The report, and the coordinator's work file of the phase, when the AI tool's transcripts are available on the machine (Proposed). Nothing else.

## 🪛 Adapters involved

The Git host adapter for pull requests and check runs; the AI coding tool adapter to read the transcripts and to start the analyst agent ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)). The project-management adapter to read the phase's milestone, where the tool has one.

## 🤖 AI involvement

The analyst agent writes the narrative, ranks the levers and states each cause only when an event, a commit or a file says so. It never invents a number, writes no figure it computed without naming its two inputs, and writes "not known" for what the facts do not hold ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)). It runs on the strongest tier ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).

## 🖥️ Terminal screens

None: the collector and the check print findings as plain lines.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Phase is done"] --> B["Collect the facts from the repository"]
    B --> C{"Git host adapter available?"}
    C -->|"Yes"| D["Add pull requests and check runs"]
    C -->|"No"| E["Write those figures as not known"]
    D --> F["Analyst agent writes the report from the template"]
    E --> F
    F --> G["Rank the levers with their IDs and priorities"]
    G --> H{"Report check passes?"}
    H -->|"No"| X["Error: name the section and the line"]
    X --> F
    H -->|"Yes"| I["Publish on a harness branch"]
    I --> J["Next phase may start"]
    B --> K{"A ticket has no timings?"}
    K -->|"Yes"| L["List it as not known"]
    L --> F
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Person
    participant CLI as hscaffold
    participant Engine as Rules module
    participant Host as Git host adapter
    participant Analyst as Analyst agent
    Person->>CLI: rule efficiency collect --phase P3
    CLI->>Engine: collect the facts
    Engine->>Host: pull requests and check runs
    Host-->>Engine: figures, or not available
    Engine-->>CLI: the facts
    CLI->>Analyst: write the report from the facts
    Analyst-->>CLI: the report with its levers
    CLI->>Engine: rule efficiency check
    Engine-->>Person: valid, or findings
```

## ☑️ Acceptance criteria

1. Given a done phase with recorded timings, when the facts are collected twice, then the output is identical.
2. Given the host is not reachable, when the facts are collected, then pull-request figures are "not known" and the command still succeeds.
3. Given a report with a figure not in the facts, when the check runs, then it fails and names the figure.
4. Given a report with a lever without a priority, when the check runs, then it fails and names the lever.
5. Given a done phase without a valid report, when a ticket of the next phase is started, then the start rule refuses it and names the command to run.
6. Given the same facts on Windows, macOS and Linux, when the report is checked, then the verdict is the same.

## 🎚️ Non-functional notes

- The collection reads files and the host's API, never writes to the host, and finishes in under 5 minutes for a phase of 30 tickets (Proposed).
- Credentials for the host come from the keyring or the environment ([D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)).
- The report holds no secret and no prompt text.

## 📝 Related use cases

Before: [UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md), [UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). After: [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). Delivered in P5, ticket T5.12.

## ❓ Open questions

[Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (cost limits of agent runs).

---

⬅️ [UC-F7-05 Close a harness gap](uc-f7-05-close-a-harness-gap.md) · ⬆️ [Up](README.md) · ➡️ [UC-F7-07 Keep what every session loads under its byte budget](uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)
